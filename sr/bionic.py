"""
#253/#254 (2026-12-02): modelo do mentor BionicNQ ("4 Pillars to Profitability"), regras em IDEAS.md.
Liquidez -> sweep em premium/discount de preco E de tempo, a tocar um FVG de 15m+ (condicao) -> iFVG de 1m com displacement
-> entrada; SL no fim da wick do sweep; TP na liquidez do outro lado (#253) ou 1R-2R (#254). NQ futuro real, 1m, indice UTC.
Sem lookahead: niveis so existem depois de fechados, FVG so depois da 3.a vela, tudo decidido no fecho da vela.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .narrativa import _bias_1h, _fvgs, _levels, _rs

NY = "America/New_York"
NS_MIN = 60 * 10 ** 9
DAY = 1440 * NS_MIN
SESSION_POOLS = {"PDH", "PDL", "PWH", "PWL", "Asia high", "Asia low", "Londres high", "Londres low"}


def _week_levels(m5: pd.DataFrame) -> list:
    ny = m5.copy()
    ny.index = ny.index.tz_convert(NY)
    w = ny.resample("W-FRI").agg({"high": "max", "low": "min"}).dropna()
    ev = []
    for t, r in w.iterrows():   # semana acaba sexta; fica conhecida no domingo as 18:00 NY
        tt = (t.normalize() + pd.Timedelta(days=2, hours=18)).tz_convert("UTC").value
        ev += [(tt, "PWH", r["high"]), (tt, "PWL", r["low"])]
    return ev


def backtest_bionic(m1: pd.DataFrame, cost_pts: float, tp_mode: str = "dol", max_risk: float = 50.0,
                    min_risk_cost: float = 4.0, wait: int = 30, disp_mult: float = 1.5, setup: str = "htf", day_rule: str = "1trade", min_pilares: int = 0,
                    return_open: bool = False) -> pd.DataFrame:
    """setup='htf': #253/#254 (condicao FVG 15m+ obrigatoria). setup='sessao': #255 (so liquidez de sessao/dia/semana, condicao opcional).
    day_rule='1trade': 1 trade por dia; '1loss': varias por dia ate a 1.a perda (#256-#258). min_pilares: #258 (>= 2 de 3)."""
    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    t1 = m1.index.as_unit("ns").asi8
    n = len(m1)
    ny = m1.index.tz_convert(NY)
    mins = np.asarray(ny.hour * 60 + ny.minute)
    ses = np.where((mins >= 570) & (mins < 690), 1, np.where((mins >= 1200) & (mins < 1320), 2, 0))
    tday = np.asarray((ny + pd.Timedelta(hours=6)).normalize().asi8)
    flat = ((mins >= 720) & (mins < 1200)) | ((mins >= 180) & (mins < 570))
    m5 = _rs(m1, "5min")
    # range das ultimas 24h (so velas fechadas antes desta)
    hi24 = m1["high"].rolling("24h").max().shift(1).to_numpy()
    lo24 = m1["low"].rolling("24h").min().shift(1).to_numpy()
    b5 = _bias_1h(m5)
    bias = pd.Series(b5, index=m5.index).reindex(m5.index.union(m1.index)).ffill().reindex(m1.index).fillna(0).to_numpy()
    body = np.abs(c - o)
    avgb = pd.Series(body).rolling(20).mean().shift(1).to_numpy()
    # liquidez
    lev = sorted(_levels(m5) + _week_levels(m5), key=lambda x: x[0])
    # FVG de 15m/30m/1h (condicoes), com o indice da vela de 1m a partir da qual existem
    zones = []
    for rule, mm, lab in (("15min", 15, "15m"), ("30min", 30, "30m"), ("1h", 60, "1h")):
        for g in _fvgs(_rs(m1, rule), mm, lab):
            g["k"] = int(np.searchsorted(t1, g["t"]))
            zones.append(g)
    zones.sort(key=lambda g: g["t"])

    highs, lows = [], []        # liquidez ativa: [t, nome, preco]
    li, zi, act = 0, 0, []
    small = []
    opens = {}
    trades, done_days = [], set()
    arm, pos = None, None
    for i in range(3, n):
        t = t1[i]
        while li < len(lev) and lev[li][0] <= t:
            tt, nm, px = lev[li]
            (highs if nm in ("PDH", "PWH", "Asia high", "Londres high", "topo 1h") else lows).append([tt, nm, px])
            li += 1
        while zi < len(zones) and zones[zi]["t"] <= t:
            act.append(zones[zi]); zi += 1
        if i % 60 == 0:
            highs = [p for p in highs if t - p[0] < 8 * DAY]
            lows = [p for p in lows if t - p[0] < 8 * DAY]
            act = [z for z in act if t - z["t"] < 5 * DAY]
        if l[i - 1] > h[i - 3]:
            small.append((i - 1, h[i - 3], l[i - 1], 1))
        elif h[i - 1] < l[i - 3]:
            small.append((i - 1, h[i - 1], l[i - 3], -1))
        small = small[-80:]
        if mins[i] in (570, 600, 1200, 1260):
            opens[(tday[i], mins[i])] = o[i]
        # liquidez varrida nesta vela (sai da lista; se for na sessao pode ser o sweep)
        swh = [p for p in highs if h[i] > p[2]]
        swl = [p for p in lows if l[i] < p[2]]
        if swh:
            highs = [p for p in highs if h[i] <= p[2]]
        if swl:
            lows = [p for p in lows if l[i] >= p[2]]

        if pos is not None:
            side, ent, stop, tp, ti, risk, info = pos
            fav = (h[i] - ent) if side == 1 else (ent - l[i])
            adv = (ent - l[i]) if side == 1 else (h[i] - ent)
            info["mfe"] = max(info["mfe"], fav / risk)
            info["mae"] = max(info["mae"], adv / risk)
            hs = (l[i] <= stop) if side == 1 else (h[i] >= stop)
            ht = (h[i] >= tp) if side == 1 else (l[i] <= tp)
            ex = stop if hs else tp if ht else (o[i] if flat[i] else None)
            if ex is not None:
                info["mfe"], info["mae"] = round(min(info["mfe"], 9.99), 2), round(min(info["mae"], 1.0), 2)
                rr_ = (side * (ex - ent) - cost_pts) / risk
                trades.append({**info, "exit_time": m1.index[i], "saida": float(ex), "R": rr_,
                               "motivo": "SL" if hs else "TP" if ht else "tempo", "minutos": i - ti})
                if day_rule == "1loss" and rr_ < 0:
                    done_days.add(info["_tday"])
                pos = None
            continue
        if ses[i] == 0 or tday[i] in done_days:
            arm = None
            continue
        sopen = (570, 600) if ses[i] == 1 else (1200, 1260)
        # 1) sweep + premium/discount + condicao + tempo -> arma
        for side, sw in ((-1, swh), (1, swl)):
            if not sw or (arm is not None and i - arm["i0"] <= wait):
                continue
            if setup == "sessao":
                sw = [p for p in sw if p[1] in SESSION_POOLS]
                if not sw:
                    continue
            pool = max(sw, key=lambda p: p[2]) if side == -1 else min(sw, key=lambda p: p[2])
            ext = h[i] if side == -1 else l[i]
            if not np.isfinite(hi24[i]) or hi24[i] <= lo24[i]:
                continue
            mid = (hi24[i] + lo24[i]) / 2
            if (side == -1 and ext <= mid) or (side == 1 and ext >= mid):
                continue
            ops = [opens[(tday[i], m)] for m in sopen if (tday[i], m) in opens]
            if not ops or (side == -1 and not all(c[i] > x for x in ops)) or (side == 1 and not all(c[i] < x for x in ops)):
                continue
            rx = h[max(0, i - 15):i + 1].max() if side == -1 else l[max(0, i - 15):i + 1].min()
            cond = None
            for z in reversed(act):
                if z["side"] != side or z["k"] >= i:   # short precisa de FVG bearish (side -1)
                    continue
                if side == -1 and not (rx >= z["lo"]):
                    continue
                if side == 1 and not (rx <= z["hi"]):
                    continue
                seg = c[z["k"]:i + 1]   # inclui a vela do sweep
                if len(seg) and ((side == -1 and seg.max() > z["hi"]) or (side == 1 and seg.min() < z["lo"])):
                    continue   # um corpo ja fechou atraves: condicao invalida
                cond = z
                break
            if cond is None and setup != "sessao":
                continue
            arm = {"side": side, "i0": i, "ext": i, "pool": pool, "cond": cond, "start": max(0, i - 20),
                   "prem": (ext - lo24[i]) / (hi24[i] - lo24[i]), "depth": abs(ext - pool[2])}
            break
        if arm is None or arm["i0"] == i:
            continue
        side = arm["side"]
        if i - arm["i0"] > wait:
            arm = None
            continue
        cz = arm["cond"]
        if cz is not None and ((side == -1 and c[i] > cz["hi"]) or (side == 1 and c[i] < cz["lo"])):   # corpo fechou atraves da condicao: invalida
            arm = None
            continue
        if (side == -1 and h[i] >= h[arm["ext"]]) or (side == 1 and l[i] <= l[arm["ext"]]):
            arm["ext"] = i
            continue
        # 2) confirmacao: iFVG de 1m com displacement
        disp = avgb[i] > 0 and body[i] >= disp_mult * avgb[i] and (c[i] < o[i] if side == -1 else c[i] > o[i])
        if not disp:
            continue
        g = next((g for g in reversed(small) if g[3] == -side and arm["start"] <= g[0] < i and
                  ((side == -1 and c[i] < g[1] and c[i - 1] >= g[1]) or (side == 1 and c[i] > g[2] and c[i - 1] <= g[2]))), None)
        if g is None:
            continue
        ent = c[i]
        stop = h[arm["ext"]] + 0.25 if side == -1 else l[arm["ext"]] - 0.25
        risk = abs(ent - stop)
        a = arm
        arm = None
        if risk > max_risk or risk < min_risk_cost * cost_pts:
            continue
        opp = sorted([p for p in (lows if side == -1 else highs) if side * (p[2] - ent) > 0], key=lambda p: abs(p[2] - ent))
        tgt = next((p for p in opp if abs(p[2] - ent) / risk >= 1.0), None)
        if tp_mode == "dol":
            if tgt is None or abs(tgt[2] - ent) / risk > 3.0:
                continue
            tp = tgt[2]
        else:
            t12 = next((p for p in opp if 1.0 <= abs(p[2] - ent) / risk <= 2.0), None)
            tgt = t12
            tp = t12[2] if t12 is not None else ent + side * risk
        lr = bool(tgt is not None and any(q is not tgt and abs(q[2] - tgt[2]) <= 5.0 for q in opp))
        if min_pilares and (int(a["cond"] is not None) + int(bias[i] == side) + int(not lr)) < min_pilares:
            continue
        z = a["cond"] or {"tf": None, "lo": np.nan, "hi": np.nan, "t": a["pool"][0]}
        info = {"mfe": 0.0, "mae": 0.0, "prem": round(float(a["prem"]), 2), "bias1h": int(bias[i]), "disp": round(float(body[i] / avgb[i]), 1),
                "rr_alvo": round(abs(tp - ent) / risk, 2), "sweep_pts": round(float(h[a["ext"]] - a["pool"][2] if side == -1 else a["pool"][2] - l[a["ext"]]), 2),
                "min_sessao": int(mins[i] - (570 if ses[i] == 1 else 1200)),"entry_time": m1.index[i], "side": side, "sessao": "Asia 20:00" if ses[i] == 2 else "NY 9:30", "risk_pts": risk,
                "ent": float(ent), "sl": float(stop), "tp": float(tp), "alvo": tgt[1] if tgt is not None else "1R",
                "lr": lr, "liq": a["pool"][1], "liq_px": float(a["pool"][2]), "liq_t": pd.Timestamp(a["pool"][0], tz="UTC"),
                "sweep_t": m1.index[a["i0"]], "wick_t": m1.index[a["ext"]],
                "cond_tf": z["tf"], "cond_lo": float(z["lo"]), "cond_hi": float(z["hi"]), "cond_t": pd.Timestamp(z["t"], tz="UTC"),
                "ifvg_lo": float(g[1]), "ifvg_hi": float(g[2]), "ifvg_t": m1.index[g[0]], "be_lvl": None}
        info["_tday"] = tday[i]
        pos = (side, ent, stop, tp, i, risk, info)
        if day_rule == "1trade":
            done_days.add(tday[i])
    if return_open and pos is not None:   # demo ao vivo (live/nq_paper.py): a trade ainda aberta no fim dos dados
        side, ent, stop, tp, ti, risk, info = pos
        trades.append({**info, "exit_time": None, "saida": None, "R": None, "motivo": "aberta", "minutos": n - 1 - ti})
    return pd.DataFrame(trades)
