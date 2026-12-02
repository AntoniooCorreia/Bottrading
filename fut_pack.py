"""Converte o ficheiro DBN da Databento (GLBX.MDP3, OHLCV-1m, NQ.FUT + ES.FUT) em series continuas do contrato da frente.

Uso: python fut_pack.py <ficheiro .dbn.zst>
Cria data/fut1m/<nq|es>_<ano>.csv.gz com: timestamp (ms UTC), open, high, low, close, volume, contract, adj
- So contratos simples (NQH9, ESZ4...); os spreads de calendario (NQH9-NQM9) sao ignorados.
- Roll: o contrato muda no dia de negociacao (fecho 17:00 NY) a seguir aquele em que o proximo vencimento teve
  mais volume do que o atual (decisao com o dia anterior = sem lookahead). Nunca volta para tras.
- Precos sem ajuste (os reais). A coluna adj e o ajuste de diferenca (Panama) para quem quiser serie continua:
  preco_ajustado = preco + adj (adj = 0 no contrato mais recente).
"""
import os
import sys

import numpy as np
import pandas as pd

NY = "America/New_York"
MONTHS = "FGHJKMNQUVXZ"
OUT = os.path.join("data", "fut1m")


def _expiry_key(sym: str, first_year: int) -> int:
    # NQH9 -> ano a partir de 2019 (o digito repete a cada 10 anos)
    m, d = sym[2], int(sym[3])
    y = first_year - first_year % 10 + d
    if y < first_year - 1:
        y += 10
    return y * 12 + MONTHS.index(m)


def continuous(df: pd.DataFrame, root: str) -> pd.DataFrame:
    d = df[df["symbol"].str.fullmatch(root + r"[FGHJKMNQUVXZ]\d")].copy()
    d["tdate"] = (d.index.tz_convert(NY) + pd.Timedelta(hours=7)).date  # dia de negociacao CME (abre as 18h NY)
    fy = d.index[0].year
    d["k"] = d["symbol"].map(lambda s: _expiry_key(s, fy))
    vol = d.groupby(["tdate", "k"])["volume"].sum().unstack(fill_value=0)
    days = list(vol.index)
    cur = vol.iloc[0].idxmax()
    pick = {}
    for i, day in enumerate(days):
        pick[day] = cur
        nxt = [k for k in vol.columns if k > cur]
        if nxt:
            n = min(nxt)
            if vol.loc[day, n] > vol.loc[day, cur]:
                cur = n  # passa a valer no dia seguinte
    d = d[d["k"] == d["tdate"].map(pick)]
    d = d[~d.index.duplicated(keep="first")].sort_index()
    # ajuste Panama: diferenca de fecho entre o novo e o antigo contrato na ultima vela do dia antes do roll
    rolls = []
    ks = d["k"].to_numpy()
    for i in range(1, len(d)):
        if ks[i] != ks[i - 1]:
            rolls.append(i)
    full = df[df["symbol"].str.fullmatch(root + r"[FGHJKMNQUVXZ]\d")]
    arr = np.zeros(len(d))
    for i in rolls:  # cada barra antes do roll recebe o gap (novo - antigo) desse roll
        t_old = d.index[i - 1]
        nb = full[(full["symbol"] == d["symbol"].iloc[i]) & (full.index <= t_old)]
        last_old = d["close"].iloc[i - 1]
        gap = float(nb["close"].iloc[-1] - last_old) if len(nb) else float(d["open"].iloc[i] - last_old)
        arr[:i] += gap
    out = pd.DataFrame({"open": d["open"], "high": d["high"], "low": d["low"], "close": d["close"],
                        "volume": d["volume"], "contract": d["symbol"], "adj": arr}, index=d.index)
    return out


def main(path: str) -> None:
    import databento as db
    df = db.DBNStore.from_file(path).to_df(pretty_ts=True, price_type="float", map_symbols=True)
    os.makedirs(OUT, exist_ok=True)
    for root in ("NQ", "ES"):
        c = continuous(df, root)
        rolls = (c["contract"] != c["contract"].shift()).sum() - 1
        print(f"{root}: {len(c)} velas, {c.index[0]} -> {c.index[-1]}, {rolls} rolls")
        for y, part in c.groupby(c.index.year):
            p = part.copy()
            p.insert(0, "timestamp", (p.index.as_unit("ns").asi8 // 1_000_000))
            p.to_csv(os.path.join(OUT, f"{root.lower()}_{y}.csv.gz"), index=False)


if __name__ == "__main__":
    main(sys.argv[1])
