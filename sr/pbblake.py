"""
Modelo do PB Blake (ICT), regras mecanicas confirmadas pelo Antonio a 2026-12-02 (ver IDEAS.md #245/#246), velas de 1m.

- Sessoes de entrada (Lisboa): NY 14:30-16:00 e Asia 01:00-02:30; sai de tudo as 21:00 (NY) e 08:00 (Asia); 1 trade por sessao.
- Bias (1h): o ultimo FVG de 1h desrespeitado (corpo fecha atraves dele) decide: FVG de baixa furado para cima -> long;
  FVG de alta furado para baixo -> short.
- Zona chave: o preco entra num FVG ativo de 15m/1h/4h do lado certo (short: FVG de baixa; long: FVG de alta), < 5 dias, nao furado.
- Perna: do extremo dos 60 min antes do toque ate ao extremo seguinte. Entrada: o FVG da perna no timeframe mais alto de 1 a 5 min;
  entra a mercado no fecho da vela desse timeframe que fecha atraves de todos esses gaps (IFVG), ate 60 min depois do extremo.
- Stop no extremo da perna; alvo tp_r * R; risco minimo 4x o custo. Conservador: stop e alvo na mesma vela = stop.
Sem lookahead: um FVG so existe depois do fecho da 3.a vela; velas de N min so contam depois de fechadas.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

LIS = "Europe/Lisbon"
NS_MIN = 60 * 10 ** 9


def _rs(m1: pd.DataFrame, rule: str) -> pd.DataFrame:
    return m1.resample(rule, label="left", closed="left").agg(
        {"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()


def _fvgs(b: pd.DataFrame, minutes: int):
    """Lista de (t_criacao_ns, baixo, cima, lado). lado +1 = FVG de alta (low[k] > high[k-2]); -1 = de baixa."""
    h, l = b["high"].to_numpy(), b["low"].to_numpy()
    t = b.index.as_unit("ns").asi8 + minutes * NS_MIN      # so existe depois de a vela k fechar
    out = []
    for k in range(2, len(b)):
        if l[k] > h[k - 2]:
            out.append((t[k], h[k - 2], l[k], 1))
        elif h[k] < l[k - 2]:
            out.append((t[k], h[k], l[k - 2], -1))
    return out


def _bias_1h(m1: pd.DataFrame) -> pd.Series:
    """+1/-1/0 em cada minuto: sentido do ultimo FVG de 1h desrespeitado (fecho de 1h atraves dele)."""
    b = _rs(m1, "1h")
    c = b["close"].to_numpy()
    t_close = b.index.as_unit("ns").asi8 + 60 * NS_MIN
    gaps = _fvgs(b, 60)
    active, gi, out_t, out_v, cur = [], 0, [], [], 0
    for k in range(len(b)):
        while gi < len(gaps) and gaps[gi][0] <= t_close[k]:
            if gaps[gi][0] < t_close[k]:
                active.append(gaps[gi])
            else:
                active.append(gaps[gi])
            gi += 1
        keep = []
        for g in active:
            if g[0] >= t_close[k]:
                keep.append(g)        # criado nesta vela: ainda nao pode ser furado por ela
                continue
            if g[3] == -1 and c[k] > g[2]:
                cur = 1               # FVG de baixa furado para cima
            elif g[3] == 1 and c[k] < g[1]:
                cur = -1              # FVG de alta furado para baixo
            else:
                keep.append(g)
        active = keep[-40:]
        out_t.append(t_close[k])
        out_v.append(cur)
    s = pd.Series(out_v, index=pd.to_datetime(out_t, utc=True))
    return s.reindex(s.index.union(m1.index)).ffill().reindex(m1.index).fillna(0)


def backtest_pbblake(m1: pd.DataFrame, tp_r: float, cost_pts: float, min_risk_cost: float = 4.0) -> pd.DataFrame:
    m1 = m1.copy()
    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    times = m1.index.as_unit("ns").asi8
    n = len(m1)
    lis = m1.index.tz_convert(LIS)
    mins = lis.hour * 60 + lis.minute
    ses = np.where((mins >= 14 * 60 + 30) & (mins < 16 * 60), 1, np.where((mins >= 60) & (mins < 150), 2, 0))
    ses_day = (lis.normalize().asi8 // 10 ** 9).astype(np.int64)
    flat = ((mins >= 21 * 60) | ((mins >= 8 * 60) & (mins < 14 * 60 + 30)))   # fora das janelas de gestao
    bias = _bias_1h(m1).to_numpy()

    # FVG de 15m/1h/4h (zonas chave)
    htf = []
    for rule, mm in (("15min", 15), ("1h", 60), ("4h", 240)):
        htf += _fvgs(_rs(m1, rule), mm)
    htf.sort(key=lambda g: g[0])
    # velas de 1-5 min (fechadas) para os FVG da perna e o fecho de inversao
    ltf = {}
    for N in (1, 2, 3, 4, 5):
        b = m1 if N == 1 else _rs(m1, f"{N}min")
        g = _fvgs(b, N)
        ltf[N] = {"t_close": b.index.as_unit("ns").asi8 + N * NS_MIN, "close": b["close"].to_numpy(),
                  "gaps": g, "gt": np.array([x[0] for x in g], dtype=np.int64)}

    trades, used_ses = [], set()
    zones, zi = [], 0
    pos = None
    arm = None        # setup armado: dict(lado, t_toque, inicio da perna)
    i = 61
    while i < n:
        t = times[i]
        while zi < len(htf) and htf[zi][0] <= t:
            zones.append(list(htf[zi]))
            zi += 1
        # gerir posicao (1m)
        if pos is not None:
            side, ent, stop, tp, ti = pos
            hit_stop = (l[i] <= stop) if side == 1 else (h[i] >= stop)
            hit_tp = (h[i] >= tp) if side == 1 else (l[i] <= tp)
            ex = None
            if hit_stop:
                ex = stop
            elif hit_tp:
                ex = tp
            elif flat[i]:
                ex = o[i]
            if ex is not None:
                r = (side * (ex - ent) - cost_pts) / abs(ent - stop)
                trades.append({"entry_time": m1.index[ti], "exit_time": m1.index[i], "side": side, "R": r})
                pos = None
            i += 1
            continue
        # limpar zonas furadas ou velhas
        if i % 15 == 0:
            zones = [z for z in zones if t - z[0] < 5 * 86400 * 10 ** 9 and
                     not ((z[3] == -1 and c[i - 1] > z[2]) or (z[3] == 1 and c[i - 1] < z[1]))][-120:]
        sk = (ses_day[i], ses[i])
        if ses[i] == 0 or sk in used_ses or bias[i] == 0:
            arm = None if ses[i] == 0 else arm
            i += 1
            continue
        side = int(bias[i])
        if arm is None or arm["side"] != side:
            # toque numa zona do lado certo (short: preco sobe para dentro de um FVG de baixa)
            hit = False
            for z in zones:
                if z[3] == -side and z[0] < t:
                    if (side == -1 and h[i] >= z[1] and c[i] <= z[2]) or (side == 1 and l[i] <= z[2] and c[i] >= z[1]):
                        hit = True
                        break
            if hit:
                st = i - 60 + (int(np.argmin(l[i - 60:i + 1])) if side == -1 else int(np.argmax(h[i - 60:i + 1])))
                arm = {"side": side, "start": st, "ext": i}
            i += 1
            continue
        # armado: atualiza o extremo da perna
        if (side == -1 and h[i] >= h[arm["ext"]]) or (side == 1 and l[i] <= l[arm["ext"]]):
            arm["ext"] = i
        if t - times[arm["ext"]] > 60 * NS_MIN:
            arm = None
            i += 1
            continue
        t0, t1 = times[arm["start"]], times[arm["ext"]]
        # FVG da perna (contra o lado da trade) no timeframe mais alto de 1-5 min
        gap_N, lim = None, None
        for N in (5, 4, 3, 2, 1):
            G = ltf[N]
            lo_i = np.searchsorted(G["gt"], t0 + N * NS_MIN, side="left")
            hi_i = np.searchsorted(G["gt"], min(t1 + N * NS_MIN, t), side="right")
            gs = [g for g in G["gaps"][lo_i:hi_i] if g[3] == -side]
            if gs:
                gap_N = N
                lim = min(g[1] for g in gs) if side == -1 else max(g[2] for g in gs)
                break
        if gap_N is not None:
            L = ltf[gap_N]
            k = np.searchsorted(L["t_close"], t + NS_MIN, side="right") - 1   # ultima vela de N min fechada ate ao fim deste minuto
            if k >= 0 and L["t_close"][k] == t + NS_MIN and L["t_close"][k] > t1:
                cl = L["close"][k]
                if (side == -1 and cl < lim) or (side == 1 and cl > lim):
                    ent = c[i]
                    stop = h[arm["ext"]] if side == -1 else l[arm["ext"]]
                    risk = abs(ent - stop)
                    if risk >= min_risk_cost * cost_pts and i + 1 < n:
                        tp = ent + side * tp_r * risk
                        pos = (side, ent, stop, tp, i)
                        used_ses.add(sk)
                    arm = None
        i += 1
    return pd.DataFrame(trades)
