"""Avaliacao Lucid Flex com o dinheiro real (#746-#749, pedido do Antonio 2026-12-06): pega nas trades de uma carteira (R, risco em
pontos, entrada, saida) e simula a avaliacao em USD com contratos inteiros.
Regras: alvo de lucro, perda maxima EOD (o limite sobe com o maior saldo de fecho do dia e tranca no saldo inicial +100), consistencia
50% (o melhor dia nao pode valer mais de metade do lucro no momento de passar), contratos = floor(risco / (stop x USD/pt)); se nem 1
contrato cabe, a trade nao entra.
Uso: python lucid_sim.py --carteira 745 --mercado nq --risco 200 --alvo 3000 --perda 2000 [--num "#746"]"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

USD_PT = {"nq": 2.0, "es": 5.0}   # MNQ, MES
FONTES = {"745": ["intra:rg2l-alvo5", "intra:rompe-manha-2l-tp5", "intra:eventos-reacao-tp5", "intra:rg2l-retoma-tp5"]}


def carregar(cart: str, mercado: str) -> pd.DataFrame:
    if mercado == "nq":
        d = pd.DataFrame(json.load(open(f"web/bt/nq-mix/n{cart}.json")))
        t = pd.DataFrame({"t0": pd.to_datetime(d.entrada_t, unit="s", utc=True), "t1": pd.to_datetime(d.saida_t, unit="s", utc=True),
                          "R": d.R.astype(float), "risco": d.risco.astype(float)})
    else:
        import nq_lab
        from mix_lab import juntar, trades
        from sr.data import load_fut1m
        m1 = load_fut1m(mercado, "dev", adjusted=True)
        B = nq_lab.bars(mercado)
        t = juntar([trades(f, mercado, m1, B) for f in FONTES[cart]], 1)[["t0", "t1", "R", "risco"]]
    t = t.sort_values("t0").reset_index(drop=True)
    t["dia"] = t["t1"].dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    return t


def avaliar(t: pd.DataFrame, s: int, usd: float, risco: float, alvo: float, perda: float):
    """Avaliacao a comecar na trade s. Devolve (passou: bool|None, semanas, trades feitas)."""
    bal = 0.0; pico = 0.0; dias = {}; feitas = 0; dia_ant = None
    for k in range(s, len(t)):
        x = t.iloc[k]
        q = int(np.floor(risco / (x.risco * usd))) if x.risco > 0 else 0
        if q < 1:
            continue
        if dia_ant is not None and x.dia != dia_ant:
            pico = max(pico, bal)   # fecho do dia anterior: o limite sobe
        dia_ant = x.dia
        pnl = x.R * q * x.risco * usd
        bal += pnl; feitas += 1
        dias[x.dia] = dias.get(x.dia, 0.0) + pnl
        chao = min(pico - perda, 100.0)
        if bal <= chao:
            return False, (x.t1 - t.t0.iloc[s]).days / 7, feitas
        if bal >= alvo and max(dias.values()) <= 0.5 * bal:
            return True, (x.t1 - t.t0.iloc[s]).days / 7, feitas
    return None, None, feitas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--carteira", default="745"); ap.add_argument("--mercado", default="nq")
    ap.add_argument("--risco", type=float, required=True); ap.add_argument("--alvo", type=float, required=True)
    ap.add_argument("--perda", type=float, required=True); ap.add_argument("--num", default="")
    a = ap.parse_args()
    usd = USD_PT[a.mercado]
    t = carregar(a.carteira, a.mercado)
    t["q"] = np.floor(a.risco / (t.risco * usd)).astype(int)
    out = {"num": a.num, "mercado": a.mercado, "risco": a.risco, "alvo": a.alvo, "perda": a.perda,
           "stop_max_pts": round(a.risco / usd, 1)}
    for nome, ini, fim in (("2019-2026", "2019-01-01", "2026-12-31"), ("2025-2026", "2025-01-01", "2026-12-31"),
                           ("desde set-2026", "2026-09-01", "2026-12-31")):
        p = t[(t.t0 >= pd.Timestamp(ini, tz="UTC")) & (t.t0 <= pd.Timestamp(fim, tz="UTC"))]
        sem = max((p.t0.max() - p.t0.min()).days / 7, 1)
        ok = p[p.q >= 1]
        out[nome] = {"sinais_sem": round(len(p) / sem, 2), "entram_sem": round(len(ok) / sem, 2),
                     "pct_entram": round(len(ok) / max(len(p), 1) * 100), "win": round(float((ok.R > 0).mean() * 100), 1) if len(ok) else None,
                     "R_trade": round(float(ok.R.mean()), 3) if len(ok) else None,
                     "usd_mes": round(float((ok.R * ok.q * ok.risco * usd).sum() / (sem / 4.345)), 0) if len(ok) else 0}
    for nome, ini, fim in (("aval 2019-2025", "2019-01-01", "2025-12-31"), ("aval 2025-2026", "2025-01-01", "2026-12-31")):
        idx = [i for i in range(len(t)) if pd.Timestamp(ini, tz="UTC") <= t.t0.iloc[i] <= pd.Timestamp(fim, tz="UTC") and t.q.iloc[i] >= 1]
        res = [avaliar(t, i, usd, a.risco, a.alvo, a.perda) for i in idx[::2]]
        fechadas = [r for r in res if r[0] is not None]
        ps = [r for r in fechadas if r[0]]
        out[nome] = {"avaliacoes": len(fechadas), "por_acabar": len(res) - len(fechadas),
                     "passa_pct": round(len(ps) / max(len(fechadas), 1) * 100), "semanas_med": round(float(np.median([r[1] for r in ps])), 1) if ps else None,
                     "trades_med": int(np.median([r[2] for r in ps])) if ps else None}
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
