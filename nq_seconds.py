"""Velas de 15s do NQ a volta de cada trade dos testes (pedido do Antonio, 2026-12-02: "quero arranjar as velas de 30s e 15s").

Vai a Databento (GLBX.MDP3, OHLCV-1s) SO nas janelas das trades (do setup ate 30 min depois da saida), no contrato da frente
que o backtest usou (data/fut1m), agrega a 15s e grava web/bt/nq/s15/AAAA-MM.json (mesmo formato do m1: {t0, step, b}).
O painel faz os 30s a partir dos 15s.

Uso (corre no GitHub Actions, workflow nq-seconds, com o segredo DATABENTO_API_KEY):
    python nq_seconds.py custo              -> so diz quanto custa (get_cost e gratis), nao gasta nada
    python nq_seconds.py baixar --max 20    -> baixa se o custo total for <= 20 USD (senao para sem gastar)
"""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

OUT = os.path.join("web", "bt", "nq", "s15")
SETS = [os.path.join("web", "bt", "nq-cont", "trades.json"), os.path.join("web", "bt", "nq-bionic", "trades.json")]


def janelas() -> list[list[int]]:
    w = []
    for p in SETS:
        for t in json.load(open(p)):
            ini = min(x for x in (t.get("gap_t"), t.get("toque_t"), t.get("from_t"), t["entrada_t"] - 1800) if x)
            ini = max(ini - 1800, t["entrada_t"] - 4 * 3600)
            w.append([ini, t["saida_t"] + 1800])
    w.sort()
    out = []
    for a, b in w:
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def contratos() -> pd.Series:
    fs = sorted(f for f in os.listdir(os.path.join("data", "fut1m")) if f.startswith("nq_"))
    df = pd.concat(pd.read_csv(os.path.join("data", "fut1m", f), usecols=["timestamp", "contract"]) for f in fs)
    return pd.Series(df["contract"].to_numpy(), index=(df["timestamp"] // 1000).to_numpy()).sort_index()


def ja_tenho() -> list[tuple[int, int]]:
    """Intervalos ja cobertos pelas velas de 15s gravadas (para so pedir o que falta)."""
    if not os.path.exists(os.path.join(OUT, "index.json")):
        return []
    cob = []
    for m in json.load(open(os.path.join(OUT, "index.json")))["meses"]:
        d = json.load(open(os.path.join(OUT, f"{m}.json")))
        ts = sorted(d["t0"] + x[0] * 15 for x in d["b"])
        if not ts:
            continue
        a = p = ts[0]
        for x in ts[1:]:
            if x - p > 3600:   # buraco > 1h = janela nova
                cob.append((a, p)); a = x
            p = x
        cob.append((a, p))
    return cob


def pedidos() -> list[dict]:
    c = contratos()
    idx = c.index.to_numpy()
    cob = ja_tenho()
    out = []
    for a, b in janelas():
        if any(x <= a + 900 and y >= b - 2700 for x, y in cob):   # ja coberta (com folga de 15 min / 45 min)
            continue
        k = min(max(idx.searchsorted(a), 0), len(idx) - 1)
        out.append({"start": pd.Timestamp(a, unit="s", tz="UTC").isoformat(), "end": pd.Timestamp(b, unit="s", tz="UTC").isoformat(),
                    "symbol": c.iloc[k], "a": a, "b": b})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["custo", "baixar"])
    ap.add_argument("--max", type=float, default=20.0, help="custo maximo em USD")
    args = ap.parse_args()
    import databento as db
    cli = db.Historical(os.environ["DATABENTO_API_KEY"])
    P = pedidos()
    horas = sum(p["b"] - p["a"] for p in P) / 3600
    q = dict(dataset="GLBX.MDP3", schema="ohlcv-1s", stype_in="raw_symbol")

    def tenta(fn):   # a Databento limita pedidos por segundo (429): espera e tenta outra vez
        for k in range(8):
            try:
                return fn()
            except Exception as e:
                if "429" not in str(e) or k == 7:
                    raise
                time.sleep(1.5 * (k + 1))

    def custo(p):
        return tenta(lambda: cli.metadata.get_cost(symbols=[p["symbol"]], start=p["start"], end=p["end"], **q))

    with ThreadPoolExecutor(2) as ex:
        total = sum(ex.map(custo, P))
    print(f"{len(P)} janelas, {horas:.0f} horas de dados, custo estimado {total:.2f} USD (limite {args.max:.2f})")
    if args.modo == "custo":
        return
    if total > args.max:
        raise SystemExit(f"Custo {total:.2f} USD acima do limite {args.max:.2f}: nao baixei nada.")

    def baixa(p):
        df = tenta(lambda: cli.timeseries.get_range(symbols=[p["symbol"]], start=p["start"], end=p["end"], **q).to_df())
        if df.empty:
            return None
        df = df[["open", "high", "low", "close"]].astype(float)
        return df.resample("15s").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()

    with ThreadPoolExecutor(3) as ex:
        parts = [x for x in ex.map(baixa, P) if x is not None]
    if not parts:
        print("nada de novo para baixar"); return
    s15 = pd.concat(parts).sort_index()
    # juntar ao que ja estava gravado (modo incremental)
    old = []
    for f in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []:
        if f[:2] == "20" and f.endswith(".json"):
            d = json.load(open(os.path.join(OUT, f)))
            old.append(pd.DataFrame([[d["t0"] + x[0] * 15, x[1] / 4, x[2] / 4, x[3] / 4, x[4] / 4] for x in d["b"]],
                                    columns=["ts", "open", "high", "low", "close"]))
    if old:
        o = pd.concat(old); o.index = pd.to_datetime(o.pop("ts"), unit="s", utc=True)
        s15 = pd.concat([o, s15]).sort_index()
    s15 = s15[~s15.index.duplicated()]
    os.makedirs(OUT, exist_ok=True)
    meses = []
    for m, g in s15.groupby(s15.index.strftime("%Y-%m")):
        t0 = int(pd.Timestamp(m + "-01", tz="UTC").timestamp())
        b = [[int((ts.timestamp() - t0) // 15), round(o * 4), round(h * 4), round(l * 4), round(c * 4)]
             for ts, o, h, l, c in zip(g.index, g["open"], g["high"], g["low"], g["close"])]
        with open(os.path.join(OUT, f"{m}.json"), "w") as f:
            json.dump({"t0": t0, "step": 15, "b": b}, f, separators=(",", ":"))
        meses.append(m)
    prev = json.load(open(os.path.join(OUT, "index.json"))) if os.path.exists(os.path.join(OUT, "index.json")) else {}
    with open(os.path.join(OUT, "index.json"), "w") as f:
        json.dump({"meses": sorted(set(meses) | set(prev.get("meses", []))), "janelas": prev.get("janelas", 0) + len(P),
                   "horas": prev.get("horas", 0) + round(horas), "custo_usd": round(prev.get("custo_usd", 0) + total, 2)}, f)
    print(f"{len(s15)} velas de 15s em {len(meses)} meses")


if __name__ == "__main__":
    main()
