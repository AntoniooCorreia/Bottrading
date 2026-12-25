"""Trades de TODOS os testes NQ sem grafico (nq_lab, nq_intra, mix_lab) para o painel (pedido do Antonio, 2026-12-05:
"quero ver todas as trades, por calendario anual e mensal, e cada uma no grafico").

Le results/runs/*.json (play "nq", sem "chart"), volta a correr cada teste com as mesmas regras e escreve web/bt/nq-mix/trades.json
no formato do separador Testes (como web/bt/nq-cont). As velas vem das velas gerais do NQ (web/bt/nq: 1m/1h/diario), por isso cada
trade abre em qualquer timeframe. Depois marca params.chart = "nq-mix" em cada run (ficheiro local + Supabase com --push).

Uso: python bt_trades_export.py [--nums "#400,#438"] [--push]   (BT_WRITE_TOKEN so em variavel de ambiente)
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import pandas as pd

import nq_lab
from mix_lab import TETO, com_teto, juntar
from sr.intra_ideas import IDEIAS
from sr.intraday import simular
from sr.swing import FUT_COST, run_positions
from sr.swing_ideas import IDEAS
from sr import supa
from sr.data import load_fut1m
from sr.ficha import Contexto

OUT = "web/bt/nq-mix"


def trades_fonte(f: str, m1, B, parcial: float = 0.0) -> pd.DataFrame:
    """Trades completas (lado, entrada, stop, alvo, saida) de uma fonte do mix_lab, no NQ."""
    tipo, nome = f.split(":")
    nome, _, modo = nome.partition("^")   # ^teto / ^salta (#600, mix_lab.TETO)
    utc = lambda s: pd.to_datetime(s, utc=True)
    if tipo == "intra":
        sin = IDEIAS[nome](m1)
        if modo == "teto":
            sin = com_teto(sin, TETO["nq"])
        if not sin:   # perna sem sinais (ex.: #797): sem trades dessa perna
            return pd.DataFrame({c: pd.Series(dtype="datetime64[ns, UTC]") for c in ("t0", "t1")} |
                                {c: pd.Series(dtype=float) for c in ("lado", "ent", "stop", "alvo", "saida", "R", "risco")}).assign(fonte=f)
        t = simular(m1, sin, FUT_COST["nq"], parcial=parcial or getattr(IDEIAS[nome], "parcial", 0.0), be=getattr(IDEIAS[nome], "be", 0.0), trava=getattr(IDEIAS[nome], "trava", 0.0))
        d = pd.DataFrame({"t0": utc(t["t0"]), "t1": utc(t["t1"]), "lado": t["lado"], "ent": t["ent"], "stop": t["stop"],
                          "alvo": t["alvo"], "saida": t["saida"], "R": t["R"], "risco": t["risco"]})
    elif tipo == "cont":
        from sr.continuacao import backtest_cont
        import cont_test_vars as V
        t = backtest_cont(m1, FUT_COST["nq"], **V.VAR[nome])
        d = pd.DataFrame({"t0": utc(t["entry_time"]), "t1": utc(t["exit_time"]), "lado": t["side"], "ent": t["ent"], "stop": t["sl"],
                          "alvo": t["tp"], "saida": t["saida"], "R": t["R"], "risco": t["risk_pts"]})
    else:
        fn, tf, st, tp, mh = IDEAS[nome][:5]
        b = B[tf]
        t = run_positions(b, fn(b), st, 2.0, FUT_COST["nq"], tp, mh, max_risk=TETO["nq"] if modo == "teto" else 0.0)
        d = pd.DataFrame({"t0": utc(t["time"]), "t1": utc(t["exit"]), "lado": t["dir"], "ent": t["entry_px"], "stop": t["stop_px"],
                          "alvo": t["tp_px"] if tp > 0 else float("nan"), "saida": t["exit_px"], "R": t["R_fut"], "risco": t["risk_pts"]})
    if modo == "salta":
        d = d[d["risco"] <= TETO["nq"]]
    return d.assign(fonte=f).astype({"R": float, "risco": float})


def fontes_do_run(run: dict) -> tuple[list[str], bool]:
    """(fontes no formato do mix_lab, e carteira?) a partir do run gravado."""
    v, ideias = run["variant"], run["params"].get("ideias") or []
    if v.startswith("nq-intra-"):
        return ["intra:" + v[len("nq-intra-"):]], False
    if v.startswith("nq-mix-"):
        return list(ideias), True
    if v.startswith("nq-fut-"):
        return ["swing:" + x for x in ideias], len(ideias) > 1
    return [], False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nums", default="")
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    so = set(x.strip() for x in a.nums.split(",") if x.strip())
    runs = []
    for p in sorted(glob.glob("results/runs/*.json")):
        try:
            r = json.load(open(p))
        except Exception:
            continue
        pr = r.get("params") or {}
        if pr.get("play") != "nq" or r.get("period") != "dev" or not pr.get("num") or (so and pr["num"] not in so):
            continue
        f, cart = fontes_do_run(r)
        if f:
            runs.append((p, r, f, cart))
    if not runs:
        print("nada para exportar"); return
    m1 = load_fut1m("nq", "dev", adjusted=True)
    raw = load_fut1m("nq", "dev", adjusted=False)
    adj = (m1["close"] - raw["close"])          # as velas do painel sao do contrato da frente (sem ajuste)
    B = nq_lab.bars("nq")
    ctx = Contexto(raw)
    cache: dict = {}
    os.makedirs(OUT, exist_ok=True)
    recs, nid = [], 0
    for p, r, fontes, cart in runs:
        num, nota = r["params"]["num"], r["params"].get("nota", "")
        pr = r["params"]; parc = float(pr.get("parcial") or 0)
        ts = []
        for f in fontes:
            if (f, parc) not in cache:
                cache[(f, parc)] = trades_fonte(f, m1, B, parc)
            ts.append(cache[(f, parc)])
        tr = juntar(ts, int(pr.get("max") or 3), float(pr.get("mes_stop") or 0)) if cart else ts[0]
        tr = tr.sort_values("t0")
        for x in tr.itertuples():
            t0, t1 = pd.Timestamp(x.t0), pd.Timestamp(x.t1)
            k0 = m1.index.searchsorted(t0)
            d = float(adj.iloc[min(k0, len(adj) - 1)])
            lado = 1 if int(x.lado) == 1 else -1
            ent, sl, risco, R = float(x.ent), float(x.stop), float(x.risco), float(x.R)
            saida = float(x.saida)
            tp = None if not pd.notna(x.alvo) else float(x.alvo) - d
            est, _ = ctx.estrutura(int(t0.timestamp()), lado, ent - d, 0.0)
            fonte = getattr(x, "fonte", fontes[0])
            recs.append({"id": nid, "num": num, "nome": nota, "lado": "long" if lado == 1 else "short", "sessao": fonte.split(":")[-1],
                         "R": round(R, 3), "be": False, "entrada_t": int(t0.timestamp()), "saida_t": int(t1.timestamp()),
                         "entrada": round(ent - d, 2), "sl": round(sl - d, 2), "tp": None if tp is None else round(tp, 2),
                         "saida": round(saida - d, 2), "risco": round(risco, 2), "mes": t0.strftime("%Y-%m"), "zones": [],
                         "marks": [[int(t0.timestamp()), "entrada", "#2196f3", "arrowUp" if lado == 1 else "arrowDown",
                                    "belowBar" if lado == 1 else "aboveBar"]],
                         "ficha": {"porque": f"{num} ({fonte}): {nota}", "estrutura": est,
                                   "modelo": "Regras fixas do teste (IDEAS.md). Stop a " + f"{risco:.1f} pontos ({'cabe' if risco <= 250 else 'NAO cabe'} em 1 MNQ numa conta de 50 000 a 1%).",
                                   "obs": f"Saiu com {R:+.2f}R."}})
            nid += 1
        print(num, len(tr), "trades")
    # um ficheiro por teste (web/bt/nq-mix/n<num>.json): um so ficheiro passava dos 50 MB e o painel demorava a abrir
    por = {}
    for x in recs:
        por.setdefault(x["num"], []).append(x)
    for num, L in por.items():
        with open(f"{OUT}/n{num.lstrip('#')}.json", "w") as f:
            f.write("[\n" + ",\n".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in L) + "\n]\n")
    print(len(recs), "trades em", len(por), "ficheiros em", OUT)
    for p, r, _, _ in runs:
        r["params"]["chart"] = "nq-mix"
        with open(p, "w") as f:
            json.dump(r, f)
        if a.push:
            print(r["params"]["num"], "painel:", supa.report_run(r))


if __name__ == "__main__":
    main()
