"""Dados: velas de 5m (hora de Nova Iorque) a partir dos ficheiros criados por download.py."""
from __future__ import annotations

import os

import pandas as pd

TZ = "America/New_York"
INSTR = {"nq": "usatechidxusd", "es": "usa500idxusd", "dow": "usa30idxusd",
         # outros indices para a carteira (2026-11-16: o Antonio aceita operar mais indices, sempre 1% por trade)
         "dax": "deuidxeur", "ftse": "gbridxgbp", "nikkei": "jpnidxjpy", "estx": "eusidxeur",
         "cac": "fraidxeur", "asx": "ausidxaud", "hsi": "hkgidxhkd"}
US = ("nq", "es", "dow")                 # trio de confirmacao (criterio oficial)
CARTEIRA = ("nq", "es", "dow", "dax", "ftse", "nikkei", "estx", "cac", "asx", "hsi")
# custo ida-e-volta em pontos (spread CFD + slippage) e passo dos numeros redondos
SPEC = {
    "nq": {"cost_pts": 2.0, "round": 250.0},
    "es": {"cost_pts": 0.6, "round": 50.0},
    "dow": {"cost_pts": 3.0, "round": 500.0},
    # estimativas de spread CFD + slippage ida-e-volta (confirmar com os spreads reais da STARTRADER)
    "dax": {"cost_pts": 2.0, "round": 500.0},
    "ftse": {"cost_pts": 2.0, "round": 250.0},
    "nikkei": {"cost_pts": 12.0, "round": 1000.0},
    "estx": {"cost_pts": 2.5, "round": 250.0},
    "cac": {"cost_pts": 2.0, "round": 250.0},
    "asx": {"cost_pts": 2.5, "round": 250.0},
    "hsi": {"cost_pts": 12.0, "round": 1000.0},
}
PERIODS = {
    # 2026-12-02 (pedido do Antonio): TODOS os backtests passam a ser 2019 -> ultimo dado (2026). O antigo holdout 2025-26
    # entra no dev; ja nao ha periodo fechado. Resultados antigos com "dev" eram 2019-2024 (ficam no git com a data).
    "dev": ("2019-01-01", "2030-12-31"),
    "holdout": ("2025-01-01", "2030-12-31"),   # historico: agora faz parte do dev
    "pre": ("2012-01-01", "2018-12-31"),
    "tudo": ("2012-01-01", "2024-12-31"),      # pre + dev juntos (nunca inclui o holdout)       # anos antigos: teste "as cegas" para ideias ja vistas no dev
}
M5_DIR = os.path.join("data", "m5")


def m5_path(key: str) -> str:
    return os.path.join(M5_DIR, f"{INSTR[key]}.csv.gz")


def load_m5(key: str, period: str | None = None) -> pd.DataFrame:
    path = m5_path(key)
    if not os.path.exists(path):
        raise SystemExit(f"Falta {path}. Corre primeiro: python download.py")
    df = pd.read_csv(path)
    idx = pd.DatetimeIndex(pd.to_datetime(df["time"], utc=True)).tz_convert(TZ)
    df = df[["open", "high", "low", "close"]].astype(float).set_index(idx).sort_index()
    if period:
        a, b = PERIODS[period]
        df = df[(df.index >= pd.Timestamp(a, tz=TZ)) & (df.index <= pd.Timestamp(b, tz=TZ) + pd.Timedelta(days=1))]
    return df


def resample_m1_to_m5(m1: pd.DataFrame) -> pd.DataFrame:
    """m1 com indice UTC -> m5 (indice UTC), rotulo = inicio da vela."""
    agg = {"open": "first", "high": "max", "low": "min", "close": "last"}
    return m1.resample("5min", label="left", closed="left").agg(agg).dropna()


M1_DIR = os.path.join("data", "m1gz")


def load_m1(key: str, period: str | None = None) -> pd.DataFrame:
    """Velas de 1m (indice UTC) a partir de data/m1gz/<instrumento>_<ano>.csv.gz (criados por pack_m1.py)."""
    import glob
    files = sorted(glob.glob(os.path.join(M1_DIR, f"{INSTR[key]}_*.csv.gz")))
    if not files:
        raise SystemExit(f"Faltam velas de 1m em {M1_DIR}. No PC: python pack_m1.py e push de data/m1gz")
    a, b = PERIODS[period] if period else ("1900-01-01", "2100-01-01")
    parts = []
    for f in files:
        y = int(os.path.basename(f).split("_")[-1][:4])
        if y < int(a[:4]) or y > int(b[:4]):
            continue
        df = pd.read_csv(f)
        df.index = pd.to_datetime(df["timestamp"].astype("int64"), unit="ms", utc=True)
        parts.append(df[["open", "high", "low", "close"]].astype(float))
    m1 = pd.concat(parts).sort_index()
    m1 = m1[~m1.index.duplicated(keep="last")]
    return m1[(m1.index >= pd.Timestamp(a, tz=TZ)) & (m1.index <= pd.Timestamp(b, tz=TZ) + pd.Timedelta(days=1))]


FUT1M_DIR = os.path.join("data", "fut1m")


def load_fut1m(key: str, period: str | None = None, adjusted: bool = False) -> pd.DataFrame:
    """Futuros reais em 1m (Databento, contrato da frente; fut_pack.py). key: nq | es. Indice UTC.
    adjusted=True soma o ajuste Panama (serie continua entre rolls); por defeito precos reais."""
    import glob
    files = sorted(glob.glob(os.path.join(FUT1M_DIR, f"{key}_*.csv.gz")))
    if not files:
        raise SystemExit(f"Faltam futuros de 1m em {FUT1M_DIR}: python fut_pack.py <ficheiro da Databento>")
    a, b = PERIODS[period] if period else ("1900-01-01", "2100-01-01")
    parts = []
    for f in files:
        y = int(os.path.basename(f).split("_")[-1][:4])
        if y < int(a[:4]) or y > int(b[:4]):
            continue
        df = pd.read_csv(f)
        df.index = pd.to_datetime(df["timestamp"].astype("int64"), unit="ms", utc=True)
        parts.append(df)
    m1 = pd.concat(parts).sort_index()
    m1 = m1[~m1.index.duplicated(keep="last")]
    cols = ["open", "high", "low", "close"]
    out = m1[cols + ["volume"]].astype(float)
    if adjusted:
        for k in cols:
            out[k] = out[k] + m1["adj"].astype(float)
    return out[(out.index >= pd.Timestamp(a, tz=TZ)) & (out.index <= pd.Timestamp(b, tz=TZ) + pd.Timedelta(days=1))]
