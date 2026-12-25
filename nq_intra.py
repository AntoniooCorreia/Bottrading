"""Laboratorio intraday do NQ com stops ao preco (sr/intraday.py + sr/intra_ideas.py), futuros reais 2019-2026, ES como confirmacao.
Criterio oficial NQ (fixo): >= 100 trades, meanR > 0, t >= 3.0; ES >= 0.
Uso: python nq_intra.py --ideia orb5 --num "#400" --nota "..." [--push]   (BT_WRITE_TOKEN so em variavel de ambiente)
"""
from __future__ import annotations

import argparse
import json
import math
import os

import pandas as pd

from sr import supa
from sr.data import load_fut1m
from sr.intra_ideas import IDEIAS
from sr.intraday import simular
from sr.swing import FUT_COST


def stats(r: pd.Series) -> dict:
    n = len(r)
    t = float(r.mean() / (r.std(ddof=1) / math.sqrt(n))) if n > 2 and r.std(ddof=1) > 0 else 0.0
    return {"n": n, "meanR": round(float(r.mean()), 3) if n else 0.0, "t": round(t, 2), "win%": round(float((r > 0).mean() * 100), 1) if n else 0.0}


def correr(nome: str, key: str) -> pd.DataFrame:
    m1 = load_fut1m(key, "dev", adjusted=True)
    return simular(m1, IDEIAS[nome](m1), FUT_COST[key], parcial=getattr(IDEIAS[nome], "parcial", 0.0), be=getattr(IDEIAS[nome], "be", 0.0), trava=getattr(IDEIAS[nome], "trava", 0.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ideia", required=True)
    ap.add_argument("--num", default="")
    ap.add_argument("--nota", default="")
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    tn, te = correr(a.ideia, "nq"), correr(a.ideia, "es")
    tn.to_pickle(f"/tmp/intra_{a.num.strip('#')}.pkl")
    sn, se = stats(tn["R"]), stats(te["R"])
    semanas = (tn["t0"].iloc[-1] - pd.Timestamp("2019-01-02", tz="UTC")).days / 7
    passa = sn["n"] >= 100 and sn["meanR"] > 0 and sn["t"] >= 3.0 and se["meanR"] >= 0
    anos = tn.groupby(tn["t1"].dt.year)["R"].sum()
    meses = tn.groupby(tn["t1"].dt.strftime("%Y-%m"))["R"].sum()
    eq = tn["R"].cumsum(); dd = float((eq - eq.cummax()).min())
    lados = {("long" if k == 1 else "short"): [int(len(g)), round(float(g["R"].mean()), 3), round(float((g["R"] > 0).mean() * 100), 1)] for k, g in tn.groupby("lado")}
    res = {"num": a.num, "ideia": a.ideia, "veredicto": "PASSA" if passa else "REPROVADA", **sn, "por_semana": round(sn["n"] / semanas, 2),
           "stop_mediano_pts": round(float(tn["risco"].median()), 1), "pior_ano": round(float(anos.min()), 1),
           "pior_mes": round(float(meses.min()), 1), "queda": round(dd, 1), "por_ano": {int(y): round(float(v), 1) for y, v in anos.items()},
           "lados": lados, "saidas": tn["motivo"].value_counts().to_dict(), "es": se}
    print(json.dumps(res))
    if a.push:
        variant = "nq-intra-" + a.ideia
        curva = pd.Series(eq.values, index=pd.DatetimeIndex(tn["t1"]).tz_localize(None)).resample("6ME").last().dropna()
        run = {"id": f"{variant}__dev", "variant": variant, "period": "dev",
               "verdict": res["veredicto"] + f" (NQ {sn['meanR']:+.3f}R por trade, t {sn['t']:.2f}, {sn['n']} trades, 2019-2026)",
               "params": {"play": "nq", "num": a.num, "nota": a.nota, "custos": "fut", "periodo": "2019-2026", "ideias": [a.ideia]},
               "pooled": {"n": sn["n"], "t": sn["t"], "meanR": sn["meanR"]},
               "markets": {"nq": {**sn, "R/ano": round(float(anos.mean()), 1), "maxDD_R": round(dd, 1)}, "es": se},
               "yearly": {"nq": {str(y): round(float(v), 2) for y, v in anos.items()}},
               "equity": {"nq": [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in curva.items()]}}
        os.makedirs("results/runs", exist_ok=True)
        with open(f"results/runs/{variant}__dev.json", "w") as f:
            json.dump(run, f)
        print("painel:", supa.report_run(run))


if __name__ == "__main__":
    main()
