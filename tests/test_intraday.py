import numpy as np
import pandas as pd

from sr.intra_ideas import IDEIAS
from sr.intraday import simular


def _passeio(n=60 * 24 * 40, seed=1):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2024-01-01 23:00", periods=n, freq="1min", tz="UTC")
    c = 15000 + np.cumsum(rng.normal(0, 2.0, n))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) + rng.random(n); l = np.minimum(o, c) - rng.random(n)
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c, "volume": rng.integers(1, 100, n)}, index=idx)


def test_sem_vantagem_e_sem_futuro():
    m = _passeio()
    for nome, fn in IDEIAS.items():
        s = fn(m)
        # sem lookahead: os sinais ate a metade nao mudam se cortarmos os dados a seguir
        meio = len(m) // 2
        s2 = [x for x in fn(m.iloc[:meio]) if x[5] < meio - 1]
        a = sorted(x[:5] for x in s if x[0] < meio - 1500 and x[5] < meio - 1)
        b = sorted(x[:5] for x in s2 if x[0] < meio - 1500)
        assert a == b, nome
        tr = simular(m, s, 0.0)
        if len(tr) > 30:
            assert abs(tr["R"].mean()) < 0.5, nome


def test_teto_do_stop():
    """#600: o teto so aproxima o stop (nunca o afasta) e mantem o lado; max_risk=0 deixa o motor de swing igual."""
    import numpy as np
    import pandas as pd
    from mix_lab import com_teto
    s = [(5, 1, 100.0, 40.0, float("nan"), 9), (6, -1, 100.0, 120.0, float("nan"), 9), (7, 1, 100.0, 90.0, float("nan"), 9)]
    assert com_teto(s, 25.0) == [(5, 1, 100.0, 75.0, s[0][4], 9), (6, -1, 100.0, 120.0, s[1][4], 9), (7, 1, 100.0, 90.0, s[2][4], 9)]
    from sr.swing import run_positions
    rng = np.random.default_rng(3)
    c = 1000 + np.cumsum(rng.normal(0, 5, 600))
    idx = pd.date_range("2020-01-01", periods=600, freq="h", tz="UTC")
    b = pd.DataFrame({"open": c, "high": c + 4, "low": c - 4, "close": c}, index=idx)
    pos = pd.Series((np.arange(600) // 20) % 2, index=idx)
    a = run_positions(b, pos, 3.0, 0.5, 0.5)
    z = run_positions(b, pos, 3.0, 0.5, 0.5, max_risk=0.0)
    pd.testing.assert_frame_equal(a, z)
    t = run_positions(b, pos, 3.0, 0.5, 0.5, max_risk=10.0)
    assert (t["risk_pts"] <= 10.0 + 1e-9).all()
