"""
#249-#251 (2026-12-02): modelo de CONTINUACAO do Antonio no NQ (IDEAS.md), com futuros reais (data/fut1m).
Velas de 1m, indice UTC, precos ajustados entre rolls (as distancias em pontos sao as reais).
Bias de 1h -> gap de 5m "sponsored" a favor -> o preco volta ao gap (manipulacao) -> IFVG de 1m com displacement -> entrada.
Stop para la da manipulacao / do gap; alvo liquidez 1R-2R senao 1R; opcional break-even (#250) e confirmacao do ES (#251).
Sem lookahead: um gap so existe depois de fechada a 3.a vela; o bias de 1h so depois de fechada a hora.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .discricao import Discricao
from .narrativa import _bias_1h, _fvgs, _levels, _rs

NY = "America/New_York"
NS_MIN = 60 * 10 ** 9
H3 = 180 * NS_MIN


def sponsored_gaps(m5: pd.DataFrame, mult: float = 1.5, look: int = 12, minutes: int = 5) -> list[dict]:
    """FVG de 5m cuja vela do meio tem corpo >= mult x a media dos `look` corpos anteriores. t = quando fica conhecido."""
    o, h, l, c = (m5[k].to_numpy() for k in ("open", "high", "low", "close"))
    body = np.abs(c - o)
    avg = pd.Series(body).rolling(look).mean().shift(1).to_numpy()   # media dos corpos antes da vela k
    t = m5.index.as_unit("ns").asi8 + minutes * NS_MIN
    out = []
    for k in range(2, len(m5)):
        m = k - 1
        if not (avg[m] > 0 and body[m] >= mult * avg[m]):
            continue
        if l[k] > h[k - 2] and c[m] > o[m]:
            out.append({"t": t[k], "lo": h[k - 2], "hi": l[k], "side": 1})
        elif h[k] < l[k - 2] and c[m] < o[m]:
            out.append({"t": t[k], "lo": h[k], "hi": l[k - 2], "side": -1})
    return out


def _bias_on(m1: pd.DataFrame) -> np.ndarray:
    m5 = _rs(m1, "5min")
    b5 = _bias_1h(m5)
    return pd.Series(b5, index=m5.index).reindex(m5.index.union(m1.index)).ffill().reindex(m1.index).fillna(0).to_numpy()


def backtest_cont(m1: pd.DataFrame, cost_pts: float, use_be: bool = False, es: pd.DataFrame | None = None,
                  max_risk: float = 50.0, min_risk_cost: float = 4.0, tp_default: float = 1.0,
                  wait: int = 45, disp_mult: float = 1.5, stop_mode: str = "gap",
                  liq_sweep: bool = False, be_mode: str = "gap5", time_exit: str = "flat",
                  filtro: str | None = None, so_ny: bool = False, gap_tfs: tuple = (5,),
                  so_long: bool = False, alvo_min: float = 1.0, alvo_max: float = 2.0,
                  parcial: float | None = None, discricao: bool = False, sessoes: str = "base", max_dia: int = 1,
                  escala: str = "pontos", modelo_dol: bool = False, dol_max: float | None = None,
                  dol_gaps: bool = False, pd_filtro: bool = True, key_todos: bool = False, so_short: bool = False, contra_ontem: bool = False,
                  entrada: str = "1m", bias_tf: int | None = None, iguais: bool = False,
                  bias_fvg1h: bool = False, sweep5: bool = False, debug: tuple | None = None,
                  tol_gap: str | None = None, sem_ny: bool = False, so_asia: bool = False, regime200: bool = False,
                  return_open: bool = False) -> pd.DataFrame:
    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    t1 = m1.index.as_unit("ns").asi8
    n = len(m1)
    ny = m1.index.tz_convert(NY)
    mins = np.asarray(ny.hour * 60 + ny.minute)
    ses = np.where((mins >= 570) & (mins < 660), 1, np.where((mins >= 1200) & (mins < 1290), 2, 0))
    if so_ny:   # #270: so a sessao de NY 9:30
        ses = np.where(ses == 1, 1, 0)
    tday = np.asarray((ny + pd.Timedelta(hours=6)).normalize().asi8)
    # #282/#283 (2026-12-03): limites do stop relativos a volatilidade (ATR diario de 14 dias, so dias ja fechados), em vez de pontos
    # fixos: o NQ foi de ~7 700 (2019) a ~28 700 (2026) e 50 pts nao querem dizer o mesmo nos dois.
    dd_ = pd.DataFrame({"h": m1["high"].to_numpy(), "l": m1["low"].to_numpy(), "c": m1["close"].to_numpy(), "d": tday}).groupby("d").agg(
        h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr_ = np.maximum(dd_["h"] - dd_["l"], np.maximum((dd_["h"] - dd_["c"].shift()).abs(), (dd_["l"] - dd_["c"].shift()).abs()))
    atr_d = pd.Series(tr_.rolling(14).mean().shift(1).to_numpy(), index=dd_.index)
    atr = pd.Series(tday).map(atr_d).to_numpy()
    # #296/#297: direcao da vela diaria de ONTEM (dia de 18:00 a 18:00 NY, ja fechado): +1 subiu, -1 desceu
    dir_d = pd.DataFrame({"o": m1["open"].to_numpy(), "c": m1["close"].to_numpy(), "d": tday}).groupby("d").agg(o=("o", "first"), c=("c", "last"))
    ontem = pd.Series(tday).map(pd.Series(np.sign(dir_d["c"] - dir_d["o"]).shift(1).to_numpy(), index=dir_d.index)).fillna(0).to_numpy()
    flat = ((mins >= 720) & (mins < 1200)) | ((mins >= 180) & (mins < 570))
    if sessoes == "largas":   # #280/#281 (pedido do Antonio: ~3 trades/semana): NY 9:30-12:00, Asia 20:00-23:00, Londres 2:00-5:00 (NY)
        ses = np.where((mins >= 570) & (mins < 720), 1, np.where((mins >= 1200) & (mins < 1380), 2, np.where((mins >= 120) & (mins < 300), 3, 0)))
        if so_ny:
            ses = np.where(ses == 1, 1, 0)
        if sem_ny:   # #414: so Asia e Londres
            ses = np.where(ses == 1, 0, ses)
        if so_asia:   # #418
            ses = np.where(ses == 2, 2, 0)
        flat = ((mins >= 720) & (mins < 1200)) | ((mins >= 540) & (mins < 570))   # fecha as 12:00 e antes da abertura de NY (9:00-9:30)
    bias = _bias_on(m1)
    ctx_dol = None
    if modelo_dol:
        # #288/#289 (modelo do Antonio, 2026-12-03): BIAS = estrutura de 1h (ultimos 2 topos e 2 fundos confirmados: HH+HL alta,
        # LH+LL baixa); DOL = 1.a liquidez por tomar a >= 1R na direcao do bias (alvo); KEY LEVEL = gap sponsored 15m/30m/1h em
        # DISCOUNT (long) ou PREMIUM (short) do range entre o ultimo fundo/topo de 1h e o DOL; espera a manipulacao (wick) e entra no IFVG.
        from .ficha import Contexto
        ctx_dol = Contexto(m1)
        ts_ = t1 // 10 ** 9
        k = np.searchsorted(ctx_dol.sh_t, ts_, side="right"); q = np.searchsorted(ctx_dol.sl_t, ts_, side="right")
        shp = np.concatenate([[np.nan, np.nan], ctx_dol.sh_p]); slp = np.concatenate([[np.nan, np.nan], ctx_dol.sl_p])
        h_up = shp[k + 1] > shp[k]; l_up = slp[q + 1] > slp[q]
        h_dn = shp[k + 1] < shp[k]; l_dn = slp[q + 1] < slp[q]
        bias = np.where(h_up & l_up, 1, np.where(h_dn & l_dn, -1, 0))
        ult_fundo, ult_topo = slp[q + 1], shp[k + 1]
    if bias_fvg1h:   # #304+: bias do #285 (ultimo FVG de 1h desrespeitado) mesmo com o modelo do DOL
        bias = _bias_on(m1)
    if bias_tf:
        # #301+ (leitura do Antonio, 2026-12-03): bias = ultima INVERSAO de um gap de {bias_tf}m (fecho de uma vela de {bias_tf}m para la
        # de um FVG contrario: gap de baixa invertido = bias de alta). Fica ate haver uma inversao no sentido oposto.
        bt = _rs(m1, f"{bias_tf}min")
        cb = bt["close"].to_numpy(); tcb = bt.index.as_unit("ns").asi8 + bias_tf * NS_MIN
        gb = _fvgs(bt, bias_tf, "b"); act_b, gi, cur, vals = [], 0, 0, []
        for k in range(len(bt)):
            keep = []
            for g in act_b:
                if g["side"] == -1 and cb[k] > g["hi"]:
                    cur = 1
                elif g["side"] == 1 and cb[k] < g["lo"]:
                    cur = -1
                else:
                    keep.append(g)
            act_b = keep[-40:]
            while gi < len(gb) and gb[gi]["t"] <= tcb[k]:
                act_b.append(gb[gi]); gi += 1
            vals.append(cur)
        sb = pd.Series(vals, index=pd.to_datetime(tcb, utc=True))
        bias = sb.reindex(sb.index.union(m1.index)).ffill().reindex(m1.index).fillna(0).to_numpy()
    reg = None
    if regime200:   # #423: fecho das 16:00 de ONTEM acima (+1) / abaixo (-1) da media dos ultimos 200 fechos das 16:00
        k16 = np.nonzero(mins == 959)[0]
        dny = np.asarray(ny.normalize().tz_localize(None).asi8)
        c16 = pd.Series(c[k16], index=dny[k16])
        up = np.sign(c16 - c16.rolling(200).mean()).shift(1)
        reg = pd.Series(dny).map(up).fillna(0).to_numpy()
    eqh = []
    if iguais:
        # #301+: RELATIVE EQUAL HIGHS/LOWS = 2 topos (fundos) de 15m (fractal 2+2) a <= 0.02% um do outro; conhecidos quando o 2.o
        # fica confirmado. Entram como DOL (liquidez por cima dos topos / por baixo dos fundos).
        b15 = _rs(m1, "15min"); hh, ll = b15["high"].to_numpy(), b15["low"].to_numpy(); tb = b15.index.as_unit("ns").asi8
        tops = [(tb[k + 2] + 15 * NS_MIN, hh[k]) for k in range(2, len(b15) - 2) if hh[k] > max(hh[k - 1], hh[k - 2], hh[k + 1], hh[k + 2])]
        bots = [(tb[k + 2] + 15 * NS_MIN, ll[k]) for k in range(2, len(b15) - 2) if ll[k] < min(ll[k - 1], ll[k - 2], ll[k + 1], ll[k + 2])]
        for lst, f in ((tops, max), (bots, min)):
            for a in range(1, len(lst)):
                for z in range(max(0, a - 12), a):
                    if lst[a][0] - lst[z][0] < 3 * 86400 * 10 ** 9 and abs(lst[a][1] - lst[z][1]) <= 0.0002 * lst[a][1]:
                        eqh.append((lst[a][0], None, f(lst[a][1], lst[z][1])))
        eqh.sort(key=lambda x: x[0])
    eqt = np.array([x[0] for x in eqh], dtype=np.int64)
    esb = None
    if es is not None:
        eb = pd.Series(_bias_on(es), index=es.index)
        esb = eb.reindex(eb.index.union(m1.index)).ffill().reindex(m1.index).fillna(0).to_numpy()
    m5 = _rs(m1, "5min")
    # #272: gaps de 15m/30m/1h em vez de 5m (pedido do Antonio). Cada gap vive max(3h, 6 velas do seu timeframe).
    sg, g5 = [], []
    for tf in gap_tfs:
        mt = m5 if tf == 5 else _rs(m1, f"{tf}min")
        sg += [{**g, "vida": max(H3, 6 * tf * NS_MIN), "tf": tf} for g in sponsored_gaps(mt, minutes=tf)]
        g5 += _fvgs(mt, tf, f"{tf}m")
    sg.sort(key=lambda g: g["t"]); g5.sort(key=lambda g: g["t"])
    if key_todos:   # #293 (Antonio, 2026-12-03): qualquer gap de 15m+ pode ser key level (nao so os sponsored), desde que haja entry model
        tfmin = {f"{tf}m": tf for tf in gap_tfs}
        sg = [{"t": g["t"], "lo": g["lo"], "hi": g["hi"], "side": g["side"], "vida": max(H3, 6 * tfmin[g["tf"]] * NS_MIN),
               "tf": tfmin[g["tf"]]} for g in g5]
    # #274/#275 (pedido do Antonio): BE so quando aparece um gap de 5m SPONSORED a favor da trade (bullish no long, bearish no short)
    sp5 = sponsored_gaps(m5, minutes=5)
    # #298+ (Antonio, 2026-12-03: "SL protegido e DOL seguro"): entrada confirmada no 5m. Depois do toque no key level e da
    # manipulacao, espera que uma vela de 5m FECHE para la do ultimo topo (long) / fundo (short) de 5m feito ANTES da wick (CHoCH)
    # com corpo >= 1.5x a media de 20 corpos de 5m. O fundo/topo da manipulacao fica PROTEGIDO (partiu estrutura) -> SL la.
    m5t = m5.index.as_unit("ns").asi8
    h5, l5, c5, o5 = (m5[k].to_numpy() for k in ("high", "low", "close", "open"))
    b5 = np.abs(c5 - o5); avg5 = pd.Series(b5).rolling(20).mean().shift(1).to_numpy()
    fr_h = [(m5t[k + 2] + 5 * NS_MIN, h5[k], m5t[k]) for k in range(2, len(m5) - 2)
            if h5[k] > max(h5[k - 1], h5[k - 2], h5[k + 1], h5[k + 2])]
    fr_l = [(m5t[k + 2] + 5 * NS_MIN, l5[k], m5t[k]) for k in range(2, len(m5) - 2)
            if l5[k] < min(l5[k - 1], l5[k - 2], l5[k + 1], l5[k + 2])]
    frh_c = np.array([x[0] for x in fr_h], dtype=np.int64); frl_c = np.array([x[0] for x in fr_l], dtype=np.int64)
    disc = Discricao(m1)   # 2026-12-03: volume, choppiness e liquidez a volta do SL/alvo (ficha de cada trade; filtro se discricao=True)
    sp5t = {sd: np.array([g["t"] for g in sp5 if g["side"] == sd], dtype=np.int64) for sd in (1, -1)}
    sgt = np.array([g["t"] for g in sg], dtype=np.int64)
    ctx = None
    if filtro:   # #268/#269: filtros da ficha (sr/ficha.py), so com informacao conhecida antes da entrada
        from sr.ficha import Contexto
        ctx = Contexto(m1)
    g5t = np.array([g["t"] for g in g5], dtype=np.int64)
    lev = _levels(m5)
    body = np.abs(c - o)
    avgb = pd.Series(body).rolling(20).mean().shift(1).to_numpy()

    # #307+ (Antonio, 2026-12-03): o stophunt pode fechar um pouco para la do gap. Com tol_gap, o gap so morre no FECHO de uma vela de
    # 5m para la dele por mais de: "gap" = 25% da altura do gap; "atr" = 2% do ATR diario de 14 dias.
    fecho5 = ((mins + 1) % 5 == 0)
    def morto(g, i):
        tol = 0.25 * (g["hi"] - g["lo"]) if tol_gap == "gap" else 0.02 * (atr[i] if np.isfinite(atr[i]) else 0.0)
        return (g["side"] == 1 and c[i] < g["lo"] - tol) or (g["side"] == -1 and c[i] > g["hi"] + tol)
    act, si, li, pools, small = [], 0, 0, [], []
    trades, done_days, n_dia = [], set(), {}
    arm, pos = None, None
    for i in range(3, n):
        t = t1[i]
        while si < len(sg) and sg[si]["t"] <= t:
            act.append(dict(sg[si])); si += 1
        while li < len(lev) and lev[li][0] <= t:
            pools.append(lev[li]); li += 1
        if i % 30 == 0:
            act = [g for g in act if t - g["t"] < g["vida"]]
            pools = [p for p in pools if t - p[0] < 3 * 86400 * 10 ** 9][-300:]
        if l[i - 1] > h[i - 3]:
            small.append((i - 1, h[i - 3], l[i - 1], 1))
        elif h[i - 1] < l[i - 3]:
            small.append((i - 1, h[i - 1], l[i - 3], -1))
        small = small[-80:]
        if pos is not None:
            side, ent, stop, tp, ti, be_lvl, risk, s0, info = pos
            hs = (l[i] <= stop) if side == 1 else (h[i] >= stop)
            if parcial and not info.get("p1") and not hs and side * ((h[i] if side == 1 else l[i]) - (ent + side * parcial * risk)) >= 0:
                # #277: fecha METADE a +1R e o SL da outra metade vai para a entrada (a zeros); o resto segue para o alvo
                info["p1"] = True; info["be_t"] = t1[i]
                stop = ent; pos = (side, ent, ent, tp, ti, None, risk, s0, info)
            ht = (h[i] >= tp) if side == 1 else (l[i] <= tp)
            if time_exit == "flat":
                ex = stop if hs else tp if ht else (o[i] if flat[i] else None)
            else:   # #265/#266: sem saida por tempo, so TP ou SL (se abrir ja para la do stop, sai na abertura: gap)
                gap_sl = (o[i] <= stop) if side == 1 else (o[i] >= stop)
                gap_tp = (o[i] >= tp) if side == 1 else (o[i] <= tp)
                ex = o[i] if (gap_sl or gap_tp) else stop if hs else tp if ht else None
            if ex is not None:
                rr_ = (0.5 * parcial + 0.5 * side * (ex - ent) / risk) if info.get("p1") else side * (ex - ent) / risk
                trades.append({"entry_time": m1.index[ti], "exit_time": m1.index[i], "side": side, "sessao": s0,
                               "risk_pts": risk, "R": rr_ - cost_pts / risk, "be": stop == ent, "saida": ex, **info})
                pos = None
            elif be_lvl is not None and ((side == 1 and h[i] >= be_lvl) or (side == -1 and l[i] <= be_lvl)):
                info["be_t"] = t1[i]   # 2026-12-03: hora em que o stop passou para a entrada
                pos = (side, ent, ent, tp, ti, None, risk, s0, info)
            elif be_mode == "spons5" and stop != ent and side * (c[i] - ent) > 0 and \
                    np.searchsorted(sp5t[side], t1[i] + NS_MIN, side="right") > np.searchsorted(sp5t[side], t1[ti] + NS_MIN, side="right"):
                # depois da entrada fechou um gap de 5m sponsored a favor e a trade esta a ganhar -> SL para a entrada (a zeros)
                info["be_t"] = t1[i]
                pos = (side, ent, ent, tp, ti, None, risk, s0, info)
            elif stop != ent and side * (c[i] - ent) > 0 and (
                    (time_exit == "be" and flat[i]) or
                    (time_exit == "cons" and i - ti >= 30 and h[i - 29:i + 1].max() - l[i - 29:i + 1].min() < 0.5 * risk)):
                # PA lenta: #265 = chegou a hora de fecho da janela; #266 = 30 min com range < 0.5R. Em lucro -> stop para a entrada
                info["be_t"] = t1[i]
                pos = (side, ent, ent, tp, ti, None, risk, s0, info)
            continue
        # gaps furados (fecho para la do outro lado) morrem
        if tol_gap is None:
            act = [g for g in act if not ((g["side"] == 1 and c[i] < g["lo"]) or (g["side"] == -1 and c[i] > g["hi"]))]
        elif fecho5[i]:
            act = [g for g in act if not morto(g, i)]
        if ses[i] == 0 or tday[i] in done_days or bias[i] == 0:
            if ses[i] == 0:
                arm = None
            continue
        side = int(bias[i])
        if (so_short and side != -1) or (contra_ontem and ontem[i] == side) or (reg is not None and reg[i] != side):   # #295 so shorts; #296/#297 so contra a vela de ontem
            arm = None
            continue
        if so_long and side != 1:   # #273: so compras (o NQ sobe; os longs sao melhores em todos os modelos)
            arm = None
            continue
        if arm is not None and arm["side"] != side:
            arm = None
        if arm is None:
            hit = None
            for g in act:
                if g["side"] == side and t - g["t"] < g["vida"] and ((side == 1 and l[i] <= g["hi"]) or (side == -1 and h[i] >= g["lo"])):
                    if hit is None or g["t"] > hit["t"]:
                        hit = g
            if hit is not None:
                arm = {"side": side, "gap": hit, "i0": i, "start": max(0, i - 20), "ext": i}
            continue
        gp = arm["gap"]
        if debug is not None and debug[0] <= t <= debug[1]:
            _dp = avgb[i] > 0 and body[i] >= disp_mult * avgb[i] and (c[i] > o[i] if side == 1 else c[i] < o[i])
            print(f"[dbg] {m1.index[i]:%H:%M} side {side} gap {gp.get('tf')}m {gp['lo']:.2f}-{gp['hi']:.2f} toque {m1.index[arm['i0']]:%H:%M} ext {l[arm['ext']] if side == 1 else h[arm['ext']]:.2f} disp {_dp} corpo {body[i]:.1f} media {avgb[i]:.1f} pos {pos is not None} dia_cheio {tday[i] in done_days}")
        gp = arm["gap"]
        furou = ((side == 1 and c[i] < gp["lo"]) or (side == -1 and c[i] > gp["hi"])) if tol_gap is None else (fecho5[i] and morto(gp, i))
        if furou or i - arm["i0"] > wait:
            arm = None
            continue
        if (side == 1 and l[i] <= l[arm["ext"]]) or (side == -1 and h[i] >= h[arm["ext"]]):
            arm["ext"] = i
        if entrada == "m5":
            j = np.searchsorted(m5t, t1[i] - 4 * NS_MIN)
            if j >= len(m5t) or m5t[j] != t1[i] - 4 * NS_MIN:
                continue   # so no fecho de uma vela de 5m
            if not (avg5[j] > 0 and b5[j] >= disp_mult * avg5[j] and (c5[j] > o5[j] if side == 1 else c5[j] < o5[j])):
                continue
            t_ext = t1[arm["ext"]]
            fr, frc = (fr_h, frh_c) if side == 1 else (fr_l, frl_c)
            kf = np.searchsorted(frc, t1[i] + NS_MIN, side="right") - 1   # swings ja confirmados
            while kf >= 0 and fr[kf][2] + 5 * NS_MIN > t_ext:   # o swing tem de ser ANTES da wick
                kf -= 1
            if kf < 0 or t_ext - fr[kf][2] > 6 * 3600 * 10 ** 9:
                continue
            lvl = fr[kf][1]
            if not ((side == 1 and c5[j] > lvl and (j == 0 or c5[j - 1] <= lvl)) or (side == -1 and c5[j] < lvl and (j == 0 or c5[j - 1] >= lvl))):
                continue
        else:
          disp = avgb[i] > 0 and body[i] >= disp_mult * avgb[i] and (c[i] > o[i] if side == 1 else c[i] < o[i])
          if not disp:
              continue
          ifvg = any(g[3] == -side and arm["start"] <= g[0] < i and
                   ((side == 1 and c[i] > g[2] and c[i - 1] <= g[2]) or (side == -1 and c[i] < g[1] and c[i - 1] >= g[1]))
                   for g in small)
          if not ifvg:
              continue
        if sweep5:   # #304 (trade do Antonio 03-12 9:50 NY): a manipulacao tem de varrer um fundo (long) / topo (short) de 5m das 2h antes
            t_ext = t1[arm["ext"]]; px_ext = l[arm["ext"]] if side == 1 else h[arm["ext"]]
            fr, frc = (fr_l, frl_c) if side == 1 else (fr_h, frh_c)
            kf = np.searchsorted(frc, t1[arm["i0"]], side="right")
            if not any(t_ext - fr[z][2] <= 2 * 3600 * 10 ** 9 and ((side == 1 and px_ext < fr[z][1]) or (side == -1 and px_ext > fr[z][1]))
                       for z in range(max(0, kf - 30), kf)):
                arm = None
                continue
        if esb is not None and esb[i] != side:
            arm = None
            continue
        if liq_sweep:   # #262/#264: a manipulacao tem de varrer liquidez real (PDH/PDL, Asia/Londres, topo/fundo 1h) conhecida antes do toque
            t0a, ex_px = t1[arm["i0"]], (l[arm["ext"]] if side == 1 else h[arm["ext"]])
            ref = o[arm["i0"]]
            swept = [p for p in pools if p[0] <= t0a and ((side == 1 and ex_px < p[2] < ref) or (side == -1 and ref < p[2] < ex_px))]
            if not swept:
                arm = None
                continue
        if ctx is not None:
            _, e = ctx.estrutura(int(t // 10 ** 9), side, c[i], 0.0)   # inclui a vela i (ja fechada: entrada no fecho), nao a seguinte
            ok = e["favor"] == 2 if filtro == "estrutura" else (e["p24"] < 0.5 if side == 1 else e["p24"] > 0.5)
            if not ok:
                arm = None
                continue
        ent = c[i]
        arm_i0 = arm["i0"]
        if stop_mode == "wick":   # #252: no fim da wick da manipulacao + 1 tick
            stop = (l[arm["ext"]] - 0.25) if side == 1 else (h[arm["ext"]] + 0.25)
        else:
            stop = (min(l[arm["ext"]], gp["lo"]) - 1.0) if side == 1 else (max(h[arm["ext"]], gp["hi"]) + 1.0)
        ext_i = arm["ext"]
        risk = abs(ent - stop)
        arm = None
        if escala == "atr":   # stop maximo 0.25x ATR diario (= 50 pts com o NQ de 2023); minimo max(4x custos, 0.04x ATR)
            if not np.isfinite(atr[i]) or risk > 0.25 * atr[i] or risk < max(min_risk_cost * cost_pts, 0.04 * atr[i]):
                continue
        elif risk > max_risk or risk < min_risk_cost * cost_pts:
            continue
        if modelo_dol:
            # DOL: liquidez ja conhecida e ainda por tomar, a >= 1R na direcao do bias (a mais proxima)
            dol = None
            cands = list(pools)
            if iguais:
                ke = np.searchsorted(eqt, t, side="right")
                cands += [x for x in eqh[max(0, ke - 200):ke] if t - x[0] < 3 * 86400 * 10 ** 9]
            if dol_gaps:   # #291+ (Antonio): qualquer gap de 15m+ ainda por tocar a frente tambem pode ser o DOL (alvo = 1.o toque no gap)
                kg = np.searchsorted(g5t, t, side="right")
                for g in g5[max(0, kg - 600):kg]:
                    if t - g["t"] < 3 * 86400 * 10 ** 9:
                        cands.append((g["t"], None, g["lo"] if side == 1 else g["hi"]))
            for (tl, _, px) in sorted(cands, key=lambda p: side * (p[2] - ent)):
                if side * (px - ent) < risk:
                    continue
                kk = np.searchsorted(t1, tl)
                if (side == 1 and h[kk:i + 1].max(initial=-1e18) < px) or (side == -1 and l[kk:i + 1].min(initial=1e18) > px):
                    dol = px
                    break
            if dol is None or (dol_max is not None and side * (dol - ent) > dol_max * risk):
                continue   # sem DOL, ou DOL longe demais para a win rate que o Antonio quer (#290)
            ref = ult_fundo[i] if side == 1 else ult_topo[i]   # inicio do range (ultimo fundo de 1h no long, topo no short)
            if not np.isfinite(ref):
                continue
            meio = (ref + dol) / 2
            if pd_filtro and ((side == 1 and not (ref < gp["hi"] <= meio)) or (side == -1 and not (meio <= gp["lo"] < ref))):
                continue   # key level fora do discount (long) / premium (short)
            pools_ = []
        tgt = None
        for (_, _, px) in sorted(pools if not modelo_dol else [], key=lambda p: side * (p[2] - ent)):
            rr = side * (px - ent) / risk
            if alvo_min <= rr <= alvo_max:
                tgt = px
                break
        tp = dol if modelo_dol else (tgt if tgt is not None else ent + side * (tp_default if alvo_min <= 1.0 else alvo_min) * risk)
        be = None
        if use_be and be_mode == "liq":   # #263/#264: BE quando o preco toca a 1.a liquidez real entre a entrada e o alvo
            for (_, _, px) in pools:
                if side * (px - ent) > 0 and side * (tp - px) > 0 and (be is None or side * (px - be) < 0):
                    be = px
        elif use_be and be_mode == "1r":   # #271: BE so quando a trade anda +1R a favor (pedido do Antonio)
            be = ent + side * risk if side * (tp - (ent + side * risk)) > 0 else None
        elif use_be and be_mode == "gap5s":   # #267: BE so num gap de 5m contrario que seja SPONSORED (nota do Antonio)
            k5 = np.searchsorted(sgt, t, side="right")
            for g in sg[max(0, k5 - 60):k5]:
                if g["side"] == -side and t - g["t"] < 2 * 86400 * 10 ** 9:
                    edge = g["lo"] if side == 1 else g["hi"]
                    if side * (edge - ent) > 0 and side * (tp - edge) > 0 and (be is None or side * (edge - be) < 0):
                        be = edge
        elif use_be and be_mode == "gap5":
            k5 = np.searchsorted(g5t, t, side="right")
            for g in g5[max(0, k5 - 60):k5]:
                if g["side"] == -side and t - g["t"] < 2 * 86400 * 10 ** 9:
                    edge = g["lo"] if side == 1 else g["hi"]
                    if side * (edge - ent) > 0 and side * (tp - edge) > 0 and (be is None or side * (edge - be) < 0):
                        be = edge
        dd = disc.tudo(i, side, ent, stop, tp)
        if discricao and not Discricao.passa(dd):   # #278/#279: choppy, volume fraco ou liquidez colada ao SL -> nao entra
            continue
        info = {**dd, "ent": ent, "sl": stop, "tp": tp, "be_lvl": be, "gap_lo": gp["lo"], "gap_hi": gp["hi"], "gap_t": pd.Timestamp(gp["t"], tz="UTC"), "gap_tf": gp.get("tf", 5),
                "toque": m1.index[arm_i0], "wick": m1.index[ext_i], "es_bias": int(esb[i]) if esb is not None else None, "bias": side}
        pos = (side, ent, stop, tp, i, be, risk, {1: "NY 9:30", 2: "Asia 20:00", 3: "Londres 2:00"}[int(ses[i])], info)
        n_dia[tday[i]] = n_dia.get(tday[i], 0) + 1
        if n_dia[tday[i]] >= max_dia:
            done_days.add(tday[i])
    if return_open and pos is not None:   # demo ao vivo (live/nq_paper.py): a trade ainda aberta no fim dos dados
        side, ent, stop, tp, ti, be_lvl, risk, s0, info = pos
        trades.append({"entry_time": m1.index[ti], "exit_time": None, "side": side, "sessao": s0, "risk_pts": risk, "R": None,
                       "be": stop == ent, "saida": None, **info})
    return pd.DataFrame(trades)
