"""Carteira de estrategias de motores diferentes (intraday sr/intra_ideas + swing sr/swing_ideas), cada uma 1 trade de cada vez e
1% de risco; podem estar abertas ao mesmo tempo ate --max (por ordem de entrada). NQ com o ES em confirmacao.
Uso: python mix_lab.py --fontes intra:noite-reg,intra:tom,swing:nq-ibs-cash-allreg-1h --num "#419" --nota "..." [--max 3] [--push]"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import pandas as pd

import nq_lab
from nq_intra import stats
from sr import supa
from sr.data import load_fut1m
from sr.intra_ideas import IDEIAS
from sr.intraday import simular
from sr.swing import FUT_COST, run_positions
from sr.data import SPEC

# TETO (#600, 2026-12-05): maior stop que cabe em 1 micro a 1% de 50 000 USD (MNQ 2 USD/pt, MES 5 USD/pt)
TETO = {"nq": 250.0, "es": 100.0}


def com_teto(sinais: list, teto: float) -> list:
    """Stop nunca mais longe que teto pontos da entrada (o risco de 1R passa a ser esse)."""
    return [(i, lado, e, (e - lado * min(abs(e - st), teto)) if np.isfinite(st) else st, al, j) for (i, lado, e, st, al, j) in sinais]


def trades(fonte: str, key: str, m1, B, parcial: float = 0.0) -> pd.DataFrame:
    tipo, nome = fonte.split(":")
    nome, _, modo = nome.partition("^")   # ^teto: stop com teto; ^salta: nao faz trades com stop > teto
    if modo not in ("", "teto", "salta"):
        raise ValueError(modo)
    if tipo == "cont":   # SMC do cont_test (sr/continuacao.py): mesmas regras no NQ e no ES
        from sr.continuacao import backtest_cont
        import cont_test_vars as V
        tr = backtest_cont(m1, FUT_COST[key], **V.VAR[nome])
        t = pd.DataFrame({"t0": pd.to_datetime(tr["entry_time"], utc=True), "t1": pd.to_datetime(tr["exit_time"], utc=True),
                          "R": tr["R"].astype(float), "risco": tr["risk_pts"].astype(float)})
    elif tipo == "intra":
        sin = IDEIAS[nome](m1)
        if modo == "teto":
            sin = com_teto(sin, TETO[key])
        if not sin:   # perna sem sinais (ex.: #797, filtro corta tudo): carteira sem trades dessa perna
            return pd.DataFrame({"t0": pd.Series(dtype="datetime64[ns, UTC]"), "t1": pd.Series(dtype="datetime64[ns, UTC]"),
                                 "R": pd.Series(dtype=float), "risco": pd.Series(dtype=float), "fonte": pd.Series(dtype=str)})
        t = simular(m1, sin, FUT_COST[key], parcial=parcial or getattr(IDEIAS[nome], "parcial", 0.0), be=getattr(IDEIAS[nome], "be", 0.0), trava=getattr(IDEIAS[nome], "trava", 0.0))[["t0", "t1", "R", "risco"]]
    elif modo == "teto":
        fn, tf, st, tp, mh = nq_lab.IDEAS[nome][:5]
        tr = run_positions(B[tf], fn(B[tf]), st, SPEC[key]["cost_pts"], FUT_COST[key], tp, mh, max_risk=TETO[key])
        t0 = pd.to_datetime(tr["time"]); t1 = pd.to_datetime(tr["exit"])
        t0 = t0.dt.tz_localize("UTC") if t0.dt.tz is None else t0.dt.tz_convert("UTC")
        t1 = t1.dt.tz_localize("UTC") if t1.dt.tz is None else t1.dt.tz_convert("UTC")
        t = pd.DataFrame({"t0": t0, "t1": t1, "R": tr["R_fut"].astype(float), "risco": tr["risk_pts"].astype(float)})
    else:
        t = nq_lab.run_idea(nome, B, key)[["t0", "t1", "R", "risco"]]
    if modo == "salta":
        t = t[t["risco"] <= TETO[key]]
    return t.assign(fonte=fonte)


def juntar(ts: list[pd.DataFrame], mx: int, mes_stop: float = 0.0) -> pd.DataFrame:
    """mes_stop > 0 (#701, pedido do Antonio 2026-12-05): se as trades JA FECHADAS no mes (antes desta entrada) somam <= -mes_stop R,
    nao abre mais trades nesse mes (meses de Nova Iorque)."""
    todas = pd.concat(ts).sort_values("t0")
    keep, abertas = [], []
    for x in todas.itertuples():
        abertas = [a for a in abertas if a.t1 > x.t0]
        if len(abertas) >= mx:
            continue
        if mes_stop > 0:
            m = x.t0.tz_convert("America/New_York").strftime("%Y-%m")
            feito = sum(k.R for k in keep if k.t1 <= x.t0 and k.t1.tz_convert("America/New_York").strftime("%Y-%m") == m)
            if feito <= -mes_stop:
                continue
        keep.append(x); abertas.append(x)
    return pd.DataFrame(keep)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fontes", required=True); ap.add_argument("--num", default=""); ap.add_argument("--nota", default="")
    ap.add_argument("--max", type=int, default=3); ap.add_argument("--push", action="store_true")
    ap.add_argument("--parcial", type=float, default=0.0, help="fecha metade a +X R e stop do resto na entrada (so pernas intra)")
    ap.add_argument("--mes-stop", type=float, default=0.0, help="nao abre trades no resto do mes depois de -X R fechados no mes")
    a = ap.parse_args()
    fontes = a.fontes.split(",")
    res = {}
    for key in ("nq", "es"):
        m1 = load_fut1m(key, "dev", adjusted=True)
        B = nq_lab.bars(key)
        ts = [trades(f, key, m1, B, a.parcial) for f in fontes]
        res[key] = (ts, juntar(ts, a.max, a.mes_stop))
    ts, cart = res["nq"]
    s, se = stats(cart["R"]), stats(res["es"][1]["R"])
    semanas = (cart["t0"].max() - pd.Timestamp("2019-01-02", tz="UTC")).days / 7
    anos = cart.groupby(cart["t1"].dt.year)["R"].sum(); meses = cart.groupby(cart["t1"].dt.strftime("%Y-%m"))["R"].sum()
    eq = cart.sort_values("t1")["R"].cumsum(); dd = float((eq - eq.cummax()).min())
    passa = s["n"] >= 100 and s["meanR"] > 0 and s["t"] >= 3.0 and se["meanR"] >= 0
    out = {"num": a.num, "veredicto": "PASSA" if passa else "REPROVADA", **s, "por_semana": round(s["n"] / semanas, 2),
           "pct_ano": round(float(anos.mean()), 1), "pior_ano": round(float(anos.min()), 1), "pior_mes": round(float(meses.min()), 1), "meses_neg_3": round(float((meses < -3).mean() * 100), 1),
           "meses_pos_3": round(float((meses >= 3).mean() * 100), 1), "mes_mediano": round(float(meses.median()), 1),
           "queda": round(dd, 1), "por_ano": {int(y): round(float(v), 1) for y, v in anos.items()},
           "por_fonte": {f: stats(t["R"]) for f, t in zip(fontes, ts)}, "es": se}
    print(json.dumps(out))
    cart.to_pickle(f"/tmp/mix_{a.num.strip('#')}.pkl")
    if a.push:
        variant = "nq-mix-" + "+".join(f.split(":")[1].replace("^", "-") for f in fontes) + (f"-max{a.max}" if a.max != 3 else "") \
            + (f"-parc{a.parcial:g}" if a.parcial else "") + (f"-mstop{a.mes_stop:g}" if a.mes_stop else "")   # sem isto, --max 2 pisava o teste com max 3
        curva = pd.Series(eq.values, index=pd.DatetimeIndex(cart.sort_values("t1")["t1"]).tz_localize(None)).resample("6ME").last().dropna()
        run = {"id": f"{variant}__dev", "variant": variant, "period": "dev",
               "verdict": out["veredicto"] + f" (NQ {s['meanR']:+.3f}R por trade, t {s['t']:.2f}, {s['n']} trades, 2019-2026)",
               "params": {"play": "nq", "num": a.num, "nota": a.nota, "custos": "fut", "periodo": "2019-2026", "ideias": fontes,
                          "max": a.max, "parcial": a.parcial, "mes_stop": a.mes_stop},
               "pooled": {"n": s["n"], "t": s["t"], "meanR": s["meanR"]},
               "markets": {"nq": {**s, "R/ano": out["pct_ano"], "maxDD_R": round(dd, 1)}, "es": se},
               "yearly": {"nq": {str(y): round(float(v), 2) for y, v in anos.items()}},
               "equity": {"nq": [[d.strftime("%Y-%m-%d"), round(float(v), 2)] for d, v in curva.items()]}}
        os.makedirs("results/runs", exist_ok=True)
        with open(f"results/runs/{variant}__dev.json", "w") as f:
            json.dump(run, f)
        print("painel:", supa.report_run(run))


if __name__ == "__main__":
    main()
