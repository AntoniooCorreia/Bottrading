"""A mesma carteira do mix_lab, mas com os dados do CFD NAS100 (Dukascopy USATECHIDXUSD, 1m) em vez do futuro NQ (pedido do
Antonio, 2026-12-05: "vamos fazer um teste da 511 mas em nas100"). ES de confirmacao = CFD US500 (USA500IDXUSD).
Nao muda regras nem parametros: so os dados e os custos. Corre 2 versoes:
  - "custos fut": custos iguais aos do teste original (mostra so o efeito dos dados)
  - "custos CFD": spread do CFD (SPEC cost_pts: NAS100 2.0 pts, US500 0.6 pts) + financiamento overnight
    (FIN_ANO por ano sobre o preco, cobrado em cada rollover das 17:00 NY que a trade atravessa; sexta conta 3 noites).
Uso: python nas_test.py --fontes intra:noite-reg^teto,... --num "#702" [--max 3] [--fin 0.075]"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd

import mix_lab
import nq_lab
import sr.data as D
from nq_intra import stats
from sr import swing


def load_cfd(key, period=None, adjusted=False):
    m1 = D.load_m1(key, period)
    return m1.assign(volume=0.0)


def noites(t0: pd.Timestamp, t1: pd.Timestamp) -> int:
    """Rollovers das 17:00 NY entre t0 e t1 (o de sexta conta 3)."""
    a, b = t0.tz_convert("America/New_York"), t1.tz_convert("America/New_York")
    d, n = (a - pd.Timedelta(hours=17)).normalize() + pd.Timedelta(hours=17), 0
    while True:
        d = d + pd.Timedelta(days=1) if d <= a else d
        if d > b:
            return n
        if d.dayofweek < 5:
            n += 3 if d.dayofweek == 4 else 1
        d = d + pd.Timedelta(days=1)


def resumo(cart: pd.DataFrame, es: pd.DataFrame) -> dict:
    s, se = stats(cart["R"]), stats(es["R"])
    semanas = (cart["t0"].max() - pd.Timestamp("2019-01-02", tz="UTC")).days / 7
    anos = cart.groupby(cart["t1"].dt.year)["R"].sum()
    meses = cart.groupby(cart["t1"].dt.strftime("%Y-%m"))["R"].sum()
    eq = cart.sort_values("t1")["R"].cumsum()
    passa = s["n"] >= 100 and s["meanR"] > 0 and s["t"] >= 3.0 and se["meanR"] >= 0
    return {"veredicto": "PASSA" if passa else "REPROVADA", **s, "por_semana": round(s["n"] / semanas, 2),
            "total": round(float(cart["R"].sum()), 1), "pct_ano": round(float(anos.mean()), 1), "pior_ano": round(float(anos.min()), 1),
            "pior_mes": round(float(meses.min()), 1), "mes_mediano": round(float(meses.median()), 1),
            "meses_neg_3": round(float((meses < -3).mean() * 100), 1), "meses_pos_3": round(float((meses >= 3).mean() * 100), 1),
            "queda": round(float((eq - eq.cummax()).min()), 1), "por_ano": {int(y): round(float(v), 1) for y, v in anos.items()},
            "es": se}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fontes", required=True); ap.add_argument("--num", default="")
    ap.add_argument("--max", type=int, default=3); ap.add_argument("--fin", type=float, default=0.075)
    a = ap.parse_args()
    fontes = a.fontes.split(",")
    # trocar o futuro pelo CFD em todo o lado (mix_lab e nq_lab importaram load_fut1m por nome)
    D.load_fut1m = mix_lab.load_fut1m = nq_lab.load_fut1m = load_cfd
    out = {"num": a.num, "dados": "CFD Dukascopy NAS100/US500 1m"}
    fut_cost = dict(swing.FUT_COST)
    for modo in ("custos fut", "custos CFD"):
        if modo == "custos CFD":
            for k in ("nq", "es"):
                swing.FUT_COST[k] = mix_lab.FUT_COST[k] = D.SPEC[k]["cost_pts"]
        else:
            swing.FUT_COST.update(fut_cost)
        res = {}
        for key in ("nq", "es"):
            m1 = load_cfd(key, "dev")
            B = nq_lab.bars(key)
            ts = [mix_lab.trades(f, key, m1, B) for f in fontes]
            cart = mix_lab.juntar(ts, a.max)
            if modo == "custos CFD":   # financiamento overnight em R
                px = m1["close"].reindex(pd.DatetimeIndex(cart["t0"]), method="ffill").to_numpy()
                nn = np.array([noites(x, y) for x, y in zip(cart["t0"], cart["t1"])])
                cart = cart.assign(R=cart["R"] - nn * px * a.fin / 365 / cart["risco"].to_numpy(), noites=nn)
            res[key] = (ts, cart)
        ts, cart = res["nq"]
        r = resumo(cart, res["es"][1])
        r["por_fonte"] = {f: stats(t["R"]) for f, t in zip(fontes, ts)}
        r["stop_mediano_pts"] = round(float(cart["risco"].median()), 1)
        r["periodo"] = f"{cart['t0'].min():%Y-%m-%d} a {cart['t1'].max():%Y-%m-%d}"
        out[modo] = r
        cart.to_pickle(f"/tmp/nas_{a.num.strip('#')}_{modo.split()[1]}.pkl")
    print(json.dumps(out))


if __name__ == "__main__":
    main()
