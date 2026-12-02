"""
#248 (2026-12-02): setup do Antonio no NQ, com as regras ditas por ele (IDEAS.md). Velas de 1m, indice UTC.
Sessoes NY 9:30-11:00 e 20:00-21:30 (hora de NY); 1 trade por dia; zona = FVG ativo de 15m/30m/1h do lado do bias de 1h;
entrada = displacement de 1m ou IFVG de 1m ate 60 min depois do toque; stop protegido; alvo liquidez entre 1R e 2R (senao 1R);
break-even quando o preco toca um FVG de 5m contrario que estava no caminho. Sem lookahead (tudo so depois de fechado).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .narrativa import _bias_1h as _bias_5m_input, _fvgs, _levels, _rs

NY = "America/New_York"
NS_MIN = 60 * 10 ** 9


def backtest_v2(m1: pd.DataFrame, cost_pts: float, max_risk: float = 50.0, min_risk_cost: float = 4.0,
                tp_default: float = 1.0, use_be: bool = True) -> pd.DataFrame:
    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    t1 = m1.index.as_unit("ns").asi8
    n = len(m1)
    ny = m1.index.tz_convert(NY)
    mins = np.asarray(ny.hour * 60 + ny.minute)
    ses = np.where((mins >= 570) & (mins < 660), 1, np.where((mins >= 1200) & (mins < 1290), 2, 0))
    # dia de negociacao (comeca as 18:00 NY): a sessao das 20:00 pertence ao dia seguinte
    tday = np.asarray((ny + pd.Timedelta(hours=6)).normalize().asi8)
    flat = ((mins >= 720) & (mins < 1200)) | ((mins >= 180) & (mins < 570))     # 12:00-20:00 e 03:00-9:30 NY
    m5 = _rs(m1, "5min")
    b5 = _bias_5m_input(m5)
    bias = pd.Series(b5, index=m5.index).reindex(m5.index.union(m1.index)).ffill().reindex(m1.index).fillna(0).to_numpy()
    zones = []
    for rule, mm in (("15min", 15), ("30min", 30), ("1h", 60)):
        zones += _fvgs(_rs(m1, rule), mm, rule)
    zones.sort(key=lambda g: g["t"])
    g5 = _fvgs(m5, 5, "5m")
    g5t = np.array([g["t"] for g in g5], dtype=np.int64)
    lev = _levels(m5)
    body = np.abs(c - o)
    avgb = pd.Series(body).rolling(20).mean().shift(1).to_numpy()
    hi5 = pd.Series(h).rolling(5).max().shift(1).to_numpy()
    lo5 = pd.Series(l).rolling(5).min().shift(1).to_numpy()

    act, zi, li, pools = [], 0, 0, []
    small = []                 # FVG de 1m recentes (i_criacao, baixo, cima, lado)
    trades, done_days = [], set()
    arm, pos = None, None
    for i in range(3, n):
        t = t1[i]
        while zi < len(zones) and zones[zi]["t"] <= t:
            act.append(zones[zi]); zi += 1
        while li < len(lev) and lev[li][0] <= t:
            pools.append(lev[li]); li += 1
        if i % 30 == 0:
            act = [z for z in act if t - z["t"] < 5 * 86400 * 10 ** 9][-150:]
            pools = [p for p in pools if t - p[0] < 3 * 86400 * 10 ** 9][-300:]
        # FVG de 1m da vela i-1 (fechada)
        if l[i - 1] > h[i - 3]:
            small.append((i - 1, h[i - 3], l[i - 1], 1))
        elif h[i - 1] < l[i - 3]:
            small.append((i - 1, h[i - 1], l[i - 3], -1))
        small = small[-80:]
        if pos is not None:
            side, ent, stop, tp, ti, be_lvl, risk = pos
            hs = (l[i] <= stop) if side == 1 else (h[i] >= stop)
            ht = (h[i] >= tp) if side == 1 else (l[i] <= tp)
            ex = stop if hs else tp if ht else (o[i] if flat[i] else None)
            if ex is not None:
                trades.append({"entry_time": m1.index[ti], "exit_time": m1.index[i], "side": side,
                               "R": (side * (ex - ent) - cost_pts) / risk, "be": stop == ent})
                pos = None
            elif be_lvl is not None and ((side == 1 and h[i] >= be_lvl) or (side == -1 and l[i] <= be_lvl)):
                pos = (side, ent, ent, tp, ti, None, risk)
            continue
        # zonas furadas saem
        act = [z for z in act if not ((z["side"] == 1 and c[i] < z["lo"]) or (z["side"] == -1 and c[i] > z["hi"])) or z["t"] > t]
        if ses[i] == 0 or tday[i] in done_days or bias[i] == 0:
            if ses[i] == 0:
                arm = None
            continue
        side = int(bias[i])
        if arm is None or arm["side"] != side:
            hit = None
            for z in act:
                if z["side"] == side and z["t"] <= t and ((side == 1 and l[i] <= z["hi"] and c[i] >= z["lo"]) or
                                                          (side == -1 and h[i] >= z["lo"] and c[i] <= z["hi"])):
                    if hit is None or z["tf"] == "30min":
                        hit = z
            if hit is not None:
                arm = {"side": side, "zone": hit, "i0": i, "start": max(0, i - 60), "ext": i}
            continue
        if (side == 1 and l[i] <= l[arm["ext"]]) or (side == -1 and h[i] >= h[arm["ext"]]):
            arm["ext"] = i
        if i - arm["i0"] > 60:
            arm = None
            continue
        disp = (avgb[i] > 0 and body[i] >= 2 * avgb[i] and ((side == 1 and c[i] > o[i] and c[i] > hi5[i]) or
                                                             (side == -1 and c[i] < o[i] and c[i] < lo5[i])))
        ifvg = any(g[3] == -side and g[0] >= arm["start"] and g[0] < i and
                   ((side == 1 and c[i] > g[2] and c[i - 1] <= g[2]) or (side == -1 and c[i] < g[1] and c[i - 1] >= g[1]))
                   for g in small)
        if not (disp or ifvg):
            continue
        z = arm["zone"]
        ent = c[i]
        if z["tf"] == "30min":
            stop = (z["lo"] - 1.0) if side == 1 else (z["hi"] + 1.0)
            stop = min(stop, l[arm["ext"]] - 1.0) if side == 1 else max(stop, h[arm["ext"]] + 1.0)
        else:
            stop = (l[arm["ext"]] - 1.0) if side == 1 else (h[arm["ext"]] + 1.0)
        risk = abs(ent - stop)
        arm = None
        if risk > max_risk or risk < min_risk_cost * cost_pts:
            continue
        tgt = None
        for (_, _, px) in sorted(pools, key=lambda p: side * (p[2] - ent)):
            rr = side * (px - ent) / risk
            if 1.0 <= rr <= 2.0:
                tgt = px
                break
        tp = tgt if tgt is not None else ent + side * tp_default * risk
        # FVG de 5m contrario no caminho -> break-even quando o preco lhe toca
        k5 = np.searchsorted(g5t, t, side="right")
        be = None
        for g in g5[max(0, k5 - 60):k5]:
            if g["side"] == -side and t - g["t"] < 2 * 86400 * 10 ** 9:
                edge = g["lo"] if side == 1 else g["hi"]
                if side * (edge - ent) > 0 and side * (tp - edge) > 0:
                    if be is None or side * (edge - be) < 0:
                        be = edge
        pos = (side, ent, stop, tp, i, be if use_be else None, risk)
        done_days.add(tday[i])
    return pd.DataFrame(trades)
