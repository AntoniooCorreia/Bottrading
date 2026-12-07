"""Pontuacao de compatibilidade com prop firms, de 0 a 100 (pedido do Antonio, 2026-12-07: "quero que em todos os testes exista
compativel com propfirms e tenha de 0 a 100 e explique o porque").

Conta de referencia: Lucid Flex 50K (a do Antonio), operada em MNQ (2 USD por ponto):
- alvo de lucro 3 000 USD; perda maxima 2 000 USD calculada no fecho do dia (sobe com o melhor saldo de fecho e tranca no saldo
  inicial + 100); consistencia: o melhor dia nao pode valer mais de 50% do lucro quando se passa;
- tudo fechado antes das 16:45 NY; risco por trade 200 USD (10% da perda maxima) -> 1 MNQ so cabe com stop <= 100 pontos;
- contratos inteiros: floor(200 / (stop x 2)); se nem 1 cabe, a trade nao entra.

Pontos (soma 100), cada um com o porque:
  25  cabe no risco: % das trades dos ultimos 12 meses com stop <= 100 pts (a volatilidade de agora e a que conta)
  20  passa a avaliacao: % de avaliacoes simuladas que chegam aos 3 000 antes de rebentar (40% -> 0; 85% -> 20; sem vantagem fica 10-40%)
  10  tempo ate passar: semanas medianas das que passam (<= 12 -> 10; >= 52 -> 0)
  15  trades regulares: trades que entram por semana nos ultimos 12 meses (3/semana -> 15)
  10  fecha no proprio dia: % das trades que saem no mesmo dia de negociacao antes das 16:45 NY
  10  aguenta a perda maxima: pior queda em R das trades que entram (<= 4R -> 10; >= 10R = a perda maxima inteira -> 0)
  10  SL e TP definidos na entrada: % das trades com stop e alvo (ordem OCO; o Antonio nao quer trades sem TP)
Teto (2026-12-07): caber nas regras nao serve de nada sem vantagem. Se as trades que entram perdem dinheiro (R medio <= 0), a nota
fica no maximo 30; se passa menos de 50% das avaliacoes, ou se o teste reprovou no criterio oficial (passa=False), no maximo 49.
Leitura: >= 75 compativel; 50-74 compativel com reservas; < 50 nao compativel.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CONTA = {"nome": "Lucid Flex 50K", "alvo": 3000.0, "perda": 2000.0, "risco": 200.0, "usd_pt": 2.0, "tranca": 100.0,
         "consist": 0.5, "fecho_min": 16 * 60 + 45}


def _tabela(tr: list) -> pd.DataFrame:
    d = pd.DataFrame(tr)
    t0 = pd.to_datetime(d["entrada_t"], unit="s", utc=True).dt.tz_convert("America/New_York")
    t1 = pd.to_datetime(d["saida_t"], unit="s", utc=True).dt.tz_convert("America/New_York")
    out = pd.DataFrame({"t0": t0, "t1": t1, "R": d["R"].astype(float), "risco": d["risco"].astype(float)})
    # dia de negociacao do CME: comeca as 18:00 NY
    out["dia0"] = (t0 + pd.Timedelta(hours=6)).dt.strftime("%Y-%m-%d")
    out["dia1"] = (t1 + pd.Timedelta(hours=6)).dt.strftime("%Y-%m-%d")
    out["min1"] = t1.dt.hour * 60 + t1.dt.minute
    sl = d["sl"] if "sl" in d else pd.Series(np.nan, index=d.index)
    tp = d["tp"] if "tp" in d else pd.Series(np.nan, index=d.index)
    out["oco"] = pd.to_numeric(sl, errors="coerce").notna() & pd.to_numeric(tp, errors="coerce").notna()
    return out.sort_values("t0").reset_index(drop=True)


def _avaliacao(R, q, risco, dia, s, c):
    """Uma avaliacao a comecar na trade s. Devolve (True/False/None, indice de saida)."""
    bal = pico = 0.0
    dias: dict = {}
    dia_ant = None
    for k in range(s, len(R)):
        if q[k] < 1:
            continue
        if dia_ant is not None and dia[k] != dia_ant:
            pico = max(pico, bal)
        dia_ant = dia[k]
        pnl = R[k] * q[k] * risco[k] * c["usd_pt"]
        bal += pnl
        dias[dia[k]] = dias.get(dia[k], 0.0) + pnl
        if bal <= min(pico - c["perda"], c["tranca"]):
            return False, k
        if bal >= c["alvo"] and max(dias.values()) <= c["consist"] * bal:
            return True, k
    return None, len(R) - 1


def _lin(x, a, b):
    """0 em a, 1 em b (a pode ser maior que b), limitado a [0, 1]."""
    return float(np.clip((x - a) / (b - a), 0.0, 1.0))


def pontuacao(tr: list, conta: dict | None = None, passa_criterio: bool | None = None) -> dict:
    c = {**CONTA, **(conta or {})}
    t = _tabela(tr)
    if t.empty:
        return {"score": 0, "nivel": "nao compativel", "partes": [], "resumo": "sem trades"}
    stop_max = c["risco"] / c["usd_pt"]
    t["q"] = np.floor(c["risco"] / (t["risco"].clip(lower=1e-9) * c["usd_pt"])).astype(int)
    fim = t["t0"].max()
    rec = t[t["t0"] >= fim - pd.Timedelta(days=365)]
    sem_rec = max((rec["t0"].max() - rec["t0"].min()).days / 7, 1) if len(rec) > 1 else 52
    partes = []

    # 1) cabe no risco (ultimos 12 meses)
    cabe = float((rec["q"] >= 1).mean()) if len(rec) else 0.0
    stop_rec = float(rec["risco"].median()) if len(rec) else float("nan")
    partes.append({"nome": "Cabe no risco", "max": 25, "pts": round(25 * cabe, 1),
                   "porque": f"{cabe * 100:.0f}% das trades dos ultimos 12 meses tem stop <= {stop_max:.0f} pts (stop mediano {stop_rec:.0f} pts)"})

    # 2) passa a avaliacao (inicios ate 6 meses antes do fim, para todas poderem acabar)
    R, q, rs, dia = t["R"].to_numpy(), t["q"].to_numpy(), t["risco"].to_numpy(), t["dia1"].to_numpy()
    ini = [i for i in range(len(t)) if q[i] >= 1 and t["t0"].iloc[i] <= fim - pd.Timedelta(days=182)]
    passo = max(1, len(ini) // 400)
    res = []
    for i in ini[::passo]:
        ok, k = _avaliacao(R, q, rs, dia, i, c)
        if ok is not None:
            res.append((ok, (t["t1"].iloc[k] - t["t0"].iloc[i]).days / 7))
    passa = float(np.mean([r[0] for r in res])) if res else 0.0
    sem_ok = [r[1] for r in res if r[0]]
    sem_med = float(np.median(sem_ok)) if sem_ok else float("nan")
    partes.append({"nome": "Passa a avaliacao", "max": 20, "pts": round(20 * _lin(passa, 0.40, 0.85), 1),
                   "porque": f"passa {passa * 100:.0f}% de {len(res)} avaliacoes simuladas (sem vantagem fica entre 10% e 40%)"})
    partes.append({"nome": "Tempo ate passar", "max": 10, "pts": round(10 * _lin(sem_med, 52, 12), 1) if sem_ok else 0.0,
                   "porque": (f"~{sem_med:.0f} semanas (mediana) ate aos {c['alvo']:.0f} USD" if sem_ok else "nunca passa")})

    # 3) trades regulares (ultimos 12 meses, so as que entram)
    por_sem = float((rec["q"] >= 1).sum() / sem_rec) if len(rec) else 0.0
    partes.append({"nome": "Trades regulares", "max": 15, "pts": round(15 * _lin(por_sem, 0.0, 3.0), 1),
                   "porque": f"{por_sem:.1f} trades por semana entram nos ultimos 12 meses (meta 3)"})

    # 4) fecha no proprio dia antes das 16:45 NY
    nodia = float(((t["dia0"] == t["dia1"]) & ~((t["min1"] > c["fecho_min"]) & (t["min1"] < 18 * 60))).mean())
    partes.append({"nome": "Fecha no proprio dia", "max": 10, "pts": round(10 * nodia, 1),
                   "porque": f"{nodia * 100:.0f}% das trades saem no mesmo dia antes das 16:45 NY"
                             + ("" if nodia >= 0.999 else " (a Lucid nao deixa segurar posicoes)")})

    # 5) aguenta a perda maxima (pior queda em R das trades que entram; 1R = risco por trade)
    ent = t[t["q"] >= 1]
    eq = ent["R"].cumsum()
    dd = float(-(eq - eq.cummax()).min()) if len(eq) else 0.0
    buf = c["perda"] / c["risco"]
    partes.append({"nome": "Aguenta a perda maxima", "max": 10, "pts": round(10 * _lin(dd, buf, 0.4 * buf), 1),
                   "porque": f"pior queda {dd:.1f}R; a perda maxima sao {buf:.0f}R ({c['perda']:.0f} USD a {c['risco']:.0f} por trade)"})

    # 6) SL e TP definidos
    oco = float(t["oco"].mean())
    partes.append({"nome": "SL e TP na entrada", "max": 10, "pts": round(10 * oco, 1),
                   "porque": f"{oco * 100:.0f}% das trades entram com stop e alvo definidos"})

    score = int(round(sum(p["pts"] for p in partes)))
    teto = None
    r_ent = float(ent["R"].mean()) if len(ent) else 0.0
    if r_ent <= 0:
        teto = (30, f"sem vantagem: as trades que entram dao {r_ent:+.3f}R em media, por isso so passaria avaliacoes por sorte")
    elif passa_criterio is False:
        teto = (49, "o teste reprovou no criterio oficial (vantagem nao provada): caber nas regras nao chega")
    elif passa < 0.5:
        teto = (49, f"passa so {passa * 100:.0f}% das avaliacoes: a vantagem e pequena demais para o alvo antes da perda maxima")
    if teto and score > teto[0]:
        score = teto[0]
    nivel = "compativel" if score >= 75 else "compativel com reservas" if score >= 50 else "nao compativel"
    pior = sorted(partes, key=lambda p: p["pts"] / p["max"])[:2]
    falta = [f"{p['nome'].lower()} ({p['pts']:.0f}/{p['max']}): {p['porque']}" for p in pior if p["pts"] < 0.8 * p["max"]]
    return {"score": score, "nivel": nivel, "conta": c["nome"], "partes": partes,
            "passa_pct": round(passa * 100), "semanas": None if not sem_ok else round(sem_med, 1),
            "por_semana": round(por_sem, 2), "cabe_pct": round(cabe * 100),
            "resumo": f"{score}/100 {nivel} ({c['nome']}, {c['risco']:.0f} USD por trade)",
            "falta": ([f"teto {teto[0]}: {teto[1]}"] if teto else []) + falta}


def linhas(p: dict) -> list[str]:
    """Texto curto para o diario/Telegram: a nota e o porque de cada parte."""
    out = [f"Prop firm: {p['resumo']}"]
    out += [f"  {x['nome']} {x['pts']:.0f}/{x['max']}: {x['porque']}" for x in p.get("partes", [])]
    if p.get("falta"):
        out.append("  Falta: " + "; ".join(p["falta"]))
    return out
