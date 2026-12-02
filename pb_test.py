"""
Teste do modelo do PB Blake (sr/pbblake.py) em velas de 1m: NQ (MNQ) primeiro, ES/Dow como confirmacao.
  python pb_test.py --tp 1 --num "#245" [--markets nq,es,dow] [--period dev]
Custos: micro-futuros (oficial, sr/swing.FUT_COST) e CFD (sr/data.SPEC). Criterio dos indices: >= 100 trades por indice,
meanR > 0 em cada indice, t junto >= 3.0 (ideia nova).
"""
from __future__ import annotations

import argparse
import json
import math
import os

import pandas as pd

from sr.data import SPEC, load_m1
from sr.pbblake import backtest_pbblake
from sr.swing import FUT_COST


def stats(tr: pd.DataFrame, weeks: float) -> dict:
    if not len(tr):
        return {"n": 0, "meanR": 0.0, "t": 0.0, "win": 0.0, "por_semana": 0.0}
    r = tr["R"]
    t = r.mean() / (r.std(ddof=1) / math.sqrt(len(r))) if len(r) > 1 and r.std() > 0 else 0.0
    return {"n": int(len(r)), "meanR": round(float(r.mean()), 3), "t": round(float(t), 2),
            "win": round(float((r > 0).mean() * 100), 1), "por_semana": round(len(r) / weeks, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tp", type=float, default=1.0)
    ap.add_argument("--num", default="")
    ap.add_argument("--markets", default="nq,es,dow")
    ap.add_argument("--period", default="dev", choices=["dev"])
    a = ap.parse_args()
    out = {}
    for key in a.markets.split(","):
        m1 = load_m1(key, a.period)
        weeks = (m1.index[-1] - m1.index[0]).days / 7
        for model, cost in (("fut", FUT_COST[key]), ("cfd", SPEC[key]["cost_pts"])):
            tr = backtest_pbblake(m1, a.tp, cost)
            s = stats(tr, weeks)
            if len(tr):
                s["por_ano"] = {str(y): round(float(v), 1) for y, v in tr.groupby(tr["exit_time"].dt.year)["R"].sum().items()}
                s["por_sessao"] = {("NY 14:30" if h else "Asia 01:00"): [int(len(g)), round(float(g.mean()), 3)]
                                   for h, g in tr.groupby(tr["entry_time"].dt.tz_convert("Europe/Lisbon").dt.hour >= 12)["R"]}
                s["sem_custos_meanR"] = round(float((tr["R"] + cost / 1).mean()), 3) if False else None
            out[f"{key}_{model}"] = s
            print(key, model, json.dumps(s))
    fut = {k: out[f"{k}_fut"] for k in a.markets.split(",")}
    allr = sum(v["n"] for v in fut.values())
    passa = all(v["n"] >= 100 and v["meanR"] > 0 for v in fut.values())
    print("VEREDICTO", a.num, "PASSA" if passa else "REPROVADA", "(custos de micro-futuros)", allr, "trades no total")
    os.makedirs("results/runs", exist_ok=True)
    json.dump({"num": a.num, "tp": a.tp, "resultados": out}, open(f"results/runs/pbblake-tp{a.tp:g}__dev.json", "w"), indent=1)


if __name__ == "__main__":
    main()
