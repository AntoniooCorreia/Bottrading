"""Pontuacao prop firm (sr/prop.py, pedido do Antonio 2026-12-07): sem vantagem nunca e compativel; intraday pequena com vantagem e."""
import numpy as np

from sr.prop import pontuacao


def _trades(media, n=900, stop=40.0, seed=1):
    rng = np.random.default_rng(seed)
    t0 = 1546440000 + np.arange(n) * 2 * 86400   # uma trade de 2 em 2 dias, sai 2h depois
    win = rng.random(n) < 0.5 + media / 2
    R = np.where(win, 1.0, -1.0)
    return [{"entrada_t": int(a), "saida_t": int(a + 7200), "R": float(r), "risco": stop, "sl": 1.0, "tp": 2.0} for a, r in zip(t0, R)]


def test_sem_vantagem_nao_e_compativel():
    p = pontuacao(_trades(-0.05))
    assert p["score"] <= 30 and p["nivel"] == "nao compativel"


def test_com_vantagem_e_stops_pequenos_e_compativel():
    p = pontuacao(_trades(0.3))
    assert p["score"] >= 75, p
    assert sum(x["max"] for x in p["partes"]) == 100
