"""Exporta as trades do modelo BionicNQ (#253/#254) para o painel (web/bt/nq-bionic): velas de 1m reais a volta de cada trade
e o desenho do setup (liquidez varrida, FVG de 15m+ da condicao, iFVG de 1m, wick, entrada, SL, TP).
Uso: python bionic_export.py
"""
import json
import os

import pandas as pd

from sr.bionic import backtest_bionic
from sr.data import load_fut1m
from sr.swing import FUT_COST

OUT = os.path.join("web", "bt", "nq-bionic")
STRATS = {"#253": ("BionicNQ, alvo na liquidez do outro lado", "dol"), "#254": ("BionicNQ, alvo 1R-2R (regras do Antonio)", "1r2r")}


def main():
    os.makedirs(os.path.join(OUT, "c"), exist_ok=True)
    nq = load_fut1m("nq", "dev", adjusted=True)
    raw = load_fut1m("nq", "dev", adjusted=False)
    adj = (nq["close"] - raw["close"]).round(2)
    rows = []
    for num, (_, mode) in STRATS.items():
        tr = backtest_bionic(nq, FUT_COST["nq"], tp_mode=mode)
        tr["num"] = num
        rows.append(tr)
    tr = pd.concat(rows, ignore_index=True)
    w0 = pd.concat([tr["liq_t"], tr["cond_t"] - pd.Timedelta(minutes=60), tr["sweep_t"] - pd.Timedelta(hours=3)], axis=1).max(axis=1)
    tr["w0"] = pd.concat([w0, tr["sweep_t"] - pd.Timedelta(minutes=90)], axis=1).min(axis=1)
    tr["w1"] = tr["exit_time"] + pd.Timedelta(minutes=30)
    tr = tr.sort_values("w0").reset_index(drop=True)
    spans, ids, end = [], [], None
    for a, b in zip(tr["w0"], tr["w1"]):
        if end is None or a > end:
            spans.append([a, b]); end = b
        else:
            end = max(end, b); spans[-1][1] = end
        ids.append(len(spans) - 1)
    tr["win"] = ids
    files = {}
    for k, (a, b) in enumerate(spans):
        seg = raw[(raw.index >= a) & (raw.index <= b)]
        t0 = int(seg.index[0].timestamp())
        bars = [[int((ts.timestamp() - t0) // 60), int(round(o * 4)), int(round(h * 4)), int(round(l * 4)), int(round(c * 4))]
                for ts, o, h, l, c in zip(seg.index, seg["open"], seg["high"], seg["low"], seg["close"])]
        files.setdefault(a.strftime("%Y-%m"), {})[str(k)] = {"t0": t0, "b": bars}
    for m, d in files.items():
        with open(os.path.join(OUT, "c", f"{m}.json"), "w") as f:
            json.dump(d, f, separators=(",", ":"))
    ts = lambda x: int(pd.Timestamp(x).timestamp())
    recs = []
    for i, r in tr.iterrows():
        a = float(adj.get(r["entry_time"], 0.0))
        p = lambda v: None if v is None or pd.isna(v) else round(float(v) - a, 2)
        up = r["side"] == 1
        recs.append({
            "id": i, "num": r["num"], "nome": STRATS[r["num"]][0], "lado": "long" if up else "short", "sessao": r["sessao"],
            "R": round(float(r["R"]), 3), "be": False, "entrada_t": ts(r["entry_time"]), "saida_t": ts(r["exit_time"]),
            "entrada": p(r["ent"]), "sl": p(r["sl"]), "tp": p(r["tp"]), "saida": p(r["saida"]), "be_nivel": None,
            "risco": round(float(r["risk_pts"]), 2), "janela": int(r["win"]), "mes": spans[r["win"]][0].strftime("%Y-%m"),
            "from_t": ts(r["w0"]), "nota": f"liquidez varrida: {r['liq']} · condicao: FVG {r['cond_tf']} · alvo: {r['alvo']}" + (" · LR" if r["lr"] else ""),
            "zones": [[ts(r["cond_t"]) - {"15m": 2700, "30m": 5400, "1h": 10800}[r["cond_tf"]], ts(r["entry_time"]), p(r["cond_lo"]), p(r["cond_hi"]),
                       "FVG " + r["cond_tf"] + " (condicao)", "o"],
                      [ts(r["ifvg_t"]) - 120, ts(r["entry_time"]), p(r["ifvg_lo"]), p(r["ifvg_hi"]), "iFVG 1m", "p"]],
            "lines": [[ts(r["liq_t"]), ts(r["sweep_t"]), p(r["liq_px"]), r["liq"] + " (liquidez)"]],
            "marks": [[ts(r["sweep_t"]), "sweep", "#ff9800", "arrowDown" if not up else "arrowUp", "aboveBar" if not up else "belowBar"],
                      [ts(r["wick_t"]), "wick", "#9c27b0", "circle", "aboveBar" if not up else "belowBar"]],
        })
    recs.sort(key=lambda x: (x["entrada_t"], x["num"]))
    with open(os.path.join(OUT, "trades.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in recs) + "\n]\n")
    print(len(recs), "trades,", len(spans), "janelas")


if __name__ == "__main__":
    main()
