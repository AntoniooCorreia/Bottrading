"""#D6: o motor do bot (live/nas_live.decidir) decide igual ao backtest da #511 e sem lookahead.
1) com os mesmos dados da as mesmas trades que mix_lab (trades + juntar);
2) cortando os dados num instante T, as trades fechadas antes de T sao iguais as do historico completo e as abertas em T
   existem no historico completo com a mesma entrada e stop (o bot nunca ve o futuro)."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

pytestmark = pytest.mark.skipif(not os.path.exists("data/m1gz/usatechidxusd_2025.csv.gz"), reason="faltam dados de 1m")


@pytest.fixture(scope="module")
def dados():
    from sr.data import load_m1
    import live.nas_live as L
    m1 = load_m1("nq")
    m1 = m1[(m1.index >= "2025-03-01") & (m1.index < "2026-06-01")]
    return m1, L.decidir(m1)


def test_igual_ao_mix_lab(dados):
    import mix_lab, nq_lab
    import sr.data as D
    import live.nas_live as L
    m1, full = dados
    orig = (D.load_fut1m, mix_lab.load_fut1m, nq_lab.load_fut1m)
    D.load_fut1m = mix_lab.load_fut1m = nq_lab.load_fut1m = lambda key, period=None, adjusted=False: m1.assign(volume=0.0)
    tom = mix_lab.IDEIAS["tom-curto"]
    mix_lab.IDEIAS["tom-curto"] = L.tom_curto_live   # o bot decide a virada do mes pelo calendario (ver nas_live.tom_curto_live)
    try:
        B = nq_lab.bars("nq")
        ref = mix_lab.juntar([mix_lab.trades(f, "nq", m1, B) for f in L.FONTES], L.MAX_ABERTAS)
    finally:
        D.load_fut1m, mix_lab.load_fut1m, nq_lab.load_fut1m = orig
        mix_lab.IDEIAS["tom-curto"] = tom
    fe = full[full["t1"].notna()]
    assert set(zip(fe["t0"], fe["t1"])) == set(zip(ref["t0"], ref["t1"]))


@pytest.mark.parametrize("corte", ["2025-09-03 14:47", "2025-11-14 20:59", "2026-01-30 21:03", "2026-03-18 15:31", "2026-04-07 03:10", "2026-02-27 21:01", "2025-10-31 20:02"])
def test_sem_lookahead(dados, corte):
    import live.nas_live as L
    m1, full = dados
    T = pd.Timestamp(corte, tz="UTC")
    viv = L.decidir(m1[m1.index < T])
    ult = m1[m1.index < T].index[-1]
    f = full.set_index("t0")
    for r in viv.itertuples(index=False):
        assert r.t0 in f.index, f"trade {r.t0} nao existe no historico completo"
        g = f.loc[r.t0]
        g = g[g["fonte"] == r.fonte].iloc[0] if isinstance(g, pd.DataFrame) else g
        assert np.isclose(g["ent"], r.ent) and np.isclose(g["stop"], r.stop)
        if pd.isna(r.t1):
            folga = pd.Timedelta(hours=1) if r.fonte.startswith("swing") else pd.Timedelta(0)
            assert pd.isna(g["t1"]) or g["t1"] + folga >= ult
        else:
            assert g["t1"] == r.t1 and np.isclose(g["R"], r.R)
    # e nenhuma trade do completo com entrada antes do corte falta no bot
    antes = full[full["t0"] <= ult]
    assert len(antes) == len(viv)


def test_carteira_731_igual_ao_mix_lab(dados, monkeypatch):
    """#D7 Lucid (NAS_CARTEIRA=731; desde 2026-12-07 = #790: 5 pernas intraday, metade no DOL): max 1 aberta, igual ao mix_lab."""
    import mix_lab, nq_lab
    import sr.data as D
    import live.nas_live as L
    m1, _ = dados
    c = L.CARTEIRAS["731"]
    monkeypatch.setattr(L, "FONTES", c["fontes"])
    monkeypatch.setattr(L, "MAX_ABERTAS", c["max"])
    full = L.decidir(m1)
    # o bot usa o custo do CFD (2 pts): com stops curtos (#790, <= 100 pts) o filtro de risco minimo do motor ja muda trades
    monkeypatch.setitem(mix_lab.FUT_COST, "nq", L.CUSTO)
    orig = (D.load_fut1m, mix_lab.load_fut1m, nq_lab.load_fut1m)
    D.load_fut1m = mix_lab.load_fut1m = nq_lab.load_fut1m = lambda key, period=None, adjusted=False: m1.assign(volume=0.0)
    try:
        B = nq_lab.bars("nq")
        # pernas iguais as do mix_lab; empates de hora entre pernas (ex.: Globex e range de segunda no mesmo minuto) decidem-se pela
        # ordem das FONTES, como no bot (o sort do mix_lab.juntar nao e estavel)
        pernas = [mix_lab.trades(f, "nq", m1, B) for f in c["fontes"]]
        ref = L.juntar([p.assign(fonte=f) for p, f in zip(pernas, c["fontes"])], c["max"])
    finally:
        D.load_fut1m, mix_lab.load_fut1m, nq_lab.load_fut1m = orig
    fe = full[full["t1"].notna()]
    assert len(fe) > 50
    assert set(zip(fe["t0"], fe["t1"])) == set(zip(ref["t0"], ref["t1"]))
    assert full["alvo"].notna().all()   # todas as trades levam take profit
    if any(f.endswith("-dol") or "dol3" in f for f in c["fontes"]):   # #790: as pernas do DOL tem o nivel da metade
        assert full["nivel"].notna().sum() > 0.5 * len(full)
