"""Velas do NQ (futuro real, contrato da frente, precos reais como o NQ1!) para a pagina de revisao do painel.
web/bt/nq/m1/AAAA-MM.json (1m por mes; o painel agrega 2m-30m), web/bt/nq/h1.json (1h; agrega 2h/4h), web/bt/nq/d1.json (diario).
So 2019-2024 (dev): o holdout nao vai para o painel. Formato: {"t0": unix, "b": [[min desde t0, o*4, h*4, l*4, c*4], ...]}.
Uso: python nq_chart_export.py
"""
import json
import os

import pandas as pd

from sr.data import load_fut1m

OUT = os.path.join("web", "bt", "nq")


def pack(df, step):
    t0 = int(df.index[0].timestamp())
    return {"t0": t0, "step": step, "b": [[int((ts.timestamp() - t0) // step), int(round(o * 4)), int(round(h * 4)), int(round(l * 4)), int(round(c * 4))]
                                         for ts, o, h, l, c in zip(df.index, df["open"], df["high"], df["low"], df["close"])]}


def main():
    os.makedirs(os.path.join(OUT, "m1"), exist_ok=True)
    m1 = load_fut1m("nq", "dev", adjusted=False)[["open", "high", "low", "close"]]
    m1 = m1[m1.index >= "2019-01-01"]   # 2026-12-02: 2019 -> ultimo dado (2026)
    for (y, m), g in m1.groupby([m1.index.year, m1.index.month]):
        with open(os.path.join(OUT, "m1", f"{y}-{m:02d}.json"), "w") as f:
            json.dump(pack(g, 60), f, separators=(",", ":"))
    agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
    h1 = m1.resample("1h").agg(agg).dropna()
    with open(os.path.join(OUT, "h1.json"), "w") as f:
        json.dump(pack(h1, 3600), f, separators=(",", ":"))
    ny = m1.copy()
    ny.index = ny.index.tz_convert("America/New_York") + pd.Timedelta(hours=6)   # dia CME: 18:00 NY -> 17:00 NY
    d1 = ny.resample("1D").agg(agg).dropna()
    d1.index = pd.to_datetime(d1.index.date).tz_localize("UTC")
    with open(os.path.join(OUT, "d1.json"), "w") as f:
        json.dump(pack(d1, 86400), f, separators=(",", ":"))
    print(len(m1), "velas de 1m,", len(h1), "de 1h,", len(d1), "dias")


if __name__ == "__main__":
    main()
