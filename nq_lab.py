"""Laboratorio do NQ com FUTUROS REAIS (Databento, data/fut1m), periodo unico 2019 -> ultimo dado (pedido do Antonio, 2026-12-02).

Corre ideias de sr/swing_ideas.py (IDEAS) no NQ, com o ES como confirmacao (detetor de sorte), custos de micro-futuros.
Criterio oficial NQ (fixo): >= 100 trades, meanR > 0, t >= 3.0 no NQ; e o ES tem de ser >= 0 (confirmacao).

Uso:
    python nq_lab.py --ideas ibs-cash-1h,double7-d --num "#271" [--nota "..."] [--carteira] [--push]
--carteira: junta as ideias numa carteira (1 trade de cada vez, paragem do mes a -3%), como a C22.
--push: grava o teste no separador Testes do painel (precisa de BT_WRITE_TOKEN; nunca o escrevas em ficheiros).
"""
from __future__ import annotations

import argparse
import json
import math
import os

import pandas as pd

from sr import supa
from sr.data import SPEC, load_fut1m
from sr.swing import FUT_COST, run_positions
from sr.swing_ideas import IDEAS

AGG = {"open": "first", "high": "max", "low": "min", "close": "last"}


def bars(key: str) -> dict:
    m1 = load_fut1m(key, "dev", adjusted=True)
    ny = m1.index.tz_convert("America/New_York")
    d1 = m1.groupby((ny + pd.Timedelta(hours=6)).normalize().tz_localize(None)).agg(AGG)
    out = {"1d": d1[d1.index.dayofweek < 5]}
    for tf, rule in (("1h", "1h"), ("4h", "4h"), ("15m", "15min"), ("5m", "5min")):
        out[tf] = m1.resample(rule).agg(AGG).dropna()
    return out


def stats(r: pd.Series) -> dict:
    n = len(r)
    t = float(r.mean() / (r.std(ddof=1) / math.sqrt(n))) if n > 2 and r.std(ddof=1) > 0 else 0.0
    return {"n": n, "meanR": round(float(r.mean()), 3) if n else 0.0, "t": round(t, 2), "win%": round(float((r > 0).mean() * 100), 1) if n else 0.0}


def run_idea(name: str, B: dict, key: str) -> pd.DataFrame:
    fn, tf, st, tp, mh = IDEAS[name][:5]
    b = B[tf]
    tr = run_positions(b, fn(b), st, SPEC[key]["cost_pts"], FUT_COST[key], tp, mh)
    t0 = pd.to_datetime(tr["time"]); t1 = pd.to_datetime(tr["exit"])
    t0 = t0.dt.tz_localize("UTC") if t0.dt.tz is None else t0.dt.tz_convert("UTC")
    t1 = t1.dt.tz_localize("UTC") if t1.dt.tz is None else t1.dt.tz_convert("UTC")
    return pd.DataFrame({"ideia": name, "t0": t0, "t1": t1, "R": tr["R_fut"].astype(float), "risco": tr["risk_pts"].astype(float)})


def carteira(trs: list[pd.DataFrame], ordem: list[str]) -> pd.DataFrame:
    todas = pd.concat(trs)
    todas = todas.assign(o=todas["ideia"].map(ordem.index)).sort_values(["t0", "o"])
    keep, aberta = [], None
    for x in todas.itertuples():
        if aberta is not None and aberta.t1 <= x.t0:
            aberta = None
        if aberta is not None:
            continue
        if sum(k.R for k in keep if (k.t1.year, k.t1.month) == (x.t0.year, x.t0.month)) <= -3:
            continue
        keep.append(x); aberta = x
    return pd.DataFrame(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ideas", required=True)
    ap.add_argument("--num", default="")
    ap.add_argument("--nota", default="")
    ap.add_argument("--carteira", action="store_true")
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    ideas = a.ideas.split(",")
    NQ, ES = bars("nq"), bars("es")
    semanas = (NQ["1d"].index[-1] - NQ["1d"].index[0]).days / 7
    trs, linhas = [], []
    for name in ideas:
        tn, te = run_idea(name, NQ, "nq"), run_idea(name, ES, "es")
        sn, se = stats(tn["R"]), stats(te["R"])
        passa = sn["n"] >= 100 and sn["meanR"] > 0 and sn["t"] >= 3.0 and se["meanR"] >= 0
        print(f"VEREDICTO {name}: {'PASSA' if passa else 'REPROVADA'} | NQ {sn['meanR']:+.3f}R/{sn['n']} trades, t {sn['t']:+.2f}, "
              f"win {sn['win%']:.0f}%, {sn['n'] / semanas:.2f}/semana, stop mediano {tn['risco'].median():.0f} pts | "
              f"ES (confirmacao) {se['meanR']:+.3f}R/{se['n']}")
        print("   NQ por ano (% da conta):", {y: round(v, 1) for y, v in tn.groupby(tn["t1"].dt.year)["R"].sum().items()})
        trs.append(tn); linhas.append((name, tn, sn, se, passa))
    alvo = carteira(trs, ideas) if (a.carteira or len(ideas) > 1) else trs[0]
    s = stats(alvo["R"])
    eq = alvo["R"].cumsum(); dd = float((eq - eq.cummax()).min())
    anos = alvo.groupby(alvo["t1"].dt.year)["R"].sum()
    meses = alvo.groupby(alvo["t1"].dt.strftime("%Y-%m"))["R"].sum()
    print(f"CARTEIRA: {s['n']} trades ({s['n'] / semanas:.2f}/semana), {s['meanR']:+.3f}R, t {s['t']:+.2f}, win {s['win%']:.0f}%, "
          f"{anos.mean():+.1f}%/ano, pior ano {anos.min():+.1f}%, pior mes {meses.min():+.1f}%, pior queda {dd:.1f}%")
    if a.push:
        passa = all(x[4] for x in linhas)
        variant = "nq-fut-" + "+".join(ideas)
        curva = pd.Series(eq.values, index=pd.DatetimeIndex(alvo["t1"]).tz_localize(None)).resample("6ME").last().dropna()
        run = {"id": f"{variant}__dev", "variant": variant, "period": "dev",
               "verdict": ("PASSA" if passa else "REPROVADA") + f" (NQ {s['meanR']:+.3f}R por trade, t {s['t']:.2f}, {s['n']} trades, 2019-2026)",
               "params": {"play": "nq", "num": a.num, "nota": a.nota, "custos": "fut", "periodo": "2019-2026", "ideias": ideas},
               "pooled": {"n": s["n"], "t": s["t"], "meanR": s["meanR"]},
               "markets": {"nq": {**s, "R/ano": round(float(anos.mean()), 1), "maxDD_R": round(dd, 1)},
                           **{f"es:{x[0]}": x[3] for x in linhas}},
               "yearly": {"nq": {str(y): round(float(v), 2) for y, v in anos.items()}},
               "equity": {"nq": [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in curva.items()]}}
        os.makedirs("results/runs", exist_ok=True)
        with open(f"results/runs/{variant}__dev.json", "w") as f:
            json.dump(run, f)
        print("painel:", supa.report_run(run))


if __name__ == "__main__":
    main()
