"""sr/ficha.py: a estrutura do mercado so usa o que se sabia antes da entrada (mudar o futuro nao muda o texto)."""
import numpy as np
import pandas as pd

from sr.ficha import Contexto, observacao


def _walk(n=60 * 24 * 30, seed=3):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2022-01-02", periods=n, freq="1min", tz="UTC")
    c = 15000 + np.cumsum(rng.normal(0, 2, n))
    o = np.r_[c[0], c[:-1]]
    return pd.DataFrame({"open": o, "high": np.maximum(o, c) + 1, "low": np.minimum(o, c) - 1, "close": c}, index=idx)


def test_estrutura_sem_lookahead():
    m1 = _walk()
    ts = int(m1.index[len(m1) // 2].timestamp())
    px = float(m1["close"].iloc[len(m1) // 2])
    a, _ = Contexto(m1).estrutura(ts, 1, px, 0.0)
    m2 = m1.copy()
    cut = len(m1) // 2 + 1
    m2.iloc[cut:, :] = m2.iloc[cut:, :] + 500.0   # futuro completamente diferente
    b, _ = Contexto(m2).estrutura(ts, 1, px, 0.0)
    assert a == b


def test_observacao_casos():
    e = {"contra": 2, "favor": 0, "p24": 0.9}
    d = {"mfe": 0.1, "mae": 1.0, "tp_depois": False, "sl_depois": False, "min": 10}
    txt = observacao(e, d, -1.0, False, 10, 1.1, 1, 1.0)
    assert "falsa partida" in txt and "nao pegava" in txt and "premium" in txt
