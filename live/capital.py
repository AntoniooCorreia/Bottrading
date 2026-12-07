"""Cliente minimo da API REST da Capital.com (conta demo) - #D6 NAS100 (pedido do Antonio, 2026-12-05).

Credenciais SO por variaveis de ambiente (ficheiro .env no NAS, nunca no git):
  CAPITAL_API_KEY, CAPITAL_API_PASSWORD (a password propria da chave), CAPITAL_EMAIL
  CAPITAL_DEMO=1 (por defeito; 0 = conta real, so com o OK do Antonio), CAPITAL_EPIC=US100,
  CAPITAL_CONTA=USD (moeda, nome ou id da conta a usar; a demo do Antonio tem uma em EUR e outra em USD)
Documentacao: https://open-api.capital.com (sessao expira com 10 min de inatividade; 10 pedidos/s; ordens 1 por 0.1 s).
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

import pandas as pd

DEMO_URL = "https://demo-api-capital.backend-capital.com/api/v1"
LIVE_URL = "https://api-capital.backend-capital.com/api/v1"


def load_env(path: str = ".env") -> None:
    """Le KEY=VALOR de um ficheiro .env (se existir) para os.environ, sem apagar o que ja la esta."""
    if not os.path.exists(path):
        return
    for linha in open(path, encoding="utf-8"):
        linha = linha.strip()
        if not linha or linha.startswith("#") or "=" not in linha:
            continue
        k, v = linha.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


class CapitalError(RuntimeError):
    pass


class Capital:
    def __init__(self):
        self.key = os.environ.get("CAPITAL_API_KEY", "")
        self.pwd = os.environ.get("CAPITAL_API_PASSWORD", "")
        self.email = os.environ.get("CAPITAL_EMAIL", "")
        if not (self.key and self.pwd and self.email):
            raise SystemExit("Faltam CAPITAL_API_KEY, CAPITAL_API_PASSWORD e CAPITAL_EMAIL no .env")
        self.demo = os.environ.get("CAPITAL_DEMO", "1") != "0"
        self.base = DEMO_URL if self.demo else LIVE_URL
        self.cst = self.tok = None
        self.t_login = 0.0
        self.t_last = 0.0

    # ------------------------------------------------------------------ baixo nivel
    def _req(self, method: str, path: str, body: dict | None = None, auth: bool = True, retry: bool = True):
        if auth and (self.cst is None or time.time() - self.t_last > 540):   # sessao morre aos 10 min sem uso
            self.login()
        h = {"Content-Type": "application/json", "X-CAP-API-KEY": self.key}
        if auth:
            h.update({"CST": self.cst, "X-SECURITY-TOKEN": self.tok})
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                self.t_last = time.time()
                txt = r.read().decode() or "{}"
                return json.loads(txt), r.headers
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            if auth and retry and e.code == 401:   # sessao expirada -> novo login e repete uma vez
                self.cst = None
                return self._req(method, path, body, auth, retry=False)
            if e.code == 429 and retry:
                time.sleep(1.5)
                return self._req(method, path, body, auth, retry=False)
            raise CapitalError(f"{method} {path} -> HTTP {e.code}: {txt[:300]}") from None

    def login(self):
        if time.time() - self.t_login < 1.1:   # POST /session: 1 por segundo
            time.sleep(1.1)
        body = {"identifier": self.email, "password": self.pwd, "encryptedPassword": False}
        d, hd = self._req("POST", "/session", body, auth=False)
        self.cst, self.tok = hd.get("CST"), hd.get("X-SECURITY-TOKEN")
        if not self.cst or not self.tok:
            raise CapitalError("Login sem CST/X-SECURITY-TOKEN")
        self.t_login = self.t_last = time.time()
        self.sessao = d
        self._escolher_conta()
        return d

    def _escolher_conta(self):
        """CAPITAL_CONTA = moeda (USD, por defeito) ou nome/id da conta. Muda a sessao para essa conta se for preciso."""
        alvo = os.environ.get("CAPITAL_CONTA", "USD")
        acc = self._req("GET", "/accounts")[0].get("accounts", [])
        a = next((x for x in acc if alvo in (x.get("accountId"), x.get("accountName"))), None) \
            or next((x for x in acc if x.get("currency") == alvo), None)
        if a and a.get("accountId") != self.sessao.get("currentAccountId"):
            self._req("PUT", "/session", {"accountId": a["accountId"]})
            self.sessao["currentAccountId"] = a["accountId"]

    # ------------------------------------------------------------------ conta e mercado
    def contas(self) -> list[dict]:
        return self._req("GET", "/accounts")[0].get("accounts", [])

    def conta(self) -> dict:
        """Conta ativa: saldo, moeda."""
        acc = self.contas()
        cur = getattr(self, "sessao", {}).get("currentAccountId")
        a = next((x for x in acc if x.get("accountId") == cur), None) or next((x for x in acc if x.get("preferred")), acc[0])
        b = a.get("balance", {})
        return {"id": a.get("accountId"), "nome": a.get("accountName"), "moeda": a.get("currency"),
                "saldo": float(b.get("balance", 0.0)), "disponivel": float(b.get("available", 0.0)), "pl": float(b.get("profitLoss", 0.0))}

    def mercado(self, epic: str) -> dict:
        return self._req("GET", f"/markets/{epic}")[0]

    def procurar(self, termo: str) -> list[dict]:
        return self._req("GET", "/markets?searchTerm=" + urllib.request.quote(termo))[0].get("markets", [])

    def velas(self, epic: str, res: str = "MINUTE", n: int = 1000, de: pd.Timestamp | None = None,
              ate: pd.Timestamp | None = None) -> pd.DataFrame:
        """Velas (indice UTC = abertura da vela), preco medio entre bid e ask."""
        q = f"/prices/{epic}?resolution={res}&max={min(n, 1000)}"
        fmt = "%Y-%m-%dT%H:%M:%S"
        if de is not None:
            q += "&from=" + pd.Timestamp(de).tz_convert("UTC").strftime(fmt)
        if ate is not None:
            q += "&to=" + pd.Timestamp(ate).tz_convert("UTC").strftime(fmt)
        p = self._req("GET", q)[0].get("prices", [])
        if not p:
            return pd.DataFrame(columns=["open", "high", "low", "close"])
        mid = lambda d: (float(d["bid"]) + float(d["ask"])) / 2 if d.get("ask") is not None else float(d["bid"])
        df = pd.DataFrame({"open": [mid(x["openPrice"]) for x in p], "high": [mid(x["highPrice"]) for x in p],
                           "low": [mid(x["lowPrice"]) for x in p], "close": [mid(x["closePrice"]) for x in p]},
                          index=pd.to_datetime([x.get("snapshotTimeUTC") or x["snapshotTime"] for x in p], utc=True))
        return df[~df.index.duplicated(keep="last")].sort_index()

    # ------------------------------------------------------------------ ordens (conta demo)
    def posicoes(self) -> list[dict]:
        return self._req("GET", "/positions")[0].get("positions", [])

    def abrir(self, epic: str, lado: int, size: float, stop: float, alvo: float | None = None) -> dict:
        body = {"epic": epic, "direction": "BUY" if lado == 1 else "SELL", "size": size, "guaranteedStop": False,
                "stopLevel": round(stop, 2)}
        if alvo is not None:
            body["profitLevel"] = round(alvo, 2)
        ref = self._req("POST", "/positions", body)[0]["dealReference"]
        return self.confirmar(ref)

    def alterar(self, deal_id: str, stop: float, alvo: float | None = None) -> dict:
        """Muda o stop (e o alvo) de uma posicao aberta (#790: stop da 2.a metade para a entrada depois do TP no DOL)."""
        body = {"guaranteedStop": False, "stopLevel": round(stop, 2)}
        if alvo is not None:
            body["profitLevel"] = round(alvo, 2)
        ref = self._req("PUT", f"/positions/{deal_id}", body)[0]["dealReference"]
        return self.confirmar(ref)

    def fechar(self, deal_id: str) -> dict:
        ref = self._req("DELETE", f"/positions/{deal_id}")[0].get("dealReference")
        return self.confirmar(ref) if ref else {}

    def confirmar(self, ref: str) -> dict:
        for _ in range(10):
            try:
                return self._req("GET", f"/confirms/{ref}")[0]
            except CapitalError:
                time.sleep(0.5)
        raise CapitalError(f"Sem confirmacao para {ref}")
