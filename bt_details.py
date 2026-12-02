"""Gera os desenhos das trades das carteiras antigas (#BK) para o painel: web/bt/k/K<n>.json.

As carteiras gravadas antes de 2026-12-02 so tem [entrada, saida, moeda, ideia, R]. Este script volta a correr cada ideia
com o mesmo motor e acrescenta a cada trade: [ts entrada, ts saida, lado, entrada, stop, alvo, saida, timeframe, BE].
Nao muda nenhum resultado: so emparelha pelas mesmas datas, moeda e ideia. Carteiras novas ja trazem isto do crypto_lab.py.
  python bt_details.py [K153,K152 ...]   (sem argumentos: todas as carteiras cripto em results/carteiras)
"""
import glob
import json
import os
import sys

import crypto_lab as CL
from sr.swing import load_tf, run_positions

OUT = os.path.join("web", "bt", "k")


def main(labels=None):
    os.makedirs(OUT, exist_ok=True)
    cache, loaded = {}, {}
    files = sorted((f for f in glob.glob(os.path.join("results", "carteiras", "K*.json")) if os.path.basename(f)[1:-5].isdigit()),
                   key=lambda f: int(os.path.basename(f)[1:-5]))
    for f in files:
        lab = os.path.basename(f)[:-5]
        if labels and lab not in labels:
            continue
        d = json.load(open(f))
        if d.get("mercado") != "crypto" or not d.get("trades"):
            continue
        venue, period = d.get("venue") or "spot", d.get("period") or "dev"
        cost = CL.PERP_COST_PCT if venue == "perp" else 2 * CL.KRAKEN_FEE + 0.0005
        pool = {}
        ok = True
        for name in d["ideas"]:
            if name not in CL.IDEAS:
                ok = False
                continue
            fn, tf, st, tp, mh = CL.IDEAS[name]
            for k in d.get("markets") or []:
                key = (name, k, period, venue)
                if key not in cache:
                    bk = (k, tf, period)
                    if bk not in loaded:
                        try:
                            loaded[bk] = load_tf(k, tf, None if period == "completo" else period)
                        except Exception:
                            loaded[bk] = None
                    b = loaded[bk]
                    if b is None or len(b) < 50:
                        cache[key] = []
                        continue
                    tr = run_positions(b, fn(b), st, 0.0, 0.0, tp, mh, cost_pct=cost, financing=False,
                                       **({'min_risk_cost': 0.0} if name in CL.NO_MIN_RISK else {}), **CL.EXITS.get(name, {}))
                    rows = []
                    if len(tr):
                        dc = CL.draw_cols(tr, tf)
                        for i in range(len(tr)):
                            r = type("R", (), {c: (v[i] if hasattr(v, "__len__") and not isinstance(v, str) else v) for c, v in dc.items()})
                            rows.append((tr["time"].iloc[i].strftime("%Y-%m-%d"), tr["exit"].iloc[i].strftime("%Y-%m-%d"), CL.draw_row(r)))
                    cache[key] = rows
                for t0, t1, row in cache[key]:
                    pool.setdefault((t0, t1, k, name), []).append(row)
        out, hit = [], 0
        for t in d["trades"]:
            lst = pool.get((t[0], t[1], t[2], t[3]))
            if lst:
                out.append(lst.pop(0)); hit += 1
            else:
                out.append(None)
        with open(os.path.join(OUT, lab + ".json"), "w") as fh:
            json.dump(out, fh, separators=(",", ":"))
        print(f"{lab}: {hit}/{len(d['trades'])} trades com desenho" + ("" if ok else " (ha ideias que ja nao existem)"), flush=True)


if __name__ == "__main__":
    main(set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None)
