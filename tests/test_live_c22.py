"""O bot C22 (live/c22_live.py) tem de entrar nas MESMAS velas que o backtest do #42 ibs-cash-1h e dos diarios,
e so ter 1 trade aberta de cada vez."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live import c22_live as L  # noqa: E402
from sr.data import SPEC, m5_path  # noqa: E402
from sr.swing import FUT_COST, load_tf, run_positions  # noqa: E402
from sr.swing_ideas import IDEAS  # noqa: E402

pytestmark = pytest.mark.skipif(not os.path.exists(m5_path("nq")), reason="sem dados")


def _entradas(b, ideia):
    fn, tf, st, tp, mh = IDEAS[ideia]
    tr = run_positions(b, fn(b), st, SPEC["nq"]["cost_pts"], FUT_COST["nq"], tp, mh)
    return set(tr["time"]) if len(tr) else set()


def test_ibs_cash_1h_entra_nas_mesmas_velas():
    h = load_tf("nq", "1h", "dev").loc["2021-01-01":"2022-03-31"]
    janela = h.iloc[: L.N_H]
    esperado = {t for t in _entradas(janela, "ibs-cash-1h") if t >= janela.index[-500]}
    feitas = set()
    for i in range(len(janela) - 500, len(janela)):
        cur = L.motor(janela.iloc[:i], "ibs-cash-1h", float(janela["open"].iloc[i]), janela.index[i])
        if cur and cur["nova"]:
            feitas.add(janela.index[i])
    assert esperado, "o periodo de teste devia ter entradas"
    assert feitas == esperado


def test_uma_trade_de_cada_vez_e_paragem_do_mes():
    nova = {"nova": True, "chave": "2024-01-02 00:00", "risk": 50.0}
    acoes = L.decidir({"rsi2-dip-d": nova, "down3-d": dict(nova)}, None, 0.0)
    assert [a[0] for a in acoes] == ["abrir", "saltar"]
    acoes = L.decidir({"rsi2-dip-d": nova}, None, -3.0)
    assert acoes[0][0] == "saltar"
    pos = {"ideia": "rsi2-dip-d", "chave": "2024-01-01 00:00"}
    acoes = L.decidir({"rsi2-dip-d": None}, pos, 0.0)
    assert acoes[0][0] == "fechar"
