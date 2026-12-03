"""'Discricao' do bot (pedido do Antonio, 2026-12-03): antes de entrar, olhar como um trader olha.
Tudo so com o passado (velas ja fechadas). Usado como filtro no backtest (sr/continuacao.py, discricao=True) e na ficha de cada trade.

- volume relativo: volume dos ultimos 30 min / mediana do volume nos mesmos 30 min (hora do dia) dos 20 dias anteriores
  (> 1 = mais gente do que o normal a esta hora);
- choppiness (Choppiness Index 14 em velas de 5m): < 38 tendencia limpa, > 62 lateral/choppy; usamos < 50 como "nao choppy";
- liquidez por baixo do SL (long) / por cima (short): niveis de liquidez ainda por tomar (PDH/PDL, Asia, Londres, topos/fundos de 1h)
  ate 0.5R para la do SL = iman de stop hunt;
- resistencia ate ao alvo: niveis por tomar entre a entrada e o TP.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .narrativa import _levels, _rs

NS = 60 * 10 ** 9
DAY = 86400 * 10 ** 9

# limites fixos (registados no IDEAS.md a 2026-12-03 antes de correr os testes #278/#279)
CHOP_MAX = 50.0
RVOL_MIN = 1.0
IMAN_MAX = 1


class Discricao:
    def __init__(self, m1: pd.DataFrame):
        self.T = m1.index.as_unit("ns").asi8
        self.H, self.L, self.C = m1["high"].to_numpy(), m1["low"].to_numpy(), m1["close"].to_numpy()
        v = m1["volume"].to_numpy() if "volume" in m1 else np.zeros(len(m1))
        self.cumv = np.concatenate([[0.0], np.cumsum(v)])
        m5 = _rs(m1, "5min")
        self.t5 = m5.index.as_unit("ns").asi8
        self.h5, self.l5, self.c5 = m5["high"].to_numpy(), m5["low"].to_numpy(), m5["close"].to_numpy()
        lev = _levels(m5)
        self.LT = np.array([x[0] for x in lev], dtype=np.int64)
        self.LP = np.array([x[2] for x in lev], dtype=float)

    def rvol(self, i: int) -> float:
        T, cv = self.T, self.cumv
        v30 = cv[i + 1] - cv[max(0, i - 29)]
        ref = []
        for d in range(1, 21):
            j = np.searchsorted(T, T[i] - d * DAY, side="right") - 1
            if j > 30 and abs((T[i] - T[j]) - d * DAY) < 2 * NS:
                ref.append(cv[j + 1] - cv[j - 29])
        if len(ref) < 5:
            return float("nan")
        med = float(np.median(ref))
        return v30 / med if med > 0 else float("nan")

    def chop(self, i: int) -> float:
        k = np.searchsorted(self.t5, self.T[i] - 4 * NS, side="right")   # so velas de 5m ja fechadas
        if k < 16:
            return float("nan")
        hh, ll, cc = self.h5[k - 14:k], self.l5[k - 14:k], self.c5[k - 15:k]
        tr = np.maximum(hh, cc[1:]) - np.minimum(ll, cc[1:])
        rng = hh.max() - ll.min()
        return float(100 * np.log10(tr.sum() / rng) / np.log10(14)) if rng > 0 else 100.0

    def liquidez(self, i: int, side: int, ent: float, sl: float, tp: float) -> tuple[int, int]:
        """(niveis por tomar entre a entrada e o TP, niveis por tomar ate 0.5R para la do SL)."""
        T, H, L = self.T, self.H, self.L
        risk = abs(ent - sl)
        q = np.searchsorted(self.LT, T[i], side="right")
        a = np.searchsorted(self.LT, T[i] - 3 * DAY)
        res = iman = 0
        for z in range(a, q):
            px, tk = self.LP[z], np.searchsorted(T, self.LT[z])
            if side == 1:
                if ent < px < tp and H[tk:i + 1].max(initial=-1e18) < px:
                    res += 1
                if sl - 0.5 * risk <= px < sl and L[tk:i + 1].min(initial=1e18) > px:
                    iman += 1
            else:
                if tp < px < ent and L[tk:i + 1].min(initial=1e18) > px:
                    res += 1
                if sl < px <= sl + 0.5 * risk and H[tk:i + 1].max(initial=-1e18) < px:
                    iman += 1
        return res, iman

    def tudo(self, i: int, side: int, ent: float, sl: float, tp: float) -> dict:
        res, iman = self.liquidez(i, side, ent, sl, tp)
        return {"rvol": self.rvol(i), "chop": self.chop(i), "resist": res, "iman_sl": iman}

    @staticmethod
    def passa(d: dict) -> bool:
        """Filtro fixo: nao choppy, volume acima do normal, sem 2+ niveis de liquidez colados ao SL."""
        return (np.isfinite(d["chop"]) and d["chop"] < CHOP_MAX and np.isfinite(d["rvol"]) and d["rvol"] >= RVOL_MIN
                and d["iman_sl"] <= IMAN_MAX)

    @staticmethod
    def texto(d: dict) -> str:
        ch = d["chop"]
        est = "tendencia limpa" if ch < 38 else "choppy (lateral)" if ch > 62 else "misto"
        rv = d["rvol"]
        return (f"Volume: {rv:.2f}x o normal a esta hora ({'acima' if rv >= 1 else 'abaixo'} do normal). "
                f"Choppiness: {ch:.0f} ({est}). Liquidez por tomar ate ao alvo: {d['resist']}. "
                f"Liquidez colada ao SL (ate 0.5R para la): {d['iman_sl']}{' -> iman de stop hunt' if d['iman_sl'] >= 2 else ''}.")
