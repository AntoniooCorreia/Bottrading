"""
#247 (2026-12-02, pedido do Antonio): "narrativa" com pros e contras para o NQ. Pesos FIXOS escritos no IDEAS.md antes de correr.
Setup = rejeicao de um FVG ativo de 15m/30m/1h/3h numa vela de 5m, nas sessoes 14:30-16:00 e 01:00-02:30 (Lisboa).
Alvo = liquidez mais proxima no sentido da trade a >= 1R (low resistance liquidity). Cada setup leva uma ficha de pros/contras;
so se toma o setup se a ficha >= limiar (escolhido pela contagem de setups para dar ~3 por semana, sem olhar para o R).
Sem lookahead: FVG, niveis de sessao e topos/fundos so existem depois de fechados/confirmados.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LIS = "Europe/Lisbon"
NS_MIN = 60 * 10 ** 9
TF_W = {"15min": 1.0, "30min": 1.5, "1h": 2.0, "3h": 3.0}
TF_MIN = {"15min": 15, "30min": 30, "1h": 60, "3h": 180}


def _rs(m, rule):
    return m.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()


def _fvgs(b, minutes, tf):
    h, l = b["high"].to_numpy(), b["low"].to_numpy()
    t = b.index.as_unit("ns").asi8 + minutes * NS_MIN
    out = []
    for k in range(2, len(b)):
        if l[k] > h[k - 2]:
            out.append({"t": t[k], "lo": h[k - 2], "hi": l[k], "side": 1, "tf": tf, "touched": False})
        elif h[k] < l[k - 2]:
            out.append({"t": t[k], "lo": h[k], "hi": l[k - 2], "side": -1, "tf": tf, "touched": False})
    return out


def _bias_1h(m5):
    b = _rs(m5, "1h")
    c = b["close"].to_numpy()
    tc = b.index.as_unit("ns").asi8 + 60 * NS_MIN
    gaps = _fvgs(b, 60, "1h")
    act, gi, cur, vals = [], 0, 0, []
    for k in range(len(b)):
        keep = []
        for g in act:
            if g["side"] == -1 and c[k] > g["hi"]:
                cur = 1
            elif g["side"] == 1 and c[k] < g["lo"]:
                cur = -1
            else:
                keep.append(g)
        act = keep[-40:]
        while gi < len(gaps) and gaps[gi]["t"] <= tc[k]:
            act.append(gaps[gi])
            gi += 1
        vals.append(cur)
    s = pd.Series(vals, index=pd.to_datetime(tc, utc=True))
    return s.reindex(s.index.union(m5.index)).ffill().reindex(m5.index).fillna(0).to_numpy()


def _levels(m5):
    """Eventos (t_ns, nome, preco) de liquidez: dia anterior, Asia 00-06h, Londres 07-12h (Lisboa), topos/fundos de 1h."""
    ev = []
    lis = m5.copy()
    lis.index = lis.index.tz_convert(LIS)
    d = lis.resample("1D").agg({"high": "max", "low": "min"}).dropna()
    for t, r in d.iterrows():
        tt = (t + pd.Timedelta(days=1)).tz_convert("UTC").value
        ev += [(tt, "PDH", r["high"]), (tt, "PDL", r["low"])]
    for name, a, b_ in (("Asia", 0, 6), ("Londres", 7, 12)):
        s = lis[(lis.index.hour >= a) & (lis.index.hour < b_)]
        g = s.groupby(s.index.normalize()).agg({"high": "max", "low": "min"})
        for t, r in g.iterrows():
            tt = (t + pd.Timedelta(hours=b_)).tz_convert("UTC").value
            ev += [(tt, name + " high", r["high"]), (tt, name + " low", r["low"])]
    h1 = _rs(m5, "1h")
    hh, ll = h1["high"].to_numpy(), h1["low"].to_numpy()
    t1 = h1.index.as_unit("ns").asi8
    for j in range(2, len(h1) - 2):
        conf = t1[j + 2] + 60 * NS_MIN
        if hh[j] == hh[j - 2:j + 3].max():
            ev.append((conf, "topo 1h", hh[j]))
        if ll[j] == ll[j - 2:j + 3].min():
            ev.append((conf, "fundo 1h", ll[j]))
    ev.sort(key=lambda x: x[0])
    return ev


def setups(m1: pd.DataFrame, cost_pts: float) -> pd.DataFrame:
    """Todos os setups de rejeicao com a ficha (score, pros, contras) e o resultado em R (gestao em 5m)."""
    m5 = _rs(m1, "5min")
    o, h, l, c = (m5[k].to_numpy() for k in ("open", "high", "low", "close"))
    t5 = m5.index.as_unit("ns").asi8
    tclose = t5 + 5 * NS_MIN
    lis = m5.index.tz_convert(LIS)
    mins = np.asarray(lis.hour * 60 + lis.minute)
    ses = np.where((mins >= 870) & (mins < 960), 1, np.where((mins >= 60) & (mins < 150), 2, 0))
    flat = (mins >= 21 * 60) | ((mins >= 8 * 60) & (mins < 14 * 60 + 30))
    day = np.asarray(lis.normalize().asi8)
    bias = _bias_1h(m5)
    gaps = []
    for rule in TF_W:
        gaps += _fvgs(_rs(m1, rule), TF_MIN[rule], rule)
    gaps.sort(key=lambda g: g["t"])
    lev = _levels(m5)
    act, gi, li, pools = [], 0, 0, []
    out, used = [], set()
    i = 30
    n = len(m5)
    while i < n - 1:
        t = tclose[i]
        while gi < len(gaps) and gaps[gi]["t"] <= t5[i]:
            act.append(gaps[gi])
            gi += 1
        while li < len(lev) and lev[li][0] <= t5[i]:
            pools.append(lev[li])
            li += 1
        if i % 12 == 0:
            act = [g for g in act if t - g["t"] < 5 * 86400 * 10 ** 9][-200:]
            pools = [p for p in pools if t - p[0] < 3 * 86400 * 10 ** 9][-300:]
        # gaps furados por esta vela saem; os outros podem ser rejeitados
        cand = None
        alive = []
        for g in act:
            if g["t"] > t5[i]:
                alive.append(g)
                continue
            if (g["side"] == 1 and c[i] < g["lo"]) or (g["side"] == -1 and c[i] > g["hi"]):
                continue                                   # furado: deixa de existir
            entered = (g["side"] == 1 and l[i] <= g["hi"]) or (g["side"] == -1 and h[i] >= g["lo"])
            if entered and ses[i] and (day[i], ses[i]) not in used:
                rej = (g["side"] == 1 and c[i] > g["hi"]) or (g["side"] == -1 and c[i] < g["lo"])
                if rej and (cand is None or TF_W[g["tf"]] > TF_W[cand["tf"]]):
                    cand = g
            if entered:
                g["touched_now"] = True
            alive.append(g)
        if cand is not None:
            side, g = cand["side"], cand
            ent = c[i]
            stop = (min(l[i], g["lo"]) - 2.0) if side == 1 else (max(h[i], g["hi"]) + 2.0)
            risk = abs(ent - stop)
            tgt = None
            for (_, name, px) in sorted(pools, key=lambda p: side * (p[2] - ent)):
                if side * (px - ent) >= risk and risk >= 4 * cost_pts:
                    tgt = (name, px)
                    break
            if tgt is not None:
                pros, cons, sc = [f"rejeicao de FVG de {g['tf']}"], [], TF_W[g["tf"]]
                if bias[i] == side:
                    sc += 2; pros.append("bias de 1h a favor")
                elif bias[i] == -side:
                    sc -= 2; cons.append("bias de 1h contra")
                block = [x for x in alive if x["side"] == -side and x is not g and x["t"] <= t5[i] and
                         ((side == 1 and ent < x["lo"] < tgt[1]) or (side == -1 and tgt[1] < x["hi"] < ent))]
                if block:
                    sc -= 2; cons.append(f"{len(block)} FVG contrario(s) no caminho ate ao alvo")
                else:
                    sc += 2; pros.append(f"caminho livre ate {tgt[0]} (low resistance)")
                rng = h[i] - l[i]
                if rng > 0 and ((side == 1 and c[i] >= h[i] - 0.25 * rng) or (side == -1 and c[i] <= l[i] + 0.25 * rng)):
                    sc += 1; pros.append("vela de rejeicao forte")
                lb = max(0, i - 24)
                if (side == 1 and l[i] < l[lb:i].min() and l[i] <= g["hi"]) or (side == -1 and h[i] > h[lb:i].max() and h[i] >= g["lo"]):
                    sc += 1; pros.append("varreu liquidez de 5m dentro do gap")
                if ses[i] == 1:
                    sc += 1; pros.append("sessao de NY")
                rr = side * (tgt[1] - ent) / risk
                if rr >= 2:
                    sc += 1; pros.append(f"alvo a {rr:.1f}R")
                if t - g["t"] > 2 * 86400 * 10 ** 9:
                    sc -= 1; cons.append("gap com mais de 2 dias")
                if g["touched"]:
                    sc -= 1; cons.append("gap ja tocado antes")
                # resultado (gestao em 5m a partir da vela seguinte; stop e alvo na mesma vela = stop)
                r, k = None, i + 1
                while k < n:
                    if (side == 1 and l[k] <= stop) or (side == -1 and h[k] >= stop):
                        r = -risk; break
                    if (side == 1 and h[k] >= tgt[1]) or (side == -1 and l[k] <= tgt[1]):
                        r = side * (tgt[1] - ent); break
                    if flat[k]:
                        r = side * (o[k] - ent); break
                    k += 1
                if r is not None:
                    out.append({"entry_time": m5.index[i], "exit_time": m5.index[min(k, n - 1)], "side": side,
                                "score": round(sc, 1), "R": (r - cost_pts) / risk, "rr": round(rr, 2), "gap_tf": g["tf"],
                                "alvo": tgt[0], "pros": "; ".join(pros), "contras": "; ".join(cons) or "-",
                                "sessao": "NY" if ses[i] == 1 else "Asia", "day": day[i], "ses": ses[i]})
        for g in alive:
            if g.pop("touched_now", False):
                g["touched"] = True
        act = alive
        i += 1
    return pd.DataFrame(out)


def pick(st: pd.DataFrame, thr: float) -> pd.DataFrame:
    """Toma o 1.o setup com ficha >= limiar em cada sessao; nao abre outra trade enquanto ha uma aberta."""
    if not len(st):
        return st
    s = st[st["score"] >= thr].sort_values("entry_time")
    rows, busy_until, seen = [], None, set()
    for _, r in s.iterrows():
        key = (r["day"], r["ses"])
        if key in seen or (busy_until is not None and r["entry_time"] < busy_until):
            continue
        seen.add(key)
        busy_until = r["exit_time"]
        rows.append(r)
    return pd.DataFrame(rows)
