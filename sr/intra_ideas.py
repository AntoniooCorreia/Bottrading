"""Ideias intraday do NQ com stops ao preco (noite de testes 2026-12-04, #400+). Cada funcao: m1 -> lista de sinais
(i, lado, entrada, stop, alvo, i_fim) para sr/intraday.simular. Horas de Nova Iorque. Parametros fixos (registados no IDEAS.md
antes de correr). So usam velas ja fechadas antes da entrada."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .intraday import mapa_fim, tempo

NAN = float("nan")


def _base(m1):
    T = tempo(m1)
    o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
    return T, o, h, l, c


def _atr_d(m1, T):
    """ATR de 14 dias (dia de negociacao 18:00-18:00 NY), so dias ja fechados, por vela."""
    df = pd.DataFrame({"h": m1["high"].to_numpy(), "l": m1["low"].to_numpy(), "c": m1["close"].to_numpy(), "d": T["tday"]})
    g = df.groupby("d").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(g["h"] - g["l"], np.maximum((g["h"] - g["c"].shift()).abs(), (g["l"] - g["c"].shift()).abs()))
    a = pd.Series(tr.rolling(14).mean().shift(1).to_numpy(), index=g.index)
    return pd.Series(T["tday"]).map(a).to_numpy()


def _primeiro(mins, dia, alvo_min):
    """dict dia -> indice da vela com minuto == alvo_min (a 1.a desse dia)."""
    k = np.nonzero(mins == alvo_min)[0]
    return dict(zip(dia[k], k))


# ---------------------------------------------------------------- #400 ORB de 5 minutos (Zarattini, Barbon e Aziz 2023)
def orb5(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    fim = mapa_fim(T, 960)
    p930, p935 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 575)
    out = []
    for d, i0 in p930.items():
        i5 = p935.get(d)
        if i5 is None or i5 - i0 != 5:
            continue
        op, cl = o[i0], c[i5 - 1]
        hi, lo = h[i0:i5].max(), l[i0:i5].min()
        if cl > op:
            out.append((i5, 1, o[i5], lo, NAN, fim[i5]))
        elif cl < op:
            out.append((i5, -1, o[i5], hi, NAN, fim[i5]))
    return out


# ---------------------------------------------------------------- #401 rutura do range dos primeiros 30 minutos (Crabel)
def orb30(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    fim = mapa_fim(T, 960)
    p930, p1000 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 600)
    out = []
    for d, i0 in p930.items():
        i1 = p1000.get(d)
        if i1 is None or i1 - i0 != 30:
            continue
        hi, lo = h[i0:i1].max(), l[i0:i1].min()
        meio = (hi + lo) / 2
        j = i1
        while j + 1 < len(c) and dia[j] == d and mins[j] < 720:
            if c[j] > hi:
                out.append((j + 1, 1, o[j + 1], meio, NAN, fim[j + 1])); break
            if c[j] < lo:
                out.append((j + 1, -1, o[j + 1], meio, NAN, fim[j + 1])); break
            j += 1
    return out


# ---------------------------------------------------------------- #402 VWAP: desvio de 2 sigmas -> volta a VWAP
def vwap2(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    v = m1["volume"].to_numpy().astype(float)
    tp = (h + l + c) / 3
    cash = (mins >= 570) & (mins < 960)
    key = np.where(cash, dia, -1)
    df = pd.DataFrame({"k": key, "pv": np.where(cash, tp * v, 0.0), "v": np.where(cash, v, 0.0), "p2v": np.where(cash, tp * tp * v, 0.0)})
    g = df.groupby("k")
    cpv, cv, cp2 = g["pv"].cumsum().to_numpy(), g["v"].cumsum().to_numpy(), g["p2v"].cumsum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        vw = cpv / cv
        sd = np.sqrt(np.maximum(cp2 / cv - vw * vw, 0))
    fim = mapa_fim(T, 955)
    out, feito = [], set()
    n = len(c)
    for j in np.nonzero(cash & (mins >= 600) & (mins < 900))[0]:
        if j + 1 >= n or not np.isfinite(sd[j]) or sd[j] <= 0:
            continue
        for lado in (1, -1):
            if (dia[j], lado) in feito:
                continue
            if (lado == 1 and c[j] < vw[j] - 2 * sd[j]) or (lado == -1 and c[j] > vw[j] + 2 * sd[j]):
                ent = o[j + 1]
                dist = lado * (vw[j] - ent)
                if dist <= 0:
                    continue
                out.append((j + 1, lado, ent, ent - lado * 1.5 * dist, vw[j], fim[j + 1]))
                feito.add((dia[j], lado))
    return out


# ---------------------------------------------------------------- #403 deriva da noite (Lou, Polk e Skouras 2019)
def noite(m1):
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    p1600 = _primeiro(mins, dia, 960)
    p930 = _primeiro(mins, dia, 570)
    dias = sorted(p930)
    prox = {dias[k]: dias[k + 1] for k in range(len(dias) - 1)}
    out = []
    for d, i in p1600.items():
        if dow[i] == 4 or not np.isfinite(a[i]):
            continue   # sexta: nao segura o fim de semana
        if d not in prox:
            if i > p930.get(dias[-1], -1) if dias else True:   # demo: 16:00 de hoje sem 9:30 de amanha nos dados -> fica aberta
                out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, len(o)))
            continue
        j = p930.get(prox[d])
        if j is None or j <= i or (j - i) > 24 * 60:
            continue
        out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, j))
    return out


# ---------------------------------------------------------------- ICT: FVG de 1m numa janela depois de varrer um range
def _corpo_medio(o, c):
    b = np.abs(c - o)
    return b, pd.Series(b).rolling(20).mean().shift(1).to_numpy()


def silver(m1, janelas=((600, 660, 570, 600, 720),), alvo_r=2.0):
    """janelas: (ini, fim, ref_ini, ref_fim, sair) em minutos NY. Dentro de [ini, fim): depois de o preco varrer o minimo (maximo) do
    range [ref_ini, ref_fim) desse dia, o 1.o FVG de 1m de alta (baixa) com a vela do meio forte (corpo >= 1.5x a media de 20)
    arma um limite no topo (fundo) do FVG; entra se tocar nos 20 min seguintes (antes do fim da janela). Stop no fim da 1.a vela
    do FVG; alvo 2R; sai na abertura da vela das `sair` (minutos NY) se nada bateu."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    b, mb = _corpo_medio(o, c)
    n = len(c)
    out = []
    for (ini, fim_, ri, rf, sair) in janelas:
        fim = mapa_fim(T, sair)
        ref = {}
        sel = np.nonzero((mins >= ri) & (mins < rf))[0]
        for k in sel:
            r = ref.setdefault(dia[k], [-1e18, 1e18])
            r[0] = max(r[0], h[k]); r[1] = min(r[1], l[k])
        usado = set()
        varreu = {}
        for k in np.nonzero((mins >= ini) & (mins < fim_))[0]:
            d = dia[k]
            if d not in ref or d in usado or k < 2:
                continue
            rh, rl = ref[d]
            s = varreu.setdefault(d, [False, False])
            if l[k - 2] < rl or l[k - 1] < rl:
                s[0] = True
            if h[k - 2] > rh or h[k - 1] > rh:
                s[1] = True
            forte = np.isfinite(mb[k - 1]) and b[k - 1] >= 1.5 * mb[k - 1]
            if not forte:
                continue
            lado = 0
            if s[0] and l[k] > h[k - 2] and c[k - 1] > o[k - 1]:
                lado, lim, stop = 1, h[k - 2], l[k - 2] - 0.25
            elif s[1] and h[k] < l[k - 2] and c[k - 1] < o[k - 1]:
                lado, lim, stop = -1, l[k - 2], h[k - 2] + 0.25
            if not lado:
                continue
            usado.add(d)
            for j in range(k + 1, min(k + 21, n)):
                if dia[j] != d or mins[j] >= fim_:
                    break
                if (lado == 1 and l[j] <= lim) or (lado == -1 and h[j] >= lim):
                    ent = min(lim, o[j]) if lado == 1 else max(lim, o[j])
                    out.append((j, lado, ent, stop, ent + lado * alvo_r * abs(ent - stop), fim[j]))
                    break
    return out


def silver_am(m1):
    return silver(m1, ((600, 660, 570, 600, 720),))


def silver_3(m1):
    # Londres 3:00-4:00 (range 00:00-03:00, sai as 5:00), NY AM 10:00-11:00 (range 9:30-10:00, sai as 12:00),
    # NY PM 14:00-15:00 (range 12:00-13:30, sai as 16:00)
    return silver(m1, ((180, 240, 0, 180, 300), (600, 660, 570, 600, 720), (840, 900, 720, 810, 960)))


# ---------------------------------------------------------------- varrimento do range de uma sessao e volta para dentro
def sweep_range(m1, ref=(1200, 1440), janela=(120, 300), sair=570, min_r=1.0):
    """Range de referencia [ref) (pode atravessar a meia-noite: 20:00-24:00 = Asia) do dia de negociacao. Na janela: se o preco
    passa o maximo (minimo) do range e uma vela de 5m FECHA de volta dentro -> short (long) na abertura seguinte; stop no extremo
    do varrimento + 1 tick; alvo = o outro lado do range (so entra se o alvo estiver a >= 1R). 1 por dia. Sai as `sair`."""
    T, o, h, l, c = _base(m1)
    mins, tday = T["mins"], T["tday"]
    n = len(c)
    r_ini, r_fim = ref
    sel = (mins >= r_ini) & (mins < r_fim)
    df = pd.DataFrame({"h": h[sel], "l": l[sel], "k": tday[sel]})
    R = df.groupby("k").agg(h=("h", "max"), l=("l", "min"))
    rh = pd.Series(tday).map(R["h"]).to_numpy(); rl = pd.Series(tday).map(R["l"]).to_numpy()
    fim = mapa_fim(T, sair)
    out, feito, ext = [], set(), {}
    for k in np.nonzero((mins >= janela[0]) & (mins < janela[1]))[0]:
        d = tday[k]
        if d in feito or not np.isfinite(rh[k]):
            continue
        e = ext.setdefault(d, [-1e18, 1e18])
        e[0] = max(e[0], h[k]); e[1] = min(e[1], l[k])
        if (mins[k] + 1) % 5 or k + 1 >= n:
            continue   # so no fecho de uma vela de 5m
        if e[0] > rh[k] and c[k] < rh[k]:
            ent, stop, alvo = o[k + 1], e[0] + 0.25, rl[k]
            if (ent - alvo) >= min_r * (stop - ent) > 0:
                out.append((k + 1, -1, ent, stop, alvo, fim[k + 1])); feito.add(d); continue
        if e[1] < rl[k] and c[k] > rl[k]:
            ent, stop, alvo = o[k + 1], e[1] - 0.25, rh[k]
            if (alvo - ent) >= min_r * (ent - stop) > 0:
                out.append((k + 1, 1, ent, stop, alvo, fim[k + 1])); feito.add(d)
    return out


def judas_londres(m1):
    return sweep_range(m1, ref=(1200, 1440), janela=(120, 300), sair=570)


def ny_varre_londres(m1):
    return sweep_range(m1, ref=(120, 300), janela=(570, 660), sair=720)


def rompe_range(m1, ref=(120, 300), janela=(570, 660), sair=960):
    """#408: 1.o fecho de 5m fora do range de referencia (do mesmo dia de negociacao) dentro da janela -> a favor; stop no meio
    do range; sem alvo; sai as `sair`. 1 por dia."""
    T, o, h, l, c = _base(m1)
    mins, tday = T["mins"], T["tday"]
    n = len(c)
    sel = (mins >= ref[0]) & (mins < ref[1])
    R = pd.DataFrame({"h": h[sel], "l": l[sel], "k": tday[sel]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    rh = pd.Series(tday).map(R["h"]).to_numpy(); rl = pd.Series(tday).map(R["l"]).to_numpy()
    fim = mapa_fim(T, sair)
    out, feito = [], set()
    for k in np.nonzero((mins >= janela[0]) & (mins < janela[1]) & ((mins + 1) % 5 == 0))[0]:
        d = tday[k]
        if d in feito or not np.isfinite(rh[k]) or k + 1 >= n:
            continue
        meio = (rh[k] + rl[k]) / 2
        if c[k] > rh[k]:
            out.append((k + 1, 1, o[k + 1], meio, NAN, fim[k + 1])); feito.add(d)
        elif c[k] < rl[k]:
            out.append((k + 1, -1, o[k + 1], meio, NAN, fim[k + 1])); feito.add(d)
    return out


def ny_rompe_londres(m1):
    return rompe_range(m1)


def orb5_rvol(m1):
    T = tempo(m1)
    mins, dia = T["mins"], T["dia"]
    v = m1["volume"].to_numpy().astype(float)
    sel = (mins >= 570) & (mins < 575)
    vd = pd.DataFrame({"v": v[sel], "d": dia[sel]}).groupby("d")["v"].sum()
    rel = vd / vd.rolling(14).mean().shift(1)
    ok = set(rel[rel >= 1.5].index)
    return [s for s in orb5(m1) if dia[s[0]] in ok]


def _c16(m1, T):
    c = m1["close"].to_numpy()
    k = np.nonzero(T["mins"] == 959)[0]   # fecho da vela das 15:59 = fecho das 16:00
    return pd.Series(c[k], index=T["dia"][k])


def noite_reg(m1):
    T = tempo(m1)
    c16 = _c16(m1, T)
    ok = set(c16.index[(c16 > c16.rolling(200).mean()).to_numpy()])
    return [s for s in noite(m1) if T["dia"][s[0]] in ok]


def tom(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p16 = _primeiro(mins, dia, 960)
    chaves = sorted(p16)
    x = chaves[-1]   # o .asi8 pode vir em s/ms/us/ns conforme a resolucao do indice
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    mes = pd.to_datetime(chaves, unit=unid).to_period("M")
    out = []
    for k in range(len(chaves) - 4):
        if mes[k] != mes[k + 1]:          # dias[k] = ultimo dia do mes; dias[k+3] = 3.o dia do mes seguinte
            i, j = p16[chaves[k]], p16[chaves[k + 3]]
            if np.isfinite(a[i]):
                out.append((i, 1, o[i], o[i] - a[i], NAN, j))
    return out


def noite_reg15(m1):
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    return [(i, 1, e, e - 1.5 * a[i], al, j) for (i, _, e, _, al, j) in noite_reg(m1)]


def orb5_tend(m1):
    T = tempo(m1)
    c16 = _c16(m1, T)
    up = (c16 > c16.rolling(200).mean()).shift(1)   # regime de ontem (fecho das 16:00 de ontem)
    reg = dict(zip(c16.index, up.to_numpy()))
    out = []
    for s in orb5(m1):
        r = reg.get(T["dia"][s[0]])
        if r is None or r != r:
            continue
        if (s[1] == 1 and r) or (s[1] == -1 and not r):
            out.append(s)
    return out


def ultima_meia_hora(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p1530, p1600 = _primeiro(mins, dia, 930), _primeiro(mins, dia, 960)
    k16 = np.nonzero(mins == 959)[0]
    c16 = dict(zip(dia[k16], c[k16]))
    dias = sorted(p1530)
    out = []
    for z in range(1, len(dias)):
        d = dias[z]; i = p1530[d]; j = p1600.get(d)
        ant = c16.get(dias[z - 1])
        if j is None or ant is None or not np.isfinite(a[i]) or j - i != 30:
            continue
        r = c[i - 1] - ant
        if r == 0:
            continue
        lado = 1 if r > 0 else -1
        out.append((i, lado, o[i], o[i] - lado * 0.1 * a[i], NAN, j))
    return out


def pre_feriado(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p930, p16, p1255 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960), _primeiro(mins, dia, 775)
    chaves = sorted(p930)
    x = chaves[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    datas = pd.to_datetime(chaves, unit=unid)
    tem = set(datas.normalize())
    out = []
    for k in range(1, len(chaves) - 1):
        prox_util = datas[k] + pd.offsets.BDay(1)
        if prox_util.normalize() in tem or prox_util > datas[-1]:
            continue
        i = p16.get(chaves[k - 1]); j = p1255.get(chaves[k])
        if i is None or j is None or j <= i or not np.isfinite(a[i]):
            continue
        out.append((i, 1, o[i], o[i] - a[i], NAN, j))
    return out


def terca(m1):
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    p16 = _primeiro(mins, dia, 960)
    k16 = np.nonzero(mins == 959)[0]
    c16 = dict(zip(dia[k16], c[k16]))
    ch = sorted(p16)
    out = []
    for z in range(1, len(ch) - 1):
        i = p16[ch[z]]
        if dow[i] != 0 or ch[z] not in c16 or ch[z - 1] not in c16 or not np.isfinite(a[i]):
            continue
        if c16[ch[z]] < c16[ch[z - 1]]:
            j = p16[ch[z + 1]]
            if dow[j] == 1:
                out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, j))
    return out


def _regime_dias(m1, T):
    c16 = _c16(m1, T)
    return set(c16.index[(c16 > c16.rolling(200).mean()).to_numpy()])


def noite_x(m1, ent_min=960, dias_sem=(0, 1, 2, 3), max_h=24, stop_atr=0.5):
    """Long na abertura da vela das ent_min do dia (dow em dias_sem), regime ligado (fecho das 16:00 desse dia; para entradas antes
    das 16:00 usa o de ontem), sai na abertura das 9:30 do dia de negociacao seguinte; stop stop_atr x ATR diario."""
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    reg = _regime_dias(m1, T)
    pe, p930 = _primeiro(mins, dia, ent_min), _primeiro(mins, dia, 570)
    ds = sorted(p930); prox = {ds[k]: ds[k + 1] for k in range(len(ds) - 1)}
    out = []
    for d, i in pe.items():
        if dow[i] not in dias_sem or d not in prox or d not in reg or not np.isfinite(a[i]):
            continue
        j = p930.get(prox[d])
        if j is None or j <= i or (j - i) > max_h * 60:
            continue
        out.append((i, 1, o[i], o[i] - stop_atr * a[i], NAN, j))
    return out


def noite_sexta_reg(m1):
    return noite_x(m1, dias_sem=(4,), max_h=72)


def noite_18h_reg(m1):
    return noite_x(m1, ent_min=1080)


def dia_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T); up = (c16 > c16.rolling(200).mean()).shift(1)
    reg = set(up.index[up.fillna(False).astype(bool).to_numpy()])
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    return [(i, 1, o[i], o[i] - 0.5 * a[i], NAN, p16[d]) for d, i in p930.items() if d in reg and d in p16 and np.isfinite(a[i])]


def tom_curto(m1):
    T = tempo(m1)
    a = _atr_d(m1, T)
    return [(i, 1, e, e - 0.5 * a[i], al, j) for (i, _, e, _, al, j) in tom(m1)]


def gap_baixo_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T); up = (c16 > c16.rolling(200).mean()).shift(1)
    reg = set(up.index[up.fillna(False).astype(bool).to_numpy()])
    ant = c16.shift(1).to_dict()
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    out = []
    for d, i in p930.items():
        if d not in reg or d not in p16 or not np.isfinite(a[i]) or not np.isfinite(ant.get(d, np.nan)):
            continue
        if o[i] <= ant[d] - 0.25 * a[i]:
            out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, p16[d]))
    return out


def _bear_ontem(m1, T):
    c16 = _c16(m1, T)
    dn = (c16 < c16.rolling(200).mean()).shift(1)
    return set(dn.index[dn.fillna(False).astype(bool).to_numpy()]), c16


def dia_bear_short(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    bear, _ = _bear_ontem(m1, T)
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    return [(i, -1, o[i], o[i] + 0.5 * a[i], NAN, p16[d]) for d, i in p930.items() if d in bear and d in p16 and np.isfinite(a[i])]


def noite_bear_short(m1):
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    bear = set(c16.index[(c16 < c16.rolling(200).mean()).to_numpy()])   # regime no fecho das 16:00 de hoje (ja conhecido)
    subiu = set(c16.index[(c16 > c16.shift(1)).to_numpy()])
    p16, p930 = _primeiro(mins, dia, 960), _primeiro(mins, dia, 570)
    ds = sorted(p930); prox = {ds[k]: ds[k + 1] for k in range(len(ds) - 1)}
    out = []
    for d, i in p16.items():
        if dow[i] == 4 or d not in bear or d not in subiu or d not in prox or not np.isfinite(a[i]):
            continue
        j = p930.get(prox[d])
        if j is None or j <= i or (j - i) > 24 * 60:
            continue
        out.append((i, -1, o[i], o[i] + 0.5 * a[i], NAN, j))
    return out


# ---------------------------------------------------------------- #500-#502 (agente extra 2026-12-05): pernas na sessao cash
def _reg_ontem(m1, T):
    """dict dia -> True (alta) / False (baixa) com o fecho das 16:00 de ONTEM vs a media dos ultimos 200 fechos das 16:00."""
    c16 = _c16(m1, T)
    ma = c16.rolling(200).mean()
    up = (c16 > ma).astype(float).where(ma.notna()).shift(1)
    return {d: bool(v) for d, v in zip(c16.index, up.to_numpy()) if v == v}


def manha_queda_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    reg = _reg_ontem(m1, T)
    p930, p10, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 600), _primeiro(mins, dia, 960)
    out = []
    for d, i0 in p930.items():
        i1 = p10.get(d)
        if i1 is None or i1 - i0 != 30 or d not in p16 or not reg.get(d, False) or not np.isfinite(a[i1]):
            continue
        if c[i1 - 1] <= o[i0] - 0.25 * a[i1]:
            out.append((i1, 1, o[i1], l[i0:i1].min() - 0.05 * a[i1], NAN, p16[d]))
    return out


def dia_baixa_short(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    reg = _reg_ontem(m1, T)
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    return [(i, -1, o[i], o[i] + 0.5 * a[i], NAN, p16[d]) for d, i in p930.items()
            if reg.get(d) is False and d in p16 and np.isfinite(a[i])]


def gap_cima_short(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    ant = c16.shift(1).to_dict()
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    out = []
    for d, i in p930.items():
        x = ant.get(d, np.nan)
        if d not in p16 or not np.isfinite(a[i]) or not np.isfinite(x):
            continue
        if o[i] >= x + 0.25 * a[i]:
            out.append((i, -1, o[i], o[i] + 0.5 * a[i], NAN, p16[d]))
    return out


def noite_bear_dip(m1):
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    bear = set(c16.index[(c16 < c16.rolling(200).mean()).to_numpy()])
    desceu = set(c16.index[(c16 < c16.shift(1)).to_numpy()])
    p16, p930 = _primeiro(mins, dia, 960), _primeiro(mins, dia, 570)
    ds = sorted(p930); prox = {ds[k]: ds[k + 1] for k in range(len(ds) - 1)}
    out = []
    for d, i in p16.items():
        if dow[i] == 4 or d not in bear or d not in desceu or d not in prox or not np.isfinite(a[i]):
            continue
        j = p930.get(prox[d])
        if j is None or j <= i or (j - i) > 24 * 60:
            continue
        out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, j))
    return out


def orb5_long_reg(m1):
    return [s for s in orb5_tend(m1) if s[1] == 1]


def _noite_reg_n(m1, n):
    T = tempo(m1)
    c16 = _c16(m1, T)
    ok = set(c16.index[(c16 > c16.rolling(n).mean()).to_numpy()])
    return [s for s in noite(m1) if T["dia"][s[0]] in ok]


def noite_reg100(m1):
    return _noite_reg_n(m1, 100)


def noite_reg50(m1):
    return _noite_reg_n(m1, 50)


# ---------------------------------------------------------------- #334 manha do dia do FOMC (Lucca e Moench 2015)
def fomc_manha(m1):
    from .swing_ideas import FOMC_DATES
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    datas = set(pd.DatetimeIndex(pd.to_datetime(FOMC_DATES)).as_unit(m1.index.unit).asi8)
    p930, p1359 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 839)
    return [(i, 1, o[i], o[i] - 0.5 * a[i], NAN, p1359[d]) for d, i in p930.items()
            if d in datas and d in p1359 and np.isfinite(a[i])]


def _por_dia(m1):
    return int(pd.Timedelta(days=1) / pd.Timedelta(1, unit=m1.index.unit))


# ---------------------------------------------------------------- #335 segunda short depois de sexta negativa (Abraham e Ikenberry 1994)
def segunda_short(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    dias = list(c16.index)
    dow = pd.to_datetime(np.array(dias), unit=m1.index.unit).dayofweek
    sexta_neg = set()
    for k in range(1, len(dias)):
        if dow[k] == 4 and c16.iloc[k] < c16.iloc[k - 1]:
            sexta_neg.add(dias[k])
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    out = []
    for d, i in p930.items():
        if T["dow"][i] != 0 or d not in p16 or not np.isfinite(a[i]):
            continue
        sx = d - 3 * _por_dia(m1)   # sexta anterior (ja fechada)
        if sx in sexta_neg:
            out.append((i, -1, o[i], o[i] + 0.5 * a[i], NAN, p16[d]))
    return out


# ---------------------------------------------------------------- #602 (agente extra 2026-12-05): noite no regime de baixa com tendencia curta
def noite_bear_tend20(m1):
    """Regime de baixa (fecho das 16:00 abaixo da media dos 200 fechos das 16:00) mas fecho das 16:00 acima da media dos ultimos 20
    fechos das 16:00 -> long na abertura das 16:00 (seg-qui), sai na abertura das 9:30; stop 0.5 ATR (teto no mix_lab ^teto)."""
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    m200, m20 = c16.rolling(200).mean(), c16.rolling(20).mean()
    ok = set(c16.index[((c16 < m200) & (c16 > m20) & m200.notna()).to_numpy()])
    pe, p930 = _primeiro(mins, dia, 960), _primeiro(mins, dia, 570)
    ds = sorted(p930); prox = {ds[k]: ds[k + 1] for k in range(len(ds) - 1)}
    out = []
    for d, i in pe.items():
        if dow[i] not in (0, 1, 2, 3) or d not in prox or d not in ok or not np.isfinite(a[i]):
            continue
        j = p930.get(prox[d])
        if j is None or j <= i or (j - i) > 24 * 60:
            continue
        out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, j))
    return out



# ---------------------------------------------------------------- #504-#506 (2026-12-05 01:45, agente extra): pernas na sessao cash
def _datas(chaves):
    x = chaves[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    return pd.to_datetime(chaves, unit=unid)


def _cash_long(m1, quais):
    """Long na abertura das 9:30 dos dias NY em `quais` (funcao data -> bool), sai na abertura das 16:00; stop 0.5 ATR."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    ch = sorted(p930)
    if not ch:
        return []
    ds = _datas(ch)
    return [(p930[d], 1, o[p930[d]], o[p930[d]] - 0.5 * a[p930[d]], NAN, p16[d])
            for d, dt in zip(ch, ds) if d in p16 and np.isfinite(a[p930[d]]) and quais(dt)]


def _terceira_sexta(y, m):
    d = pd.Timestamp(year=y, month=m, day=1)
    return d + pd.Timedelta(days=(4 - d.dayofweek) % 7 + 14)


def opex_dia(m1):
    def ok(dt):
        f = _terceira_sexta(dt.year, dt.month)
        return dt.dayofweek < 5 and f - pd.Timedelta(days=4) <= dt <= f
    return _cash_long(m1, ok)


def _nfp(y, m):
    """Sexta do relatorio de emprego do mes de referencia (y, m): 3.a sexta depois do sabado da semana (dom-sab) com o dia 12."""
    d12 = pd.Timestamp(year=y, month=m, day=12)
    sab = d12 + pd.Timedelta(days=(5 - d12.dayofweek) % 7)
    return sab + pd.Timedelta(days=20)


def nfp_dia(m1):
    datas = set()
    for y in range(2018, 2028):
        for m in range(1, 13):
            datas.add(_nfp(y, m))
    return _cash_long(m1, lambda dt: dt in datas)


def dia_dip_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    up = (c16 > c16.rolling(200).mean()).shift(1)            # regime com o fecho das 16:00 de ontem
    queda = (c16 - c16.shift(1)).shift(1)                    # variacao 16:00 de anteontem -> 16:00 de ontem
    reg = up.fillna(False).astype(bool).to_dict(); qd = queda.to_dict()
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    out = []
    for d, i in p930.items():
        if d not in p16 or not reg.get(d, False) or not np.isfinite(a[i]) or not np.isfinite(qd.get(d, np.nan)):
            continue
        if qd[d] <= -1.0 * a[i]:
            out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, p16[d]))
    return out

def _reg_ontem_set(m1, T):
    c16 = _c16(m1, T)
    up = (c16 > c16.rolling(200).mean()).shift(1)
    return set(up.index[up.fillna(False).astype(bool).to_numpy()])


def abertura_queda_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T); reg = _reg_ontem_set(m1, T)
    p930, p1000, f = _primeiro(mins, dia, 570), _primeiro(mins, dia, 600), mapa_fim(T, 955)
    out = []
    for d, i in p1000.items():
        j = p930.get(d)
        if d not in reg or j is None or not np.isfinite(a[i]) or i - j != 30:
            continue
        if c[i - 1] <= o[j] - 0.25 * a[i]:
            out.append((i, 1, o[i], o[i] - 0.25 * a[i], NAN, f[i]))
    return out


def rompe_globex_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia, tday = T["mins"], T["dia"], T["tday"]
    a = _atr_d(m1, T); reg = _reg_ontem_set(m1, T)
    glob = (mins >= 1080) | (mins < 570)
    G = pd.DataFrame({"h": h[glob], "k": tday[glob]}).groupby("k")["h"].max()
    gh = pd.Series(tday).map(G).to_numpy()
    f = mapa_fim(T, 955)
    out, feito, lo = [], set(), {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k])
        if d in feito or d not in reg or (mins[k] + 1) % 5 or k + 1 >= n or not np.isfinite(gh[k]) or not np.isfinite(a[k]):
            continue
        if c[k] > gh[k]:
            feito.add(d)
            stop = lo[d] - 0.25
            if o[k + 1] - stop <= 0.4 * a[k]:
                out.append((k + 1, 1, o[k + 1], stop, NAN, f[k + 1]))
    return out


def ultima_hora_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T); reg = _reg_ontem_set(m1, T)
    p15, f = _primeiro(mins, dia, 900), mapa_fim(T, 955)
    return [(i, 1, o[i], o[i] - 0.15 * a[i], NAN, f[i]) for d, i in p15.items() if d in reg and np.isfinite(a[i])]


def _rompe(m1, nivel_hi, nivel_lo, lados_reg, fim_janela=660, sair=955, teto=0.4, ini_janela=570, alvo_r=None, bar=5):
    """1.o fecho de 5m (9:30-11:00) acima de nivel_hi (long) ou abaixo de nivel_lo (short); stop no extremo desde as 9:30 +-1 tick;
    salta se o risco > 0.4 ATR; sai as 15:55. lados_reg(d) -> conjunto de lados permitidos nesse dia."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, sair)
    out, feito, lo, hi = [], set(), {}, {}
    n = len(c)
    for k in np.nonzero((mins >= ini_janela) & (mins < fim_janela))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if d in feito or (mins[k] + 1) % bar or k + 1 >= n or not np.isfinite(a[k]):
            continue
        ok = lados_reg(d)
        if 1 in ok and np.isfinite(nivel_hi[k]) and c[k] > nivel_hi[k]:
            feito.add(d); stop = lo[d] - 0.25
            if o[k + 1] - stop <= teto * a[k]:
                al = o[k + 1] + alvo_r * (o[k + 1] - stop) if alvo_r else NAN
                out.append((k + 1, 1, o[k + 1], stop, al, f[k + 1]))
        elif -1 in ok and np.isfinite(nivel_lo[k]) and c[k] < nivel_lo[k]:
            feito.add(d); stop = hi[d] + 0.25
            if stop - o[k + 1] <= teto * a[k]:
                al = o[k + 1] - alvo_r * (stop - o[k + 1]) if alvo_r else NAN
                out.append((k + 1, -1, o[k + 1], stop, al, f[k + 1]))
    return out


def _globex(m1, T):
    mins, tday = T["mins"], T["tday"]
    g = (mins >= 1080) | (mins < 570)
    G = pd.DataFrame({"h": m1["high"].to_numpy()[g], "l": m1["low"].to_numpy()[g], "k": tday[g]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    return pd.Series(tday).map(G["h"]).to_numpy(), pd.Series(tday).map(G["l"]).to_numpy()


def rompe_globex_2lados(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    up = _reg_ontem_set(m1, T)
    c16 = _c16(m1, T); dn = (c16 < c16.rolling(200).mean()).shift(1)
    down = set(dn.index[dn.fillna(False).astype(bool).to_numpy()])
    return _rompe(m1, gh, gl, lambda d: {1} if d in up else ({-1} if d in down else set()))


def rompe_globex_sem_regime(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1})


def rompe_pdh_reg(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    P = pd.DataFrame({"h": h[cash], "d": dia[cash]}).groupby("d")["h"].max()
    pdh = pd.Series(dia).map(P.shift(1)).to_numpy()
    up = _reg_ontem_set(m1, T)
    return _rompe(m1, pdh, np.full(len(c), np.nan), lambda d: {1} if d in up else set())


def _rg(m1, **kw):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1}, **kw)


def rg_1030(m1):
    return _rg(m1, fim_janela=630)


def rg_1200(m1):
    return _rg(m1, fim_janela=720)


def rg_sai12(m1):
    return _rg(m1, sair=720)


def rg_semteto(m1):
    return _rg(m1, teto=99.0)


def rompe_asia_londres(m1):
    T = tempo(m1)
    mins, tday = T["mins"], T["tday"]
    g = (mins >= 1080) | (mins < 120)
    A = pd.DataFrame({"h": m1["high"].to_numpy()[g], "k": tday[g]}).groupby("k")["h"].max()
    ah = pd.Series(tday).map(A).to_numpy()
    return _rompe(m1, ah, np.full(len(ah), np.nan), lambda d: {1}, ini_janela=120, fim_janela=240, sair=565)


def rompe_globex_baixo(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {-1})


def rompe_globex_2l(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1})


def _max_janela(m1, T, ini, fim, desde):
    """Por vela: maximo do dia entre os minutos [ini, fim) se a vela ja esta em >= desde (senao NaN). So velas ja fechadas."""
    mins, dia = T["mins"], T["dia"]
    h = m1["high"].to_numpy()
    j = (mins >= ini) & (mins < fim)
    M = pd.DataFrame({"h": h[j], "d": dia[j]}).groupby("d")["h"].max()
    v = pd.Series(dia).map(M).to_numpy()
    return np.where(mins >= desde, v, np.nan)


def ib_rompe_long(m1):
    """#338: 1.o fecho de 5m entre 10:30 e 13:00 acima do maximo do IB (9:30-10:30) -> long; stop no minimo desde as 9:30."""
    T = tempo(m1)
    ib = _max_janela(m1, T, 570, 630, 630)
    return _rompe(m1, ib, np.full(len(ib), np.nan), lambda d: {1}, ini_janela=570, fim_janela=780)


def rompe_tarde(m1):
    """#339: 1.o fecho de 5m entre 12:00 e 14:30 acima do maximo 9:30-12:00 -> long; stop no minimo desde as 12:00."""
    T = tempo(m1)
    mh = _max_janela(m1, T, 570, 720, 720)
    return _rompe(m1, mh, np.full(len(mh), np.nan), lambda d: {1}, ini_janela=720, fim_janela=870)


def rg2l_alvo2(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=2.0)


def _rg2l_range(m1, estreito):
    T = tempo(m1)
    mins, tday = T["mins"], T["tday"]
    g = (mins >= 1080) | (mins < 570)
    G = pd.DataFrame({"h": m1["high"].to_numpy()[g], "l": m1["low"].to_numpy()[g], "k": tday[g]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    rg = G["h"] - G["l"]
    med = rg.rolling(20).median().shift(1)
    sel_t = set(rg.index[((rg < med) if estreito else (rg > med)).to_numpy()])
    cash = (mins >= 570) & (mins < 960)   # so velas da sessao cash: ai o dia de negociacao e o dia de calendario coincidem
    sel = set(T["dia"][cash & np.isin(tday, list(sel_t))])   # tday e dia podem vir em unidades diferentes (ms/us)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1} if d in sel else set())


def rg2l_estreito(m1):
    return _rg2l_range(m1, True)


def rg2l_largo(m1):
    return _rg2l_range(m1, False)


def rompe_pdhl_2l(m1):
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    P = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    pdh = pd.Series(dia).map(P["h"].shift(1)).to_numpy(); pdl = pd.Series(dia).map(P["l"].shift(1)).to_numpy()
    return _rompe(m1, pdh, pdl, lambda d: {1, -1})



# ---------------------------------------------------------------- #508-#510 (agente extra 2026-12-05 02:40)
def _dentro_globex_ate11(m1, T, gh, gl):
    """Dias (dia NY) em que nenhum fecho de 5m entre 9:30 e 11:00 saiu do range Globex (sabe-se as 11:00)."""
    mins, dia = T["mins"], T["dia"]
    c = m1["close"].to_numpy()
    j = (mins >= 570) & (mins < 660) & ((mins + 1) % 5 == 0)
    fora = set(dia[j & ((c > gh) | (c < gl))])
    return set(dia[j]) - fora


def rompe_manha_2l(m1):
    """#508: dias sem rutura Globex ate as 11:00; 1.o fecho de 5m 11:00-14:00 fora do range 9:30-11:00 -> segue; sai 15:55."""
    T = tempo(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    ok = _dentro_globex_ate11(m1, T, gh, gl)
    l = m1["low"].to_numpy()
    j = (mins >= 570) & (mins < 660)
    M = pd.DataFrame({"l": l[j], "d": dia[j]}).groupby("d")["l"].min()
    mh = _max_janela(m1, T, 570, 660, 660)
    ml = np.where(mins >= 660, pd.Series(dia).map(M).to_numpy(), np.nan)
    return _rompe(m1, mh, ml, lambda d: {1, -1} if d in ok else set(), ini_janela=570, fim_janela=840)


def eventos_reacao(m1):
    """#509: dia do emprego -> 9:30 no sentido 8:30->9:29; dia FOMC -> 14:30 no sentido 14:00->14:29. Stop 0.5 ATR, sai 15:55."""
    from .swing_ideas import FOMC_DATES
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    u = m1.index.unit
    nfp = set(pd.DatetimeIndex([_nfp(y, m) for y in range(2018, 2028) for m in range(1, 13)]).as_unit(u).asi8)
    fomc = set(pd.DatetimeIndex(pd.to_datetime(FOMC_DATES)).as_unit(u).asi8)
    out = []
    for datas, ini, fim in ((nfp, 510, 569), (fomc, 840, 869)):
        p0, p1, pe = _primeiro(mins, dia, ini), _primeiro(mins, dia, fim), _primeiro(mins, dia, fim + 1)
        for d in datas:
            if d not in p0 or d not in p1 or d not in pe:
                continue
            i0, i1, i = p0[d], p1[d], pe[d]
            mv = c[i1] - o[i0]
            if mv == 0 or not np.isfinite(a[i]) or i <= i1:
                continue
            lado = 1 if mv > 0 else -1
            out.append((i, lado, o[i], o[i] - lado * 0.5 * a[i], NAN, f[i]))
    return out


def rg2l_retoma(m1):
    """#510: depois de a trade do #473 sair no stop, 1.o fecho de 5m (ate 12:00) de novo fora do range Globex do MESMO lado -> reentra."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    prim = {}
    for (i, lado, e, st, al, j) in rompe_globex_2l(m1):
        prim[dia[i]] = (i, lado, st)
    out, feito, lo, hi, parado = [], set(), {}, {}, set()
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 720))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if d not in prim or d in feito:
            continue
        i0, lado, st = prim[d]
        if k < i0:
            continue
        if d not in parado:
            if (lado == 1 and l[k] <= st) or (lado == -1 and h[k] >= st):
                parado.add(d)
            continue   # a vela do stop nao serve de sinal
        if (mins[k] + 1) % 5 or k + 1 >= n or not np.isfinite(a[k]):
            continue
        if lado == 1 and c[k] > gh[k]:
            feito.add(d); stop = lo[d] - 0.25
            if o[k + 1] - stop <= 0.4 * a[k]:
                out.append((k + 1, 1, o[k + 1], stop, NAN, f[k + 1]))
        elif lado == -1 and c[k] < gl[k]:
            feito.add(d); stop = hi[d] + 0.25
            if stop - o[k + 1] <= 0.4 * a[k]:
                out.append((k + 1, -1, o[k + 1], stop, NAN, f[k + 1]))
    return out

# ---------------------------------------------------------------- #604-#606 (agente extra 2026-12-05 02:30): variantes do #473
def _rompe_vira(m1, nivel_hi, nivel_lo, fim_janela=660, sair=955, teto=0.4, ini_janela=570):
    """#604: como _rompe (2 lados) mas, depois da 1.a trade do dia sair no stop, a 1.a rutura do OUTRO lado (ate fim_janela) abre a
    trade contraria. Maximo 1 trade por lado por dia. So velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, sair)
    out, lo, hi = [], {}, {}
    est = {}   # dia -> [lado da 1.a, stop da 1.a, saiu_no_stop, feito_2.a, i_entrada]
    n = len(c)
    for k in np.nonzero((mins >= ini_janela) & (mins < fim_janela))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        e = est.get(d)
        if e is not None and e[2] is False and k >= e[4]:
            if (e[0] == 1 and l[k] <= e[1]) or (e[0] == -1 and h[k] >= e[1]):
                e[2] = True
        if (mins[k] + 1) % 5 or k + 1 >= n or not np.isfinite(a[k]):
            continue
        if e is None:
            lados = (1, -1)
        elif e[2] is True and not e[3]:
            lados = (-e[0],)
        else:
            continue
        for lado in lados:
            if lado == 1 and np.isfinite(nivel_hi[k]) and c[k] > nivel_hi[k]:
                stop = lo[d] - 0.25
            elif lado == -1 and np.isfinite(nivel_lo[k]) and c[k] < nivel_lo[k]:
                stop = hi[d] + 0.25
            else:
                continue
            if e is None:
                est[d] = [lado, stop, False, False, k + 1]
            else:
                e[3] = True
            if lado * (o[k + 1] - stop) <= teto * a[k]:
                out.append((k + 1, lado, o[k + 1], stop, NAN, f[k + 1]))
            elif e is None:
                est[d][2] = "salta"   # 1.a saltada (risco grande): nao ha trade, nao ha viragem
                est[d][3] = True
            break
    return out


def rg2l_vira(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe_vira(m1, gh, gl)


def rg2l_sem_fomc(m1):
    from .swing_ideas import FOMC_DATES
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    datas = set(pd.DatetimeIndex(pd.to_datetime(FOMC_DATES)).as_unit(m1.index.unit).asi8)
    return _rompe(m1, gh, gl, lambda d: set() if d in datas else {1, -1})


def _fora_globex_5m(m1):
    """Por vela de m1: +1 se ja houve hoje (9:30-11:00) um fecho de 5m acima do maximo Globex, -1 abaixo do minimo (o 1.o), 0 nada.
    Devolve dois arrays booleanos (ja_cima, ja_baixo) cumulativos no dia, ate a vela inclusive."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    mins, dia = T["mins"], T["dia"]
    c = m1["close"].to_numpy()
    fecho5 = ((mins + 1) % 5 == 0) & (mins >= 570) & (mins < 660)
    up = fecho5 & (c > gh); dn = fecho5 & (c < gl)
    df = pd.DataFrame({"u": up, "d": dn, "k": dia})
    cu = df.groupby("k")["u"].cummax().to_numpy(); cd = df.groupby("k")["d"].cummax().to_numpy()
    return pd.Series(cu, index=m1.index), pd.Series(cd, index=m1.index)


def rg2l_par(m1):
    from .data import load_fut1m
    outro = "es" if float(np.nanmedian(m1["close"].to_numpy())) > 9000 else "nq"
    m2 = load_fut1m(outro, "dev", adjusted=True)
    m2 = m2[(m2.index >= m1.index[0]) & (m2.index <= m1.index[-1])]
    cu, cd = _fora_globex_5m(m2)
    cu = cu.reindex(m1.index).fillna(False).astype(bool).to_numpy()
    cd = cd.reindex(m1.index).fillna(False).astype(bool).to_numpy()
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    gh = np.where(cu, gh, np.inf); gl = np.where(cd, gl, -np.inf)   # sem confirmacao o nivel nao pode ser rompido
    return _rompe(m1, gh, gl, lambda d: {1, -1})


IDEIAS = {
    "rompe-manha-2l": rompe_manha_2l, "eventos-reacao": eventos_reacao, "rg2l-retoma": rg2l_retoma,
    "rg2l-vira": rg2l_vira, "rg2l-sem-fomc": rg2l_sem_fomc, "rg2l-par": rg2l_par,
    "rg2l-alvo2": rg2l_alvo2, "rg2l-estreito": rg2l_estreito, "rg2l-largo": rg2l_largo, "rompe-pdhl-2l": rompe_pdhl_2l,
    "ib-rompe-long": ib_rompe_long, "rompe-tarde": rompe_tarde,
    "rompe-globex-2l": rompe_globex_2l,
    "rompe-asia-londres": rompe_asia_londres, "rompe-globex-baixo": rompe_globex_baixo,
    "rg-1030": rg_1030, "rg-1200": rg_1200, "rg-sai12": rg_sai12, "rg-semteto": rg_semteto,
    "rompe-globex-2lados": rompe_globex_2lados, "rompe-globex-sem-regime": rompe_globex_sem_regime, "rompe-pdh-reg": rompe_pdh_reg,
    "abertura-queda-reg": abertura_queda_reg, "rompe-globex-reg": rompe_globex_reg, "ultima-hora-reg": ultima_hora_reg,
    "opex-dia": opex_dia, "dia-dip-reg": dia_dip_reg, "nfp-dia": nfp_dia,
    "noite-bear-tend20": noite_bear_tend20,
    "fomc-manha": fomc_manha, "segunda-short": segunda_short,
    "manha-queda-reg": manha_queda_reg, "dia-baixa-short": dia_baixa_short, "gap-cima-short": gap_cima_short,
    "noite-reg100": noite_reg100, "noite-reg50": noite_reg50,
    "noite-bear-dip": noite_bear_dip, "orb5-long-reg": orb5_long_reg,
    "dia-bear-short": dia_bear_short, "noite-bear-short": noite_bear_short,
    "noite-sexta-reg": noite_sexta_reg, "noite-18h-reg": noite_18h_reg, "dia-reg": dia_reg, "tom-curto": tom_curto,
    "gap-baixo-reg": gap_baixo_reg,
    "terca": terca,
    "pre-feriado": pre_feriado,
    "noite-reg-1.5atr": noite_reg15, "orb5-tend": orb5_tend, "ultima-meia-hora": ultima_meia_hora,
    "ny-rompe-londres": ny_rompe_londres, "orb5-rvol": orb5_rvol, "noite-reg": noite_reg, "tom": tom,
    "orb5": orb5, "orb30": orb30, "vwap2": vwap2, "noite": noite,
    "silver-am": silver_am, "silver-3": silver_3, "judas-londres": judas_londres, "ny-varre-londres": ny_varre_londres,
}


# ---------------------------------------------------------------- #342-#344 (agente 03h 2026-12-05): falha / reteste / saida do #473
def _sinais_473(m1):
    """Por dia: (k do fecho de 5m do sinal, lado, stop) do #473, mesmo quando o #473 salta pelo teto (so velas ja fechadas)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    sig, lo, hi = {}, {}, {}
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if d in sig or (mins[k] + 1) % 5 or k + 1 >= len(c):
            continue
        if np.isfinite(gh[k]) and c[k] > gh[k]:
            sig[d] = (k, 1, lo[d] - 0.25)
        elif np.isfinite(gl[k]) and c[k] < gl[k]:
            sig[d] = (k, -1, hi[d] + 0.25)
    return T, o, h, l, c, gh, gl, sig


def globex_falha(m1):
    """#342: depois do sinal do #473, 1.o fecho de 5m (ate 12:00) de volta dentro do range Globex -> entra contra a rutura;
    stop no extremo do dia desde as 9:30 +-1 tick (salta se > 0.4 ATR); sai 15:55."""
    T, o, h, l, c, gh, gl, sig = _sinais_473(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T); f = mapa_fim(T, 955)
    out, n = [], len(c)
    for d, (k0, lado, _) in sig.items():
        lo, hi = l[k0], h[k0]
        k = k0 + 1
        # extremos do dia desde as 9:30 ate k0
        j0 = k0
        while j0 > 0 and dia[j0 - 1] == d and mins[j0 - 1] >= 570:
            j0 -= 1
        lo, hi = l[j0:k0 + 1].min(), h[j0:k0 + 1].max()
        while k < n - 1 and dia[k] == d and mins[k] < 720:
            lo = min(lo, l[k]); hi = max(hi, h[k])
            if (mins[k] + 1) % 5 == 0 and np.isfinite(a[k]):
                if lado == 1 and c[k] < gh[k]:
                    stop = hi + 0.25
                    if stop - o[k + 1] <= 0.4 * a[k]:
                        out.append((k + 1, -1, o[k + 1], stop, NAN, f[k + 1]))
                    break
                if lado == -1 and c[k] > gl[k]:
                    stop = lo - 0.25
                    if o[k + 1] - stop <= 0.4 * a[k]:
                        out.append((k + 1, 1, o[k + 1], stop, NAN, f[k + 1]))
                    break
            k += 1
    return out


def rg2l_reteste(m1):
    """#343: depois do sinal do #473, limite no nivel Globex rompido ate as 12:00; stop do #473; salta se risco > 0.4 ATR."""
    T, o, h, l, c, gh, gl, sig = _sinais_473(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T); f = mapa_fim(T, 955)
    out, n = [], len(c)
    for d, (k0, lado, stop) in sig.items():
        nivel = gh[k0] if lado == 1 else gl[k0]
        k = k0 + 1
        while k < n and dia[k] == d and mins[k] < 720:
            if lado == 1 and l[k] <= nivel:
                ent = min(o[k], nivel)
                if ent > stop and ent - stop <= 0.4 * a[k0]:
                    out.append((k, 1, ent, stop, NAN, f[k]))
                break
            if lado == -1 and h[k] >= nivel:
                ent = max(o[k], nivel)
                if ent < stop and stop - ent <= 0.4 * a[k0]:
                    out.append((k, -1, ent, stop, NAN, f[k]))
                break
            k += 1
    return out


def rg2l_sai_dentro(m1):
    """#344: #473 mas sai na abertura seguinte ao 1.o fecho de 5m de volta dentro do range Globex (ou 15:55)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    out, n = [], len(c)
    for (i, lado, ent, stop, al, i_fim) in rompe_globex_2l(m1):
        fim = i_fim
        for k in range(i, i_fim):
            if (mins[k] + 1) % 5 == 0 and k + 1 < n and ((lado == 1 and c[k] < gh[k]) or (lado == -1 and c[k] > gl[k])):
                fim = k + 1
                break
        out.append((i, lado, ent, stop, al, fim))
    return out


def rg2l_trava(m1):
    """#807 (2026-12-25): = #473 rompe-globex-2l; a +1R o stop passa para entrada + 0.5R (trava de lucro na posicao inteira)."""
    return rompe_globex_2l(m1)


rg2l_trava.be = 1.0
rg2l_trava.trava = 0.5


def rompe_manha_2l_trava(m1):
    """#808 (2026-12-25): = #508 rompe-manha-2l; a +1R o stop passa para entrada + 0.5R."""
    return rompe_manha_2l(m1)


rompe_manha_2l_trava.be = 1.0
rompe_manha_2l_trava.trava = 0.5
IDEIAS.update({"rg2l-trava": rg2l_trava, "rompe-manha-2l-trava": rompe_manha_2l_trava})


IDEIAS.update({"globex-falha": globex_falha, "rg2l-reteste": rg2l_reteste, "rg2l-sai-dentro": rg2l_sai_dentro})


# ---------------------------------------------------------------- #608-#609 (agente EXTRA 03:30 2026-12-05)
def _atr_acima_mediana100(m1, T):
    """Por vela: True se o ATR diario de 14 dias (so dias fechados) esta acima da mediana dos 100 dias anteriores."""
    a = pd.Series(_atr_d(m1, T), index=T["tday"])
    a = a.groupby(level=0).first()
    med = a.shift(1).rolling(100, min_periods=100).median()
    ok = (a > med).fillna(False)
    return pd.Series(T["tday"]).map(ok).fillna(False).astype(bool).to_numpy()


def rg2l_vol_alto(m1):
    """#608: #473 so quando o ATR diario de 14 dias esta acima da mediana dos 100 dias anteriores."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    ok = _atr_acima_mediana100(m1, T)
    gh = np.where(ok, gh, np.inf); gl = np.where(ok, gl, -np.inf)
    return _rompe(m1, gh, gl, lambda d: {1, -1})


def rg2l_limpo(m1):
    """#609: #605 + #606 (sem dias de FOMC e rutura confirmada pelo outro indice)."""
    from .swing_ideas import FOMC_DATES
    from .data import load_fut1m
    outro = "es" if float(np.nanmedian(m1["close"].to_numpy())) > 9000 else "nq"
    m2 = load_fut1m(outro, "dev", adjusted=True)
    m2 = m2[(m2.index >= m1.index[0]) & (m2.index <= m1.index[-1])]
    cu, cd = _fora_globex_5m(m2)
    cu = cu.reindex(m1.index).fillna(False).astype(bool).to_numpy()
    cd = cd.reindex(m1.index).fillna(False).astype(bool).to_numpy()
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    gh = np.where(cu, gh, np.inf); gl = np.where(cd, gl, -np.inf)
    datas = set(pd.DatetimeIndex(pd.to_datetime(FOMC_DATES)).as_unit(m1.index.unit).asi8)
    return _rompe(m1, gh, gl, lambda d: set() if d in datas else {1, -1})


IDEIAS.update({"rg2l-vol-alto": rg2l_vol_alto, "rg2l-limpo": rg2l_limpo})


def rg2l_rvol(m1):
    """#512: #473 so se o volume da vela de 5m do sinal >= 1.5x a media da mesma vela de 5m nos 20 dias anteriores."""
    T = tempo(m1)
    mins, dia = T["mins"], T["dia"]
    v = m1["volume"].to_numpy().astype(float)
    v5 = pd.Series(v).rolling(5).sum().to_numpy()
    sel = np.nonzero((mins >= 570) & (mins < 660) & ((mins + 1) % 5 == 0))[0]
    P = pd.DataFrame({"d": dia[sel], "m": mins[sel], "v": v5[sel]}).pivot_table(index="d", columns="m", values="v", aggfunc="last")
    med = P.rolling(20, min_periods=20).mean().shift(1)
    out = []
    for s in rompe_globex_2l(m1):
        k = s[0] - 1
        d, m = dia[k], mins[k]
        if d not in med.index or m not in med.columns:
            continue
        ref = med.at[d, m]
        if np.isfinite(ref) and ref > 0 and v5[k] >= 1.5 * ref:
            out.append(s)
    return out


def _min_janela(m1, T, ini, fim, desde):
    """Por vela: minimo do dia entre os minutos [ini, fim) se a vela ja esta em >= desde (senao NaN). So velas ja fechadas."""
    mins, dia = T["mins"], T["dia"]
    lw = m1["low"].to_numpy()
    j = (mins >= ini) & (mins < fim)
    M = pd.DataFrame({"l": lw[j], "d": dia[j]}).groupby("d")["l"].min()
    v = pd.Series(dia).map(M).to_numpy()
    return np.where(mins >= desde, v, np.nan)


def rompe_tarde_2l(m1):
    """#513: 1.o fecho de 5m 14:30-15:30 fora do range do dia 9:30-14:30 -> segue; stop no extremo desde as 14:30; sai 15:55."""
    T = tempo(m1)
    mh = _max_janela(m1, T, 570, 870, 870)
    ml = _min_janela(m1, T, 570, 870, 870)
    return _rompe(m1, mh, ml, lambda d: {1, -1}, ini_janela=870, fim_janela=930)


def rompe_semana_2l(m1):
    """#514: mecanica do #473 com o maximo/minimo da sessao cash da semana anterior (seg-sex)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    un = m1.index.unit
    dall = pd.Series(pd.to_datetime(dia, unit=un))
    wall = (dall - pd.to_timedelta(dall.dt.weekday, unit="D")).to_numpy()
    cash = (mins >= 570) & (mins < 960)
    W = pd.DataFrame({"h": h[cash], "l": l[cash], "w": wall[cash]}).groupby("w").agg(h=("h", "max"), l=("l", "min")).shift(1)
    ws = pd.Series(wall)
    wh = ws.map(W["h"]).to_numpy(dtype=float)
    wl = ws.map(W["l"]).to_numpy(dtype=float)
    return _rompe(m1, wh, wl, lambda d: {1, -1})


IDEIAS.update({"rg2l-rvol": rg2l_rvol, "rompe-tarde-2l": rompe_tarde_2l, "rompe-semana-2l": rompe_semana_2l})


# ---------------------------------------------------------------- #346-#348 (agente 04h 2026-12-05)
def rg2l_15m(m1):
    """#346: #473 com confirmacao por fecho de 15m (9:44, 9:59, ...) em vez de 5m."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, bar=15)


def nr4_pdhl_2l(m1):
    """#347: so dias em que a sessao cash de ontem foi NR4 (range mais pequeno de 4); rutura do PDH/PDL com a mecanica do #473."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    P = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    rg = P["h"] - P["l"]
    nr4 = (rg <= rg.rolling(4).min()).shift(1).fillna(False).astype(bool)
    ok = set(nr4.index[nr4.to_numpy()])
    pdh = pd.Series(dia).map(P["h"].shift(1)).to_numpy(); pdl = pd.Series(dia).map(P["l"].shift(1)).to_numpy()
    return _rompe(m1, pdh, pdl, lambda d: {1, -1} if d in ok else set())


def dia_tendencia_13h(m1):
    """#348: as 13:00, range 9:30-12:59 >= 0.6 ATR e fecho das 12:59 no quinto de cima (long) / de baixo (short); stop 0.25 ATR; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    j = (mins >= 570) & (mins < 780)
    M = pd.DataFrame({"h": h[j], "l": l[j], "d": dia[j]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    p13, f = _primeiro(mins, dia, 780), mapa_fim(T, 955)
    out = []
    for d, i in p13.items():
        if d not in M.index or i < 1 or mins[i - 1] != 779 or not np.isfinite(a[i]):
            continue
        hi, lo = M.at[d, "h"], M.at[d, "l"]
        r = hi - lo
        if r < 0.6 * a[i] or r <= 0:
            continue
        pos = (c[i - 1] - lo) / r
        if pos >= 0.8:
            out.append((i, 1, o[i], o[i] - 0.25 * a[i], NAN, f[i]))
        elif pos <= 0.2:
            out.append((i, -1, o[i], o[i] + 0.25 * a[i], NAN, f[i]))
    return out


IDEIAS.update({"rg2l-15m": rg2l_15m, "nr4-pdhl-2l": nr4_pdhl_2l, "dia-tendencia-13h": dia_tendencia_13h})


# ---------------------------------------------------------------- #612-#614 (agente EXTRA 04:22 2026-12-05)
def rg2l_sai12(m1):
    """#612: #473 (dois sentidos) mas sai as 12:00 em vez das 15:55."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, sair=720)


def rg2l_abre_dentro(m1):
    """#613: #473 so nos dias em que a abertura das 9:30 esta dentro do range Globex (18:00-9:30)."""
    T, o, h, l, c = _base(m1)
    gh, gl = _globex(m1, T)
    mins, dia = T["mins"], T["dia"]
    ok = set()
    for k in np.nonzero(mins == 570)[0]:
        if np.isfinite(gh[k]) and gl[k] <= o[k] <= gh[k]:
            ok.add(dia[k])
    return _rompe(m1, gh, gl, lambda d: {1, -1} if d in ok else set())


def rg2l_a_favor_noite(m1):
    """#614: #473 so no lado do movimento da noite (fecho das 9:29 contra a abertura das 18:00 da sessao Globex)."""
    T, o, h, l, c = _base(m1)
    gh, gl = _globex(m1, T)
    mins, dia, tday = T["mins"], T["dia"], T["tday"]
    g = (mins >= 1080) | (mins < 570)
    O = pd.DataFrame({"o": o[g], "c": c[g], "k": tday[g]}).groupby("k").agg(o=("o", "first"), c=("c", "last"))
    lado = {}
    for k in np.nonzero(mins == 570)[0]:
        t = tday[k]
        if t in O.index:
            mv = O.at[t, "c"] - O.at[t, "o"]
            lado[dia[k]] = {1} if mv > 0 else ({-1} if mv < 0 else set())
    return _rompe(m1, gh, gl, lambda d: lado.get(d, set()))


IDEIAS.update({"rg2l-sai12": rg2l_sai12, "rg2l-abre-dentro": rg2l_abre_dentro, "rg2l-a-favor-noite": rg2l_a_favor_noite})


# ---------------------------------------------------------------- #516 (agente EXTRA 04:35 2026-12-05)
def rg2l_globex_tarde(m1):
    """#516: dias sem rutura Globex ate as 11:00; 1.o fecho de 5m 11:00-13:30 fora do range Globex -> segue; sai 15:55."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    ok = _dentro_globex_ate11(m1, T, gh, gl)
    tarde = T["mins"] >= 660  # sinais so a partir das 11:00; o extremo do stop conta desde as 9:30
    return _rompe(m1, np.where(tarde, gh, np.nan), np.where(tarde, gl, np.nan), lambda d: {1, -1} if d in ok else set(),
                  ini_janela=570, fim_janela=810)


IDEIAS.update({"rg2l-globex-tarde": rg2l_globex_tarde})


# ---------------- Domingo a noite / Asia (#704-#705, pedido do Antonio 2026-12-06) ----------------
def _domingos(m1, T):
    """Indice da 1.a vela de cada reabertura de domingo (dow 6, >= 18:00 NY) e o indice da saida (1.a vela de segunda >= 01:55 NY)."""
    mins, dow, dia = T["mins"], T["dow"], T["dia"]
    n = len(mins)
    k = np.nonzero((dow == 6) & (mins >= 1080))[0]
    if not len(k):
        return []
    ini = k[np.r_[True, dia[k][1:] != dia[k][:-1]]]
    out = []
    for i0 in ini:
        j = i0
        while j < n and not (dia[j] != dia[i0] and mins[j] >= 115):
            j += 1
        out.append((int(i0), int(min(j, n))))
    return out


def domingo_gap(m1):
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    out = []
    for i0, fim in _domingos(m1, T):
        if i0 == 0 or not np.isfinite(a[i0]):
            continue
        sexta = c[i0 - 1]
        gap = o[i0] - sexta
        if abs(gap) < 0.10 * a[i0]:
            continue
        i = i0 + 5
        if i >= fim:
            continue
        lado = -1 if gap > 0 else 1
        if lado * (sexta - o[i]) <= 0:          # gap ja fechado ate as 18:05
            continue
        out.append((i, lado, o[i], o[i] - lado * 0.15 * a[i0], sexta, fim))
    return out


def domingo_asia_rompe(m1):
    T, o, h, l, c = _base(m1)
    mins = T["mins"]
    a = _atr_d(m1, T)
    out = []
    for i0, fim in _domingos(m1, T):
        if not np.isfinite(a[i0]):
            continue
        k = i0
        hi = lo = None
        while k < fim and mins[k] >= 1080 and mins[k] < 1140:
            hi = h[k] if hi is None else max(hi, h[k]); lo = l[k] if lo is None else min(lo, l[k]); k += 1
        if hi is None:
            continue
        dh, dl = hi, lo
        while k + 1 < fim and mins[k] >= 1140 and mins[k] < 1260:
            dh, dl = max(dh, h[k]), min(dl, l[k])
            if (mins[k] + 1) % 5 == 0:
                if c[k] > hi:
                    stop = dl - 0.25
                    if o[k + 1] - stop <= 0.4 * a[i0]:
                        out.append((k + 1, 1, o[k + 1], stop, NAN, fim))
                    break
                if c[k] < lo:
                    stop = dh + 0.25
                    if stop - o[k + 1] <= 0.4 * a[i0]:
                        out.append((k + 1, -1, o[k + 1], stop, NAN, fim))
                    break
            k += 1
    return out


IDEIAS["domingo-gap"] = domingo_gap
IDEIAS["domingo-asia-rompe"] = domingo_asia_rompe


# ---------------- NWOG: New Week Opening Gap (#707-#708, pedido do Antonio 2026-12-06) ----------------
def _nwog(m1, T, c, a):
    """Lista de (i0 domingo 18:00, fecho de sexta, lado para fechar o gap, indice da proxima reabertura) para gaps >= 0.10 ATR."""
    ds = _domingos(m1, T)
    out = []
    for n_, (i0, _) in enumerate(ds):
        if i0 == 0 or not np.isfinite(a[i0]):
            continue
        sexta = c[i0 - 1]
        gap = m1["open"].to_numpy()[i0] - sexta
        if abs(gap) < 0.10 * a[i0]:
            continue
        prox = ds[n_ + 1][0] if n_ + 1 < len(ds) else len(c)
        out.append((i0, sexta, -1 if gap > 0 else 1, prox))
    return out


def nwog_rompe(m1):
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    dia, dow, mins = T["dia"], T["dow"], T["mins"]
    gh, gl = _globex(m1, T)
    alvo_de, lado_de = {}, {}
    for i0, sexta, lado, prox in _nwog(m1, T, c, a):
        for k in np.nonzero((np.arange(len(c)) > i0) & (np.arange(len(c)) < prox) & (mins == 570) & (dow <= 4))[0] \
                if prox - i0 < 20000 else []:
            seg = slice(i0, k)
            tocado = l[seg].min() <= sexta if lado == -1 else h[seg].max() >= sexta
            if tocado:
                break
            lado_de[dia[k]] = lado; alvo_de[dia[k]] = sexta
    sin = _rompe(m1, gh, gl, lambda d: {lado_de[d]} if d in lado_de else set())
    out = []
    for (i, lado, ent, stop, _, fim) in sin:
        al = alvo_de[dia[i]]
        if lado * (al - ent) > 0:
            out.append((i, lado, ent, stop, al, fim))
    return out


def nwog_semana(m1):
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    mins, dow = T["mins"], T["dow"]
    out = []
    for i0, sexta, lado, prox in _nwog(m1, T, c, a):
        k = i0
        while k < prox and not (dow[k] == 0 and mins[k] == 574):   # vela 9:34 de segunda (fecho dos 1.os 5m)
            k += 1
        if k + 1 >= prox:
            continue
        hi, lo = h[i0:k + 1].max(), l[i0:k + 1].min()
        if (lado == -1 and lo <= sexta) or (lado == 1 and hi >= sexta):   # NWOG ja tocado
            continue
        i = k + 1
        stop = hi + 0.25 if lado == -1 else lo - 0.25
        if abs(o[i] - stop) > 0.4 * a[i] or lado * (sexta - o[i]) <= 0:
            continue
        fim = i
        while fim < prox and not (dow[fim] == 4 and mins[fim] >= 955):
            fim += 1
        out.append((i, lado, o[i], stop, sexta, min(fim, prox - 1) if prox < len(c) else fim))
    return out


IDEIAS["nwog-rompe"] = nwog_rompe
IDEIAS["nwog-semana"] = nwog_semana


# ---------------- TP no fim do quadrado verde (#712-#713, pedido do Antonio 2026-12-06) ----------------
def rg2l_alvo3(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=3.0)


def rg2l_parc2(m1):
    """#473 igual; a saida parcial (metade a +2R, stop do resto na entrada) e feita pelo simular (atributo parcial)."""
    return rompe_globex_2l(m1)


rg2l_parc2.parcial = 2.0
IDEIAS["rg2l-alvo3"] = rg2l_alvo3
IDEIAS["rg2l-parc2"] = rg2l_parc2


def rg2l_alvo5(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=5.0)


IDEIAS["rg2l-alvo5"] = rg2l_alvo5


def rg2l_alvo5_mnq(m1):
    """#716: #714 so com stops que cabem em 1 MNQ a 1% de 50 000 USD (stop <= 250 pts); maiores ficam de fora (nunca > 1%)."""
    return [s for s in rg2l_alvo5(m1) if abs(s[2] - s[3]) <= 250.0]


IDEIAS["rg2l-alvo5-mnq"] = rg2l_alvo5_mnq


# ---------------- Trades curtas (max 30 min) com win rate alto (#717-#719, pedido do Antonio 2026-12-06) ----------------
def _curta(sinais, minutos=30):
    """Corta a duracao maxima: sai na abertura da vela 30 min depois da entrada (se o stop/alvo nao bateram antes)."""
    return [(i, lado, e, st, al, min(j, i + minutos)) for (i, lado, e, st, al, j) in sinais]


def rg2l_30m_15r(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _curta(_rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=1.5))


def rg2l_30m_1r(m1):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _curta(_rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=1.0))


def rg_falso_30m(m1):
    """#719: rutura falsa do range Globex (9:30-11:00): um fecho de 5m fora do range e o fecho de 5m seguinte de volta para dentro
    -> entra CONTRA a rutura na abertura seguinte; stop no extremo do dia desde as 9:30 +-1 tick; TP 1R; maximo 30 min; 1 por dia;
    salta se o risco > 0.4 ATR (como a #473)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    out, feito, lo, hi, fora = [], set(), {}, {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if d in feito or (mins[k] + 1) % 5 or k + 1 >= n or not np.isfinite(a[k]) or not np.isfinite(gh[k]):
            continue
        f = fora.get(d)
        if f == 1 and c[k] < gh[k]:           # rompeu por cima e voltou para dentro -> short
            feito.add(d); stop = hi[d] + 0.25; r = stop - o[k + 1]
            if 0 < r <= 0.4 * a[k]:
                out.append((k + 1, -1, o[k + 1], stop, o[k + 1] - r, min(n - 1, k + 31)))
        elif f == -1 and c[k] > gl[k]:        # rompeu por baixo e voltou -> long
            feito.add(d); stop = lo[d] - 0.25; r = o[k + 1] - stop
            if 0 < r <= 0.4 * a[k]:
                out.append((k + 1, 1, o[k + 1], stop, o[k + 1] + r, min(n - 1, k + 31)))
        if c[k] > gh[k]:
            fora[d] = 1
        elif c[k] < gl[k]:
            fora[d] = -1
        else:
            fora.pop(d, None)
    return out


IDEIAS["rg2l-30m-1.5r"] = rg2l_30m_15r
IDEIAS["rg2l-30m-1r"] = rg2l_30m_1r
IDEIAS["rg-falso-30m"] = rg_falso_30m


# ---------------- Stop pequeno em zona protegida + alvo na liquidez obvia (#720-#722, pedido do Antonio 2026-12-06) ----------------
def _niveis_dol(m1, T):
    """Por vela: maximo/minimo da sessao cash (9:30-16:00) do dia anterior (PDH/PDL) e maximo/minimo da semana anterior (PWH/PWL)."""
    mins, dia = T["mins"], T["dia"]
    h, l = m1["high"].to_numpy(), m1["low"].to_numpy()
    cash = (mins >= 570) & (mins < 960)
    D = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    pdh = pd.Series(dia).map(D["h"].shift(1)).to_numpy()
    pdl = pd.Series(dia).map(D["l"].shift(1)).to_numpy()
    x = D.index[-1]   # o asi8 vem em s/ms/us/ns conforme o indice (BUG ate 2026-12-07: lido como ns -> semana passada nunca existia)
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    sem = pd.to_datetime(pd.Series(D.index), unit=unid).dt.to_period("W-SUN").to_numpy()
    W = pd.DataFrame({"h": D["h"].to_numpy(), "l": D["l"].to_numpy(), "w": sem}).groupby("w").agg(h=("h", "max"), l=("l", "min"))
    wk = pd.Series(W.index)
    prevW = dict(zip(wk.iloc[1:].to_numpy(), zip(W["h"].to_numpy()[:-1], W["l"].to_numpy()[:-1])))
    dsem = dict(zip(D.index, sem))
    pw = pd.Series(dia).map(lambda d: prevW.get(dsem.get(d), (np.nan, np.nan)))
    return pdh, pdl, np.array([x[0] for x in pw]), np.array([x[1] for x in pw])


def _rompe_vela(m1, alvo="5r"):
    """Entrada da #473 (1.o fecho de 5m fora do range Globex, 9:30-11:00, 1 por dia), mas o stop fica atras da VELA de 5m que rompeu
    (zona protegida: o deslocamento que partiu o nivel) +-1 tick. alvo: '5r' (TP 5R), '2r' (TP 2R) ou 'dol' (liquidez obvia mais
    proxima no sentido: PDH/PWH para long, PDL/PWL para short; salta se estiver a menos de 1R ou nao existir). Sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    if alvo == "dol":
        pdh, pdl, pwh, pwl = _niveis_dol(m1, T)
    out, feito = [], set()
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        if d in feito or (mins[k] + 1) % 5 or k + 1 >= n or k < 4 or not np.isfinite(a[k]) or not np.isfinite(gh[k]):
            continue
        lado = 1 if c[k] > gh[k] else -1 if c[k] < gl[k] else 0
        if not lado:
            continue
        feito.add(d)
        e = o[k + 1]
        stop = l[k - 4:k + 1].min() - 0.25 if lado == 1 else h[k - 4:k + 1].max() + 0.25
        r = lado * (e - stop)
        if r <= 0 or r > 0.4 * a[k]:
            continue
        if alvo == "dol":
            cand = [x for x in ((pdh[k], pwh[k]) if lado == 1 else (pdl[k], pwl[k])) if np.isfinite(x) and lado * (x - e) >= r]
            if not cand:
                continue
            al = min(cand) if lado == 1 else max(cand)
        else:
            al = e + lado * (5.0 if alvo == "5r" else 2.0) * r
        out.append((k + 1, lado, e, stop, al, f[k + 1]))
    return out


def rg_vela_5r(m1):
    return _rompe_vela(m1, "5r")


def rg_vela_2r(m1):
    return _rompe_vela(m1, "2r")


def rg_vela_dol(m1):
    return _rompe_vela(m1, "dol")


IDEIAS["rg-vela-5r"] = rg_vela_5r
IDEIAS["rg-vela-2r"] = rg_vela_2r
IDEIAS["rg-vela-dol"] = rg_vela_dol


# ---------------- Prop firms: reteste do nivel e breakeven (#723-#725, pedido do Antonio 2026-12-06) ----------------
def _reteste(m1, alvo="5r"):
    """Depois do 1.o fecho de 5m fora do range Globex (9:30-11:00), espera que o preco VOLTE ao nivel rompido ate as 11:30 e entra
    ai (ordem limite no nivel; se abrir para la, entra na abertura). Stop curto do outro lado do nivel: 0.1 ATR. alvo '5r' = TP 5R;
    'topo' = TP no extremo do movimento entre a rutura e o reteste (liquidez obvia; salta se < 1R). Sai 15:55. 1 por dia."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    out, feito = [], set()
    n = len(c)
    ks = np.nonzero((mins >= 570) & (mins < 660))[0]
    for k in ks:
        d = dia[k]
        if d in feito or (mins[k] + 1) % 5 or not np.isfinite(a[k]) or not np.isfinite(gh[k]):
            continue
        lado = 1 if c[k] > gh[k] else -1 if c[k] < gl[k] else 0
        if not lado:
            continue
        feito.add(d)
        nivel = gh[k] if lado == 1 else gl[k]
        ext = h[k] if lado == 1 else l[k]
        j = k + 1
        while j < n and dia[j] == d and mins[j] < 690:
            if (lado == 1 and l[j] <= nivel) or (lado == -1 and h[j] >= nivel):
                e = min(o[j], nivel) if lado == 1 else max(o[j], nivel)
                stop = nivel - lado * 0.1 * a[k]
                r = lado * (e - stop)
                if r > 0:
                    if alvo == "topo":
                        al = ext
                        if lado * (al - e) < r:
                            break
                    else:
                        al = e + lado * 5.0 * r
                    out.append((j, lado, e, stop, al, f[j]))
                break
            ext = max(ext, h[j]) if lado == 1 else min(ext, l[j])
            j += 1
    return out


def rg_reteste_5r(m1):
    return _reteste(m1, "5r")


def rg_reteste_topo(m1):
    return _reteste(m1, "topo")


def rg2l_alvo5_be1(m1):
    return rg2l_alvo5(m1)


rg2l_alvo5_be1.be = 1.0
IDEIAS["rg-reteste-5r"] = rg_reteste_5r
IDEIAS["rg-reteste-topo"] = rg_reteste_topo
IDEIAS["rg2l-alvo5-be1"] = rg2l_alvo5_be1


# ---------------- Stop maximo de 50 pts com RR fixo (#726-#729, pedido do Antonio 2026-12-06) ----------------
def _rg_stop50(m1, rr):
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return [s for s in _rompe(m1, gh, gl, lambda d: {1, -1}, alvo_r=rr) if abs(s[2] - s[3]) <= 50.0]


def rg_stop50_1r(m1):
    return _rg_stop50(m1, 1.0)


def rg_stop50_15r(m1):
    return _rg_stop50(m1, 1.5)


def rg_stop50_2r(m1):
    return _rg_stop50(m1, 2.0)


def rg_fvg5m(m1, rr=1.5, stop_max=50.0):
    """#729: direcao da #473 (1.o fecho de 5m fora do range Globex, 9:30-11:00). Depois do sinal, o 1.o FVG de 5m no mesmo sentido
    (long: minimo da vela 3 > maximo da vela 1) que fecha depois do sinal e ate as 11:30 -> ordem limite na borda do gap (minimo da
    vela 3 num long) ate as 12:00; stop atras da vela 1 (+-1 tick); salta se o stop > 50 pts; TP 1.5R; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    f = mapa_fim(T, 955)
    n = len(c)
    out = []
    for (k1, lado, e0, st0, _, _) in rompe_globex_2l(m1):
        d = dia[k1]
        ksig = k1 - 1                      # ultima vela de 1m da vela de 5m do sinal
        # velas de 5m do dia desde as 9:30 ate as 11:30
        ks = [k for k in range(ksig - 5 * 30, min(n, ksig + 5 * 30)) if k >= 0 and dia[k] == d and 570 <= mins[k] < 690]
        if not ks:
            continue
        v5 = {}
        for k in ks:
            b = (mins[k] - 570) // 5
            if b not in v5:
                v5[b] = [k, k, h[k], l[k]]
            else:
                v5[b][1] = k; v5[b][2] = max(v5[b][2], h[k]); v5[b][3] = min(v5[b][3], l[k])
        bs = sorted(v5)
        alvo = None
        for x in range(2, len(bs)):
            b1, b2, b3 = v5[bs[x - 2]], v5[bs[x - 1]], v5[bs[x]]
            if bs[x] - bs[x - 2] != 2 or b3[1] <= ksig or mins[b3[1]] % 5 != 4:
                continue
            if lado == 1 and b3[3] > b1[2]:
                ent, stop = b3[3], b1[3] - 0.25
            elif lado == -1 and b3[2] < b1[3]:
                ent, stop = b3[2], b1[2] + 0.25
            else:
                continue
            alvo = (b3[1], ent, stop)
            break
        if alvo is None:
            continue
        kf, ent, stop = alvo
        r = lado * (ent - stop)
        if r <= 0 or r > stop_max:
            continue
        j = kf + 1
        while j < n and dia[j] == d and mins[j] < 720:
            if (lado == 1 and l[j] <= ent) or (lado == -1 and h[j] >= ent):
                e = min(o[j], ent) if lado == 1 else max(o[j], ent)
                if lado * (e - stop) > 0:
                    out.append((j, lado, e, stop, e + lado * rr * (lado * (e - stop)), f[j]))
                break
            j += 1
    return out


IDEIAS["rg-stop50-1r"] = rg_stop50_1r
IDEIAS["rg-stop50-1.5r"] = rg_stop50_15r
IDEIAS["rg-stop50-2r"] = rg_stop50_2r
IDEIAS["rg-fvg5m-1.5r"] = rg_fvg5m


# ---------------- Lucid: pernas intraday novas (#730, #733; pedido do Antonio 2026-12-06) ----------------
def gap_fecha(m1):
    """#730: gap da abertura cash (9:30 vs fecho das 16:00 de ontem) entre 0.15 e 0.6 ATR. Se a 1.a vela de 5m (9:30-9:35) fecha no
    sentido de fechar o gap, entra a favor do fecho na abertura das 9:35; stop atras do extremo dessa vela (+-1 tick; salta se > 50 pts);
    alvo = fecho de ontem (salta se < 1R); sai as 12:00."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    ontem = pd.Series(dia).map(c16.shift(1)).to_numpy()
    f = mapa_fim(T, 720)
    out = []
    p930 = _primeiro(mins, dia, 570)
    for d, k in p930.items():
        if k + 5 >= len(c) or not np.isfinite(a[k]) or not np.isfinite(ontem[k]) or mins[k + 4] != 574:
            continue
        gap = o[k] - ontem[k]
        if not (0.15 * a[k] <= abs(gap) <= 0.6 * a[k]):
            continue
        lado = -1 if gap > 0 else 1
        if lado * (c[k + 4] - o[k]) <= 0:                 # a 1.a vela de 5m tem de andar no sentido do fecho
            continue
        e = o[k + 5]
        stop = (h[k:k + 5].max() + 0.25) if lado == -1 else (l[k:k + 5].min() - 0.25)
        r = lado * (e - stop)
        if r <= 0 or r > 50 or lado * (ontem[k] - e) < r:
            continue
        out.append((k + 5, lado, e, stop, ontem[k], f[k + 5]))
    return out


def arranque_forte(m1):
    """#733: opening drive. A 1.a meia hora (9:30-10:00) andou >= 0.3 ATR e fechou no quarto extremo do seu range -> entra a favor
    na abertura das 10:00; stop no meio do range da meia hora (+-1 tick; salta se > 0.25 ATR ou > 125 pts); TP 2R; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    out = []
    for d, k in _primeiro(mins, dia, 570).items():
        j = k + 30
        if j >= len(c) or mins[j] != 600 or dia[j] != d or not np.isfinite(a[k]):
            continue
        hi, lo = h[k:j].max(), l[k:j].min()
        mov, cl = c[j - 1] - o[k], c[j - 1]
        if abs(mov) < 0.3 * a[k] or hi - lo <= 0:
            continue
        pos = (cl - lo) / (hi - lo)
        lado = 1 if (mov > 0 and pos >= 0.75) else -1 if (mov < 0 and pos <= 0.25) else 0
        if not lado:
            continue
        e = o[j]
        stop = (hi + lo) / 2 - lado * 0.25
        r = lado * (e - stop)
        if r <= 0 or r > 0.25 * a[k] or r > 125:
            continue
        out.append((j, lado, e, stop, e + lado * 2 * r, f[j]))
    return out


IDEIAS["gap-fecha"] = gap_fecha
IDEIAS["arranque-forte"] = arranque_forte


# ---------------- #731 com trades mais curtas e win rate alto (#734-#737, pedido do Antonio 2026-12-06) ----------------
def _com_alvo(fn, k):
    """Mesma entrada e stop da perna; alvo fixo a k*R (substitui o alvo/saida por tempo continua as 15:55)."""
    def f(m1):
        return [(i, lado, e, st, e + lado * k * abs(e - st), j) for (i, lado, e, st, al, j) in fn(m1)]
    return f


def _com_parcial(fn, k):
    def f(m1):
        return fn(m1)
    f.parcial = k
    return f


for _nome, _fn in (("rg2l-alvo5", rg2l_alvo5), ("rompe-manha-2l", rompe_manha_2l), ("eventos-reacao", eventos_reacao),
                   ("rg2l-retoma", rg2l_retoma)):
    IDEIAS[_nome + "-tp05"] = _com_alvo(_fn, 0.5)
    IDEIAS[_nome + "-tp075"] = _com_alvo(_fn, 0.75)
    IDEIAS[_nome + "-parc05"] = _com_parcial(_fn, 0.5)


# ---------------- #737-#740: #731 com alvo 1R (win = trade fechada a >= +1R) + 1 filtro (pedido do Antonio 2026-12-06) ----------------
def _tp1_filtro(fn, tipo):
    """Mesmas entradas/stops da perna, alvo fixo 1R, e so os sinais que passam o filtro do dia (so informacao anterior a entrada).
    tipo: '' (sem filtro), 'comp' (range Globex de hoje < mediana dos 20 dias anteriores), 'gap' (abertura das 9:30 do lado
    da trade face ao fecho das 16:00 de ontem), 'reg' (longs so com NQ acima da media de 200 dias ontem, shorts so abaixo)."""
    base = _com_alvo(fn, 1.0)

    def f(m1):
        sig = base(m1)
        if not tipo:
            return sig
        T, o, h, l, c = _base(m1)
        dia, tday = T["dia"], T["tday"]
        if tipo == "comp":
            gh, gl = _globex(m1, T)
            rg = pd.Series(gh - gl, index=tday).groupby(level=0).first()
            med = rg.shift(1).rolling(20, min_periods=20).median()
            ok = (rg < med)
            okv = pd.Series(tday).map(ok).fillna(False).astype(bool).to_numpy()
            return [s for s in sig if okv[s[0]]]
        if tipo in ("gapf", "gapreg"):
            c16 = _c16(m1, T); ontem = c16.shift(1); a = _atr_d(m1, T)
            p930 = _primeiro(T["mins"], dia, 570)
            g = {d: o[i] - ontem.get(d, np.nan) for d, i in p930.items()}
            if tipo == "gapf":
                return [s for s in sig if np.isfinite(g.get(dia[s[0]], np.nan)) and np.sign(g[dia[s[0]]]) == s[1]
                        and abs(g[dia[s[0]]]) >= 0.15 * a[s[0]]]
            up = _reg_ontem_set(m1, T)
            return [s for s in sig if np.isfinite(g.get(dia[s[0]], np.nan)) and np.sign(g[dia[s[0]]]) == s[1]
                    and ((s[1] == 1) == (dia[s[0]] in up))]
        if tipo == "gap":
            c16 = _c16(m1, T)
            ontem = c16.shift(1)
            p930 = _primeiro(T["mins"], dia, 570)
            sinal = {d: np.sign(o[i] - ontem.get(d, np.nan)) for d, i in p930.items() if np.isfinite(ontem.get(d, np.nan))}
            return [s for s in sig if sinal.get(dia[s[0]], 0) == s[1]]
        if tipo == "reg":
            up = _reg_ontem_set(m1, T)
            c16 = _c16(m1, T)
            tem = set(c16.index[c16.rolling(200).mean().shift(1).notna().to_numpy()])
            return [s for s in sig if dia[s[0]] in tem and ((s[1] == 1) == (dia[s[0]] in up))]
        raise ValueError(tipo)
    return f


for _nome, _fn in (("rg2l-alvo5", rg2l_alvo5), ("rompe-manha-2l", rompe_manha_2l), ("eventos-reacao", eventos_reacao),
                   ("rg2l-retoma", rg2l_retoma)):
    for _t in ("", "comp", "gap", "reg"):
        IDEIAS[_nome + "-tp1" + ("-" + _t if _t else "")] = _tp1_filtro(_fn, _t)


def rg2l_alvo5_cedo(m1):
    """#744: rutura Globex 2 lados so ate as 10:00 (abertura forte), TP 5R (o _tp1_filtro troca para 1R)."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    return _rompe(m1, gh, gl, lambda d: {1, -1}, fim_janela=600, alvo_r=5.0)


for _nome, _fn in (("rg2l-alvo5", rg2l_alvo5), ("rompe-manha-2l", rompe_manha_2l), ("eventos-reacao", eventos_reacao),
                   ("rg2l-retoma", rg2l_retoma)):
    for _t in ("gapf", "gapreg"):
        IDEIAS[_nome + "-tp1-" + _t] = _tp1_filtro(_fn, _t)
IDEIAS["rg2l-cedo-tp1-gap"] = _tp1_filtro(rg2l_alvo5_cedo, "gap")


# #745 (pedido do Antonio 2026-12-06: "nao quero trades sem take profit"): as pernas sem alvo da #731 passam a ter TP 5R (igual a rutura Globex)
for _nome, _fn in (("rompe-manha-2l", rompe_manha_2l), ("eventos-reacao", eventos_reacao), ("rg2l-retoma", rg2l_retoma)):
    IDEIAS[_nome + "-tp5"] = _com_alvo(_fn, 5.0)


# ---------------------------------------------------------------- #750-#753 scalps no recuo a EMA20 de 5m num dia com direcao (2026-12-07)
def _velas5(m1):
    """Velas de 5m (rotulo no inicio) com o indice da ultima vela de 1m de cada uma e a EMA20 do fecho de 5m."""
    s = m1[["open", "high", "low", "close"]].copy()
    s["k"] = np.arange(len(s))
    v = s.resample("5min", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last", "k": "last"}).dropna()
    v["ema"] = v["close"].ewm(span=20, adjust=False).mean()
    return v


def _recuos(m1, dir_ini, fim_min, max_dia=3, teto=0.1, alvo_r=1.0, max_min=45, sair=955):
    """dir_ini: dict dia -> (lado, indice de 1m a partir do qual vale). Recuo: vela de 5m fechada que toca a EMA20 e fecha do lado da
    tendencia (acima da EMA e da abertura no long); entra na abertura seguinte; stop no extremo da vela -/+ 1 tick; TP alvo_r."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, sair)
    v = _velas5(m1)
    n = len(c)
    out, cnt = [], {}
    for vo, vh, vl, vc, kk, e in zip(v["open"].to_numpy(), v["high"].to_numpy(), v["low"].to_numpy(), v["close"].to_numpy(),
                                     v["k"].to_numpy(), v["ema"].to_numpy()):
        k = int(kk)
        if k + 1 >= n:
            continue
        d = dia[k]
        if d not in dir_ini or mins[k] >= fim_min or dia[k + 1] != d:
            continue
        lado, desde = dir_ini[d]
        if k < desde or cnt.get(d, 0) >= max_dia or not np.isfinite(a[k]):
            continue
        ent = o[k + 1]
        if lado == 1 and vl <= e and vc > e and vc > vo:
            stop = vl - 0.25
        elif lado == -1 and vh >= e and vc < e and vc < vo:
            stop = vh + 0.25
        else:
            continue
        risco = lado * (ent - stop)
        if risco <= 0 or risco > teto * a[k]:
            continue
        cnt[d] = cnt.get(d, 0) + 1
        out.append((k + 1, lado, ent, stop, ent + lado * alvo_r * risco, min(k + 1 + max_min, f[k + 1])))
    return out


def _dir_globex(m1):
    """dia -> (lado, indice): 1.o fecho de 5m fora do range Globex entre 9:30 e 11:00."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    res = {}
    for k in np.nonzero((mins >= 570) & (mins < 660) & ((mins + 1) % 5 == 0))[0]:
        d = dia[k]
        if d in res or not np.isfinite(gh[k]):
            continue
        if c[k] > gh[k]:
            res[d] = (1, k + 1)
        elif c[k] < gl[k]:
            res[d] = (-1, k + 1)
    return res


def _dir_movimento(m1, ate_min, min_atr):
    """dia -> (lado, indice): fecho da vela das ate_min-1 vs abertura das 9:30, se |movimento| >= min_atr x ATR."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    abre = _primeiro(mins, dia, 570)
    res = {}
    for k in np.nonzero(mins == ate_min - 1)[0]:
        d = dia[k]
        if d not in abre or not np.isfinite(a[k]):
            continue
        mv = c[k] - o[abre[d]]
        if abs(mv) >= min_atr * a[k]:
            res[d] = (1 if mv > 0 else -1, k + 1)
    return res


def recuo_globex(m1):
    return _recuos(m1, _dir_globex(m1), 780)


def recuo_arranque(m1):
    return _recuos(m1, _dir_movimento(m1, 600, 0.15), 720)


def recuo_tarde(m1):
    return _recuos(m1, _dir_movimento(m1, 810, 0.3), 930)


def recuo_globex_1(m1):
    return _recuos(m1, _dir_globex(m1), 780, max_dia=1)


IDEIAS.update({"recuo-globex": recuo_globex, "recuo-arranque": recuo_arranque, "recuo-tarde": recuo_tarde, "recuo-globex-1": recuo_globex_1})


# ---------------------------------------------------------------- #754-#757 varrimentos de liquidez com SL/TP fixos em pontos (2026-12-07)
def _nivel_cash(m1, T, ontem=True):
    """Por vela: maximo/minimo da sessao cash 9:30-16:00 NY de ONTEM (ontem=True) ou do proprio dia NY (so valido depois das 16:00)."""
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    G = pd.DataFrame({"h": m1["high"].to_numpy()[cash], "l": m1["low"].to_numpy()[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    if ontem:
        G = G.shift(1)
    return pd.Series(dia).map(G["h"]).to_numpy(), pd.Series(dia).map(G["l"]).to_numpy()


def _nivel_asia(m1, T):
    """Por vela: maximo/minimo da Asia (18:00-2:00 NY) do mesmo dia de negociacao."""
    mins, tday = T["mins"], T["tday"]
    a = (mins >= 1080) | (mins < 120)
    G = pd.DataFrame({"h": m1["high"].to_numpy()[a], "l": m1["low"].to_numpy()[a], "k": tday[a]}).groupby("k").agg(h=("h", "max"), l=("l", "min"))
    return pd.Series(tday).map(G["h"]).to_numpy(), pd.Series(tday).map(G["l"]).to_numpy()


def _varre(m1, T, nh, nl, ini_min, fim_min, fim_idx, sl_pts=50.0, tp_pts=100.0):
    """Vela de 5m fechada (comeca em [ini_min, fim_min)) que passa o nivel com a wick e fecha de volta para dentro -> entra contra na
    abertura seguinte; SL/TP fixos em pontos; a wick tem de ficar dentro do SL. 1 por dia (tday); o 1.o toque de cada lado decide."""
    mins, tday = T["mins"], T["tday"]
    o = m1["open"].to_numpy()
    # ES (confirmacao): os pontos sao do NQ; no ES usa ~0.28x (o ES anda ~1/3.5 dos pontos do NQ em 2019-2026)
    esc = 1.0 if float(np.nanmedian(m1["close"].to_numpy())) > 9000 else 0.28
    sl_pts, tp_pts = sl_pts * esc, tp_pts * esc
    v = _velas5(m1)
    n = len(o)
    out, feito, morto = [], set(), set()
    ini = v["k"].to_numpy().astype(int) - 4   # 1.a vela de 1m de cada vela de 5m
    for vh, vl, vc, kk, k0 in zip(v["high"].to_numpy(), v["low"].to_numpy(), v["close"].to_numpy(), v["k"].to_numpy(), ini):
        k = int(kk)
        if k + 1 >= n or k0 < 0:
            continue
        mm = mins[k0]
        dentro = (mm >= ini_min and mm < fim_min) if ini_min < fim_min else (mm >= ini_min or mm < fim_min)
        d = tday[k]
        if not dentro or d in feito or tday[k + 1] != d:
            continue
        H, L = nh[k], nl[k]
        if not (np.isfinite(H) and np.isfinite(L)):
            continue
        ent = o[k + 1]
        sinal = None
        if vh > H and (d, 1) not in morto:
            if vc < H and vh + 0.25 <= ent + sl_pts:
                sinal = (-1, ent + sl_pts, ent - tp_pts)
            else:
                morto.add((d, 1))
        if sinal is None and vl < L and (d, -1) not in morto:
            if vc > L and vl - 0.25 >= ent - sl_pts:
                sinal = (1, ent - sl_pts, ent + tp_pts)
            else:
                morto.add((d, -1))
        if sinal is None:
            continue
        feito.add(d)
        out.append((k + 1, sinal[0], ent, sinal[1], sinal[2], fim_idx[k + 1]))
    return out


def _fim_tday(T, ate_min):
    """Para cada vela, o indice da 1.a vela do MESMO dia de negociacao com minuto ate_min (entre 0:00 e 18:00), ou a ultima do dia."""
    mins, tday = T["mins"], T["tday"]
    n = len(mins)
    res = np.full(n, n - 1)
    nxt = n - 1
    for k in range(n - 1, -1, -1):
        if k == n - 1 or tday[k] != tday[k + 1]:
            nxt = k
        if mins[k] >= ate_min and mins[k] < 1080:
            nxt = k
        res[k] = nxt
    return res


def varre_pdhl_100(m1):
    T = tempo(m1)
    nh, nl = _nivel_cash(m1, T, ontem=True)
    return _varre(m1, T, nh, nl, 570, 720, mapa_fim(T, 955))


def varre_asia_londres_100(m1):
    T = tempo(m1)
    nh, nl = _nivel_asia(m1, T)
    return _varre(m1, T, nh, nl, 120, 300, mapa_fim(T, 955))


def varre_ny_asia_100(m1):
    T = tempo(m1)
    nh, nl = _nivel_cash(m1, T, ontem=False)
    return _varre(m1, T, nh, nl, 1200, 1380, _fim_tday(T, 565))


def varre_pdhl_100_1r(m1):
    T = tempo(m1)
    nh, nl = _nivel_cash(m1, T, ontem=True)
    return _varre(m1, T, nh, nl, 570, 720, mapa_fim(T, 955), sl_pts=100.0, tp_pts=100.0)


IDEIAS.update({"varre-pdhl-100": varre_pdhl_100, "varre-asia-londres-100": varre_asia_londres_100,
               "varre-ny-asia-100": varre_ny_asia_100, "varre-pdhl-100-1r": varre_pdhl_100_1r})


# ---------------------------------------------------------------- #758-#759 bot prop firm: pernas da #745 com saida maxima de 2h (2026-12-07)
def _curta_prop(nome, max_min=120, alvo_r=None):
    base = IDEIAS[nome]

    def f(m1):
        out = []
        for (i, lado, ent, stop, alvo, i_fim) in base(m1):
            if alvo_r is not None:
                alvo = ent + lado * alvo_r * abs(ent - stop)
            out.append((i, lado, ent, stop, alvo, min(i_fim, i + max_min)))
        return out
    f.parcial = getattr(base, "parcial", 0.0)
    f.be = getattr(base, "be", 0.0)
    return f


for _n in ("rg2l-alvo5", "rompe-manha-2l-tp5", "eventos-reacao-tp5", "rg2l-retoma-tp5"):
    IDEIAS[_n + "-2h"] = _curta_prop(_n)
    IDEIAS[_n + "-2h-tp2"] = _curta_prop(_n, alvo_r=2.0)


# ---------------------------------------------------------------- #760-#769 fornada prop firm (pedido do Antonio, 2026-12-07)
# Regras comuns: dentro de um dia de negociacao do CME, SL e TP na entrada, stop <= 100 pts no NQ (200 USD = 1 MNQ; ES 28 pts).
PROP_MAX = 100.0
_OUTRO_CACHE: dict = {}


def _esc(m1):
    return 1.0 if float(np.nanmedian(m1["close"].to_numpy())) > 9000 else 0.28


def _outro(m1):
    """O outro mercado (ES para o NQ e vice-versa) alinhado ao indice de m1 (so velas ja existentes; ffill)."""
    from .data import load_fut1m
    key = "es" if _esc(m1) == 1.0 else "nq"
    k = (key, len(m1), m1.index[0], m1.index[-1])
    if k not in _OUTRO_CACHE:
        x = load_fut1m(key, "dev", adjusted=True)
        _OUTRO_CACHE.clear()
        _OUTRO_CACHE[k] = x[["open", "high", "low", "close"]].reindex(m1.index).ffill()
    return _OUTRO_CACHE[k]


def _cash_dias(m1, T):
    """Por dia cash (dia NY): abertura 9:30, maximo, minimo, fecho das 16:00 (velas 9:30-15:59)."""
    mins, dia = T["mins"], T["dia"]
    s = (mins >= 570) & (mins < 960)
    G = pd.DataFrame({"o": m1["open"].to_numpy()[s], "h": m1["high"].to_numpy()[s], "l": m1["low"].to_numpy()[s],
                      "c": m1["close"].to_numpy()[s], "d": dia[s]}).groupby("d").agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"))
    return G


def _pf_cash_long(m1, dias_ok, k_atr=0.25, tp_r=1.0, sair=955):
    """Long na abertura das 9:30 dos dias em dias_ok; stop min(k_atr x ATR, 100 pts); TP tp_r x R; sai sair (15:55)."""
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    lim = PROP_MAX * _esc(m1)
    f = mapa_fim(T, sair)
    out = []
    for d, i in _primeiro(T["mins"], T["dia"], 570).items():
        if d not in dias_ok or not np.isfinite(a[i]):
            continue
        r = min(k_atr * a[i], lim)
        out.append((i, 1, o[i], o[i] - r, o[i] + tp_r * r, f[i]))
    return out


def _noite_long(m1, ok, k_atr=0.25, tp_r=1.0):
    """Long na reabertura das 18:00 (Globex) se ok(dia cash seguinte, ultimo dia cash antes) e verdadeiro; stop min(k_atr x ATR, 100); TP tp_r x R;
    sai as 9:25 NY do mesmo dia de negociacao."""
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    lim = PROP_MAX * _esc(m1)
    f = _fim_tday(T, 565)
    cash = np.array(sorted(_primeiro(T["mins"], T["dia"], 570)))
    out = []
    for d, i in _primeiro(T["mins"], T["dia"], 1080).items():
        if not np.isfinite(a[i]):
            continue
        p = np.searchsorted(cash, d, side="right") - 1   # ultimo dia cash <= dia da reabertura
        nxt = cash[p + 1] if p + 1 < len(cash) else None   # dia cash desta sessao (o tday vem noutra unidade de tempo)
        if p < 0 or not ok(nxt, cash[p]):
            continue
        r = min(k_atr * a[i], lim)
        out.append((i, 1, o[i], o[i] - r, o[i] + tp_r * r, f[i]))
    return out


def _tom_dias(m1, T):
    ds = sorted(_primeiro(T["mins"], T["dia"], 570))
    x = ds[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    mes = pd.to_datetime(ds, unit=unid).to_period("M")
    ok = set()
    for k in range(len(ds) - 1):
        if mes[k] != mes[k + 1]:
            ok.update(ds[max(k, 0):k + 4])   # ultimo dia do mes + 3 primeiros do seguinte
    return ok


def smt_globex(m1):
    """#760: SMT. Vela de 5m (9:30-11:00) do mercado passa o nivel Globex e fecha de volta para dentro, e o outro mercado nao passou o
    seu nivel Globex desde as 9:30 -> contra; stop no extremo do dia desde as 9:30 +-1 tick (salta > 100 pts); TP 2R; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    X = _outro(m1)
    xh, xl = X["high"].to_numpy(), X["low"].to_numpy()
    xgh, xgl = _globex(X, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, hi, lo, oh, ol = [], set(), {}, {}, {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        hi[d] = max(hi.get(d, -1e18), h[k]); lo[d] = min(lo.get(d, 1e18), l[k])
        if np.isfinite(xh[k]):
            oh[d] = max(oh.get(d, -1e18), xh[k]); ol[d] = min(ol.get(d, 1e18), xl[k])
        if d in feito or (mins[k] + 1) % 5 or k + 1 >= n or not (np.isfinite(gh[k]) and np.isfinite(xgh[k])):
            continue
        v0 = k - 4
        vh, vl = h[v0:k + 1].max(), l[v0:k + 1].min()
        e = o[k + 1]
        if vh > gh[k] and c[k] < gh[k] and oh.get(d, -1e18) <= xgh[k]:
            feito.add(d); st = hi[d] + 0.25; r = st - e
            if 0 < r <= lim:
                out.append((k + 1, -1, e, st, e - 2 * r, f[k + 1]))
        elif vl < gl[k] and c[k] > gl[k] and ol.get(d, 1e18) >= xgl[k]:
            feito.add(d); st = lo[d] - 0.25; r = e - st
            if 0 < r <= lim:
                out.append((k + 1, 1, e, st, e + 2 * r, f[k + 1]))
    return out


def rg_es_confirma(m1):
    """#761: sinais da rg2l-alvo5 (#745) so quando o outro mercado ja fechou (1m) para la do SEU nivel Globex no mesmo sentido nesse
    dia (desde as 9:30, ate a vela do sinal); stop > 100 pts salta."""
    T = tempo(m1)
    X = _outro(m1)
    xc = X["close"].to_numpy()
    xgh, xgl = _globex(X, T)
    mins, dia = T["mins"], T["dia"]
    lim = PROP_MAX * _esc(m1)
    out = []
    for (i, lado, e, st, al, j) in IDEIAS["rg2l-alvo5"](m1):
        if abs(e - st) > lim:
            continue
        k0 = i - 1
        while k0 > 0 and dia[k0 - 1] == dia[i] and mins[k0 - 1] >= 570:
            k0 -= 1
        seg = slice(k0, i)
        if lado == 1 and np.nanmax(xc[seg] - xgh[seg]) > 0:
            out.append((i, lado, e, st, al, j))
        elif lado == -1 and np.nanmin(xc[seg] - xgl[seg]) < 0:
            out.append((i, lado, e, st, al, j))
    return out


def tom_dia(m1):
    T = tempo(m1)
    return _pf_cash_long(m1, _tom_dias(m1, T))


def tom_noite(m1):
    T = tempo(m1)
    ok = _tom_dias(m1, T)
    return _noite_long(m1, lambda td, dc: td in ok)


def _ibs_noite(m1, cond):
    T = tempo(m1)
    G = _cash_dias(m1, T)
    ibs = ((G["c"] - G["l"]) / (G["h"] - G["l"]).replace(0, np.nan)).to_dict()
    reg = _regime_dias(m1, T)
    return _noite_long(m1, lambda td, dc: dc in reg and np.isfinite(ibs.get(dc, np.nan)) and cond(ibs[dc]))


def ibs_noite(m1):
    return _ibs_noite(m1, lambda x: x < 0.2)


def fecho_forte_noite(m1):
    return _ibs_noite(m1, lambda x: x > 0.8)


def dia_pos_queda(m1):
    T = tempo(m1)
    a = _atr_d(m1, T)
    c16 = _c16(m1, T)
    p930 = _primeiro(T["mins"], T["dia"], 570)
    atr_d = {d: a[i] for d, i in p930.items()}
    queda = (c16.shift(1) - c16.shift(2))          # para o dia d: fecho de ontem - fecho de anteontem
    up = (c16 > c16.rolling(200).mean()).shift(1)  # regime de ontem
    ok = {d for d in c16.index if np.isfinite(queda.get(d, np.nan)) and bool(up.get(d, False) == True)
          and np.isfinite(atr_d.get(d, np.nan)) and queda[d] <= -0.5 * atr_d[d]}
    return _pf_cash_long(m1, ok)


def noite_recuo(m1):
    """#766: regime de alta; noite 18:00-8:00: 1.o fecho de 5m >= 0.15 ATR abaixo da abertura das 18:00 -> long na abertura seguinte;
    TP = abertura das 18:00; stop min(0.25 ATR, 100); sai 9:25; 1 por noite."""
    T, o, h, l, c = _base(m1)
    mins, tday, dia = T["mins"], T["tday"], T["dia"]
    a = _atr_d(m1, T)
    lim = PROP_MAX * _esc(m1)
    f = _fim_tday(T, 565)
    reg = _regime_dias(m1, T)
    cash = np.array(sorted(_primeiro(mins, dia, 570)))
    out, feito, ref = [], set(), {}
    n = len(c)
    for k in np.nonzero((mins >= 1080) | (mins < 480))[0]:
        td = tday[k]
        if mins[k] == 1080:
            ref[td] = o[k]
        if td in feito or td not in ref or (mins[k] + 1) % 5 or k + 1 >= n or tday[k + 1] != td or not np.isfinite(a[k]):
            continue
        if c[k] <= ref[td] - 0.15 * a[k]:
            feito.add(td)
            p = np.searchsorted(cash, dia[k] if mins[k] >= 1080 else dia[k] - 1, side="right") - 1
            if p < 0 or cash[p] not in reg:
                continue
            e = o[k + 1]
            if ref[td] - e <= 0:
                continue
            out.append((k + 1, 1, e, e - min(0.25 * a[k], lim), ref[td], f[k + 1]))
    return out


def opex_semana(m1):
    T = tempo(m1)
    ds = sorted(_primeiro(T["mins"], T["dia"], 570))
    x = ds[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    dt = pd.to_datetime(ds, unit=unid)
    prim = dt.to_period("M").to_timestamp()
    sexta3 = prim + pd.to_timedelta((4 - prim.dayofweek) % 7 + 14, unit="D")
    seg = sexta3 - pd.Timedelta(days=4)
    up = _reg_ontem_set(m1, T)
    ok = {d for d, t, a_, b_ in zip(ds, dt, seg, sexta3) if a_ <= t <= b_ and d in up}
    return _pf_cash_long(m1, ok)


IDEIAS.update({"smt-globex": smt_globex, "rg-es-confirma": rg_es_confirma, "tom-dia": tom_dia, "tom-noite": tom_noite,
               "ibs-noite": ibs_noite, "dia-pos-queda": dia_pos_queda, "noite-recuo": noite_recuo,
               "fecho-forte-noite": fecho_forte_noite, "opex-semana": opex_semana})


# ---------------------------------------------------------------- #770 #761 com TP no DOL (pedido do Antonio, 2026-12-07)
def rg_es_dol(m1):
    """Sinais da #761; TP = DOL mais proximo no sentido a >= 1R (long: PDH/PWH; short: PDL/PWL); sem DOL a >= 1R nao ha trade."""
    T = tempo(m1)
    pdh, pdl, pwh, pwl = _niveis_dol(m1, T)
    out = []
    for (i, lado, e, st, al, j) in rg_es_confirma(m1):
        r = abs(e - st)
        cand = [x for x in ((pdh[i], pwh[i]) if lado == 1 else (pdl[i], pwl[i])) if np.isfinite(x) and lado * (x - e) >= r]
        if cand:
            out.append((i, lado, e, st, min(cand) if lado == 1 else max(cand), j))
    return out


IDEIAS["rg-es-dol"] = rg_es_dol


# ---------------------------------------------------------------- #771-#774 TP com sentido para a #761 (pedido do Antonio, 2026-12-07)
def rg_es_mm(m1):
    """#771: TP = nivel Globex rompido +- tamanho do range da noite (measured move); salta se < 1R."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    out = []
    for (i, lado, e, st, al, j) in rg_es_confirma(m1):
        rg = gh[i] - gl[i]
        tp = gh[i] + rg if lado == 1 else gl[i] - rg
        if np.isfinite(tp) and lado * (tp - e) >= abs(e - st):
            out.append((i, lado, e, st, tp, j))
    return out


def _dol3(m1, T):
    """Por vela: listas de niveis por cima (long) e por baixo (short): cash de ontem, maximo/minimo dos ultimos 3 dias cash,
    semana passada e mes passado (so dias ja fechados)."""
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    D = pd.DataFrame({"h": m1["high"].to_numpy()[cash], "l": m1["low"].to_numpy()[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    x = D.index[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    dt = pd.to_datetime(D.index, unit=unid)
    h3, l3 = D["h"].rolling(3).max().shift(1), D["l"].rolling(3).min().shift(1)
    mes = dt.to_period("M")
    M = pd.DataFrame({"h": D["h"].to_numpy(), "l": D["l"].to_numpy(), "m": mes}).groupby("m").agg(h=("h", "max"), l=("l", "min"))
    pmh = pd.Series(mes).map(M["h"].shift(1)).to_numpy()
    pml = pd.Series(mes).map(M["l"].shift(1)).to_numpy()
    DD = pd.DataFrame({"h3": h3.to_numpy(), "l3": l3.to_numpy(), "pmh": pmh, "pml": pml}, index=D.index)
    pdh, pdl, pwh, pwl = _niveis_dol(m1, T)
    s = pd.Series(dia)
    up = np.vstack([pdh, s.map(DD["h3"]).to_numpy(), pwh, s.map(DD["pmh"]).to_numpy()])
    dn = np.vstack([pdl, s.map(DD["l3"]).to_numpy(), pwl, s.map(DD["pml"]).to_numpy()])
    return up, dn


def _com_dol3(m1, base):
    T = tempo(m1)
    up, dn = _dol3(m1, T)
    out = []
    for (i, lado, e, st, al, j) in base:
        r = abs(e - st)
        niv = up[:, i] if lado == 1 else dn[:, i]
        cand = [x for x in niv if np.isfinite(x) and lado * (x - e) >= r]
        if cand:
            out.append((i, lado, e, st, (min(cand) if lado == 1 else max(cand)), j))
    return out


def rg_es_dol3(m1):
    return _com_dol3(m1, rg_es_confirma(m1))


def rg_es_dol3_meia(m1):
    """#773: metade no DOL (7.o campo = saida parcial; stop do resto na entrada), resto TP 5R."""
    return [(i, lado, e, st, e + lado * 5.0 * abs(e - st), j, dol) for (i, lado, e, st, dol, j) in rg_es_dol3(m1)]


def rg_dol3_meia(m1):
    """#774: #773 sem o filtro do ES (rutura Globex com stop <= 100 pts)."""
    lim = PROP_MAX * _esc(m1)
    base = [s for s in IDEIAS["rg2l-alvo5"](m1) if abs(s[2] - s[3]) <= lim]
    return [(i, lado, e, st, e + lado * 5.0 * abs(e - st), j, dol) for (i, lado, e, st, dol, j) in _com_dol3(m1, base)]


IDEIAS.update({"rg-es-mm": rg_es_mm, "rg-es-dol3": rg_es_dol3, "rg-es-dol3-meia": rg_es_dol3_meia, "rg-dol3-meia": rg_dol3_meia})


# ---------------------------------------------------------------- #775-#776 carteira prop rapida (pedido do Antonio, 2026-12-07)
def _p100(nome):
    def f(m1):
        lim = PROP_MAX * _esc(m1)
        return [s for s in IDEIAS[nome](m1) if abs(s[2] - s[3]) <= lim]
    return f


def _p100_dol(nome):
    def f(m1):
        base = _p100(nome)(m1)
        return [(i, lado, e, st, e + lado * 5.0 * abs(e - st), j, dol) for (i, lado, e, st, dol, j) in _com_dol3(m1, base)]
    return f


for _n in ("rompe-manha-2l-tp5", "eventos-reacao-tp5", "rg2l-retoma-tp5"):
    IDEIAS[_n + "-p100"] = _p100(_n)
    IDEIAS[_n + "-p100-dol"] = _p100_dol(_n)


# ---------------------------------------------------------------- #778-#780 #776 com win rate >= 60% (pedido do Antonio, 2026-12-07)
_PERNAS776 = ("rg-dol3-meia", "rompe-manha-2l-tp5-p100-dol", "eventos-reacao-tp5-p100-dol", "rg2l-retoma-tp5-p100-dol")


def _meio05(nome, final, gap=False):
    """Metade a +0.5R (stop do resto na entrada); TP do resto = DOL ('dol') ou 5R ('5r'). gap: so a favor do gap das 9:30."""
    def f(m1):
        sin = IDEIAS[nome](m1)
        if gap:
            T, o, h, l, c = _base(m1)
            c16 = _c16(m1, T)
            ontem = pd.Series(T["dia"]).map(c16.shift(1)).to_numpy()
            p930 = _primeiro(T["mins"], T["dia"], 570)
            o930 = {d: o[i] for d, i in p930.items()}
            sin = [s for s in sin if np.isfinite(ontem[s[0]]) and T["dia"][s[0]] in o930
                   and s[1] * (o930[T["dia"][s[0]]] - ontem[s[0]]) > 0]
        out = []
        for (i, lado, e, st, al5, j, dol) in sin:
            r = abs(e - st)
            out.append((i, lado, e, st, dol if final == "dol" else al5, j, e + lado * 0.5 * r))
        return out
    return f


for _n in _PERNAS776:
    IDEIAS[_n + "-m05dol"] = _meio05(_n, "dol")
    IDEIAS[_n + "-m055r"] = _meio05(_n, "5r")
    IDEIAS[_n + "-m05dol-gap"] = _meio05(_n, "dol", gap=True)


# ---------------------------------------------------------------- #781-#784 win rate alto com lucro (pedido do Antonio, 2026-12-07)
def _dol3_alvo(up, dn, i, lado, e, r, min_r=1.0):
    niv = up[:, i] if lado == 1 else dn[:, i]
    cand = [x for x in niv if np.isfinite(x) and lado * (x - e) >= min_r * r]
    return (min(cand) if lado == 1 else max(cand)) if cand else np.nan


def capitulacao_reg(m1):
    """#781: regime de alta; queda >= 0.5 ATR desde o maximo da sessao em <= 60 min; vela de 5m fecha acima do maximo da vela de 5m
    anterior -> long; stop no minimo da queda -1 tick (<= 100 pts); TP = metade da queda. 1 por dia, 9:45-15:00."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    up = _reg_ontem_set(m1, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito = [], set()
    sh = shk = lo = lok = None
    d0 = None
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 900))[0]:
        d = dia[k]
        if d != d0:
            d0, sh, shk, lo, lok = d, h[k], k, l[k], k
        if h[k] > sh:
            sh, shk, lo, lok = h[k], k, l[k], k
        elif l[k] < lo:
            lo, lok = l[k], k
        if d in feito or d not in up or mins[k] < 585 or (mins[k] + 1) % 5 or k < 9 or k + 1 >= n or not np.isfinite(a[k]):
            continue
        queda = sh - lo
        if queda < 0.5 * a[k] or lok - shk > 60 or lok < shk:
            continue
        if c[k] > h[k - 9:k - 4].max() and c[k] < sh:
            feito.add(d)
            e = o[k + 1]; st = lo - 0.25; tp = lo + 0.5 * queda
            if 0 < e - st <= lim and tp > e:
                out.append((k + 1, 1, e, st, tp, f[k + 1]))
    return out


def rg_reteste_dol(m1):
    """#782: 1.o fecho de 5m fora do range Globex (9:30-11:00) -> limite no nivel rompido ate as 12:00; stop no extremo do dia
    no momento do toque (<= 100 pts); TP no DOL por tomar a >= 1R (#772); sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    up, dn = _dol3(m1, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, est = [], set(), {}
    hi, lo = {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 720))[0]:
        d = dia[k]
        hi[d] = max(hi.get(d, -1e18), h[k]); lo[d] = min(lo.get(d, 1e18), l[k])
        if d in feito:
            continue
        if d in est:   # a espera do reteste (a partir da vela seguinte ao sinal)
            lado, niv, k0 = est[d]
            if k <= k0:
                continue
            toca = (lado == 1 and l[k] <= niv) or (lado == -1 and h[k] >= niv)
            if toca:
                feito.add(d)
                e = o[k] if lado * (o[k] - niv) < 0 else niv
                st = (lo[d] - 0.25) if lado == 1 else (hi[d] + 0.25)
                r = lado * (e - st)
                if 0 < r <= lim:   # se a vela do toque tambem bate o stop, o motor fecha-a ai (sem olhar para o futuro)
                    tp = _dol3_alvo(up, dn, k, lado, e, r)
                    if np.isfinite(tp):
                        out.append((k, lado, e, st, tp, f[k]))
            continue
        if mins[k] >= 660 or (mins[k] + 1) % 5 or not np.isfinite(gh[k]) or k + 1 >= n:
            continue
        if c[k] > gh[k]:
            est[d] = (1, gh[k], k)
        elif c[k] < gl[k]:
            est[d] = (-1, gl[k], k)
    return out


def falsa_rutura_meio(m1):
    """#783: 1.o fecho de 5m fora do range Globex (9:30-11:00) e, nos 30 min seguintes, fecho de 5m de volta para dentro -> contra;
    stop no extremo da rutura +-1 tick (<= 100 pts); TP = meio do range da noite (salta se < 0.5R); sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, est = [], set(), {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 690))[0]:
        d = dia[k]
        if d in feito or (mins[k] + 1) % 5 or not np.isfinite(gh[k]) or k + 1 >= n:
            if d in est:
                lado, k0, ext = est[d]
                est[d] = (lado, k0, max(ext, h[k]) if lado == 1 else min(ext, l[k]))
            continue
        if d in est:
            lado, k0, ext = est[d]
            ext = max(ext, h[k]) if lado == 1 else min(ext, l[k])
            est[d] = (lado, k0, ext)
            if k - k0 > 30:
                feito.add(d); continue
            if (lado == 1 and c[k] < gh[k]) or (lado == -1 and c[k] > gl[k]):
                feito.add(d)
                e = o[k + 1]; st = ext + 0.25 if lado == 1 else ext - 0.25; tp = (gh[k] + gl[k]) / 2
                r = abs(st - e)
                if 0 < r <= lim and -lado * (tp - e) >= 0.5 * r:
                    out.append((k + 1, -lado, e, st, tp, f[k + 1]))
            continue
        if mins[k] >= 660:
            continue
        if c[k] > gh[k]:
            est[d] = (1, k, h[k - 4:k + 1].max())
        elif c[k] < gl[k]:
            est[d] = (-1, k, l[k - 4:k + 1].min())
    return out


def es_lidera(m1):
    """#784: 9:30-11:00, o outro mercado fecha (1m) fora do seu range da noite e este ainda nao fechou (5m) fora do seu -> entra
    nesse sentido; stop no extremo do dia (<= 100 pts); TP no DOL por tomar a >= 1R; 1 por dia; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    X = _outro(m1)
    xc = X["close"].to_numpy()
    xgh, xgl = _globex(X, T)
    up, dn = _dol3(m1, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, hi, lo = [], set(), {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        hi[d] = max(hi.get(d, -1e18), h[k]); lo[d] = min(lo.get(d, 1e18), l[k])
        if d in feito or k + 1 >= n or not (np.isfinite(gh[k]) and np.isfinite(xgh[k]) and np.isfinite(xc[k])):
            continue
        if (mins[k] + 1) % 5 == 0 and (c[k] > gh[k] or c[k] < gl[k]):
            feito.add(d); continue   # este mercado ja rompeu: nao ha antecipacao
        lado = 1 if xc[k] > xgh[k] else -1 if xc[k] < xgl[k] else 0
        if not lado:
            continue
        feito.add(d)
        e = o[k + 1]; st = (lo[d] - 0.25) if lado == 1 else (hi[d] + 0.25); r = lado * (e - st)
        if 0 < r <= lim:
            tp = _dol3_alvo(up, dn, k + 1, lado, e, r)
            if np.isfinite(tp):
                out.append((k + 1, lado, e, st, tp, f[k + 1]))
    return out


IDEIAS.update({"capitulacao-reg": capitulacao_reg, "rg-reteste-dol": rg_reteste_dol, "falsa-rutura-meio": falsa_rutura_meio,
               "es-lidera": es_lidera})


# ---------------------------------------------------------------- #785-#788 familias diferentes (pedido do Antonio, 2026-12-07)
def _barras(m1, regra):
    s = m1[["open", "high", "low", "close", "volume"]].copy()
    s["k"] = np.arange(len(s))
    return s.resample(regra, label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last",
                                                               "volume": "sum", "k": "last"}).dropna()


def squeeze_15m(m1):
    """#785: largura das Bollinger (20,2) de 15m da vela anterior = minimo das ultimas 100 e fecho fora da banda (anterior),
    9:30-14:00 NY -> nesse sentido; stop do outro lado da caixa das 20 velas anteriores (<= 100 pts); TP = altura da caixa."""
    T = tempo(m1)
    o = m1["open"].to_numpy()
    b = _barras(m1, "15min")
    mu = b["close"].rolling(20).mean(); sd = b["close"].rolling(20).std()
    w = 4 * sd / mu
    sq = (w <= w.rolling(100).min()).shift(1).fillna(False).to_numpy()
    upr, lwr = (mu + 2 * sd).shift(1).to_numpy(), (mu - 2 * sd).shift(1).to_numpy()
    bh, bl = b["high"].rolling(20).max().shift(1).to_numpy(), b["low"].rolling(20).min().shift(1).to_numpy()
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito = [], set()
    n = len(o)
    for t, (cl, kk) in enumerate(zip(b["close"].to_numpy(), b["k"].to_numpy())):
        k = int(kk)
        if k + 1 >= n or not sq[t] or not np.isfinite(upr[t]) or not np.isfinite(bh[t]):
            continue
        k0 = k - 14 if k >= 14 else k
        mm, d = T["mins"][k0], T["dia"][k]
        if mm < 570 or mm >= 840 or d in feito:
            continue
        lado = 1 if cl > upr[t] else -1 if cl < lwr[t] else 0
        if not lado:
            continue
        feito.add(d)
        e = o[k + 1]; caixa = bh[t] - bl[t]
        st = bl[t] - 0.25 if lado == 1 else bh[t] + 0.25
        r = lado * (e - st)
        if 0 < r <= lim and caixa > 0:
            out.append((k + 1, lado, e, st, e + lado * caixa, f[k + 1]))
    return out


def climax_volume(m1):
    """#786: vela de 5m com volume >= 3x a media dessa hora (20 dias antes) e range >= 2x a media das 20 velas anteriores, novo
    minimo (maximo) do dia e fecho no terco de cima (baixo) -> contra; stop atras da vela; TP = VWAP do dia (>= 1R). 9:45-15:00."""
    T = tempo(m1)
    o, h, l, c, v = (m1[x].to_numpy() for x in ("open", "high", "low", "close", "volume"))
    mins, dia = T["mins"], T["dia"]
    b = _barras(m1, "5min")
    kk = b["k"].to_numpy().astype(int)
    k0 = np.maximum(kk - 4, 0)
    tod, dd = mins[k0], dia[kk]
    vb = b["volume"].to_numpy()
    vm = pd.DataFrame({"tod": tod, "d": dd, "v": vb}).groupby("tod")["v"].transform(lambda s: s.rolling(20).mean().shift(1)).to_numpy()
    rg = (b["high"] - b["low"]).to_numpy()
    rm = pd.Series(rg).rolling(20).mean().shift(1).to_numpy()
    # VWAP do dia (velas de 1m desde as 9:30) e minimo/maximo do dia ate a vela anterior
    cash = (mins >= 570) & (mins < 960)
    tp_ = (h + l + c) / 3
    pv = pd.Series(np.where(cash, tp_ * v, 0.0)).groupby(dia).cumsum().to_numpy()
    vv = pd.Series(np.where(cash, v, 0.0)).groupby(dia).cumsum().to_numpy()
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, lo, hi = [], set(), {}, {}
    n = len(o)
    for t in range(len(kk)):
        k, ks = kk[t], k0[t]
        if not (cash[ks] and cash[k]):
            continue
        d = dd[t]
        bh, bl, bc = b["high"].iat[t], b["low"].iat[t], b["close"].iat[t]
        lo_ant, hi_ant = lo.get(d, np.inf), hi.get(d, -np.inf)
        lo[d], hi[d] = min(lo_ant, bl), max(hi_ant, bh)
        if d in feito or tod[t] < 585 or tod[t] >= 900 or k + 1 >= n or not (np.isfinite(vm[t]) and np.isfinite(rm[t])) or vv[k] <= 0:
            continue
        if vb[t] < 3 * vm[t] or rg[t] < 2 * rm[t] or rg[t] <= 0:
            continue
        pos = (bc - bl) / rg[t]
        lado = 1 if (bl < lo_ant and pos >= 2 / 3) else -1 if (bh > hi_ant and pos <= 1 / 3) else 0
        if not lado:
            continue
        feito.add(d)
        e = o[k + 1]; st = bl - 0.25 if lado == 1 else bh + 0.25; r = lado * (e - st)
        vw = pv[k] / vv[k]
        if 0 < r <= lim and lado * (vw - e) >= r:
            out.append((k + 1, lado, e, st, vw, f[k + 1]))
    return out


def nq_es_valor(m1):
    """#787: desvio do retorno desde as 9:30 entre este mercado e o outro (escalado pela volatilidade); |z| >= 2 num fecho de 5m
    10:00-14:00 -> no sentido de fechar o desvio; TP = preco que o fecha com o outro mercado de agora; stop = mesma distancia (<= 100)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    X = _outro(m1)
    xo, xc = X["open"].to_numpy(), X["close"].to_numpy()
    a = _atr_d(m1, T); xa = _atr_d(X, T)
    p930 = _primeiro(mins, dia, 570)
    oN = pd.Series(dia).map({d: o[i] for d, i in p930.items()}).to_numpy()
    oE = pd.Series(dia).map({d: xo[i] for d, i in p930.items()}).to_numpy()
    with np.errstate(all="ignore"):
        beta = (a / c) / (xa / xc)
        rE = np.log(xc / oE)
        s = np.log(c / oN) - beta * rE
    k16 = np.nonzero(mins == 959)[0]
    sd = pd.Series(s[k16], index=dia[k16]).rolling(60).std().shift(1)
    sdd = pd.Series(dia).map(sd).to_numpy()
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito = [], set()
    n = len(c)
    for k in np.nonzero((mins >= 599) & (mins < 840) & ((mins + 1) % 5 == 0))[0]:
        d = dia[k]
        if d in feito or k + 1 >= n or not (np.isfinite(s[k]) and np.isfinite(sdd[k]) and sdd[k] > 0):
            continue
        z = s[k] / (sdd[k] * np.sqrt((mins[k] + 1 - 570) / 390))
        if abs(z) < 2:
            continue
        feito.add(d)
        lado = -1 if z > 0 else 1
        e = o[k + 1]; tp = oN[k] * np.exp(beta[k] * rE[k]); dist = lado * (tp - e)
        if dist < 10 * _esc(m1):
            continue
        out.append((k + 1, lado, e, e - lado * min(dist, lim), tp, f[k + 1]))
    return out


def range_segunda(m1):
    """#788: range cash de segunda; terca a quinta 9:30-15:00, 1.o fecho de 5m fora dele -> nesse sentido; stop no extremo do dia
    (<= 100 pts); TP = nivel +- altura do range de segunda. 1 por semana."""
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    G = _cash_dias(m1, T)
    x = G.index[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    dt = pd.to_datetime(G.index, unit=unid)
    sem = dt.to_period("W-SUN")
    seg = {w: (hh, ll) for w, hh, ll, dw in zip(sem, G["h"], G["l"], dt.dayofweek) if dw == 0}
    semd = dict(zip(G.index, sem))
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, hi, lo = [], set(), {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 900))[0]:
        d = dia[k]
        hi[d] = max(hi.get(d, -1e18), h[k]); lo[d] = min(lo.get(d, 1e18), l[k])
        w = semd.get(d)
        if dow[k] not in (1, 2, 3) or w is None or w in feito or w not in seg or (mins[k] + 1) % 5 or k + 1 >= n:
            continue
        H, L = seg[w]
        lado = 1 if c[k] > H else -1 if c[k] < L else 0
        if not lado:
            continue
        feito.add(w)
        e = o[k + 1]; st = lo[d] - 0.25 if lado == 1 else hi[d] + 0.25; r = lado * (e - st)
        tp = (H + (H - L)) if lado == 1 else (L - (H - L))
        if 0 < r <= lim and lado * (tp - e) > 0:
            out.append((k + 1, lado, e, st, tp, f[k + 1]))
    return out


IDEIAS.update({"squeeze-15m": squeeze_15m, "climax-volume": climax_volume, "nq-es-valor": nq_es_valor, "range-segunda": range_segunda})


# ---------------------------------------------------------------- #789 nq-lidera (pedido do Antonio, 2026-12-07)
def nq_lidera(m1):
    """#789: desvio do #787 com |z| >= 2 e o proprio mercado a andar desde as 9:30 no mesmo sentido -> segue; stop no extremo do dia
    (<= 100 pts); TP no DOL por tomar a >= 1R; 1 por dia; 10:00-14:00; sai 15:55."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    X = _outro(m1)
    xo, xc = X["open"].to_numpy(), X["close"].to_numpy()
    a = _atr_d(m1, T); xa = _atr_d(X, T)
    p930 = _primeiro(mins, dia, 570)
    oN = pd.Series(dia).map({d: o[i] for d, i in p930.items()}).to_numpy()
    oE = pd.Series(dia).map({d: xo[i] for d, i in p930.items()}).to_numpy()
    with np.errstate(all="ignore"):
        beta = (a / c) / (xa / xc)
        rN = np.log(c / oN)
        s = rN - beta * np.log(xc / oE)
    k16 = np.nonzero(mins == 959)[0]
    sdd = pd.Series(dia).map(pd.Series(s[k16], index=dia[k16]).rolling(60).std().shift(1)).to_numpy()
    up, dn = _dol3(m1, T)
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    out, feito, hi, lo = [], set(), {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 840))[0]:
        d = dia[k]
        hi[d] = max(hi.get(d, -1e18), h[k]); lo[d] = min(lo.get(d, 1e18), l[k])
        if mins[k] < 599 or (mins[k] + 1) % 5 or d in feito or k + 1 >= n or not (np.isfinite(s[k]) and np.isfinite(sdd[k]) and sdd[k] > 0):
            continue
        z = s[k] / (sdd[k] * np.sqrt((mins[k] + 1 - 570) / 390))
        if abs(z) < 2 or np.sign(rN[k]) != np.sign(z):
            continue
        feito.add(d)
        lado = 1 if z > 0 else -1
        e = o[k + 1]; st = lo[d] - 0.25 if lado == 1 else hi[d] + 0.25; r = lado * (e - st)
        if 0 < r <= lim:
            tp = _dol3_alvo(up, dn, k + 1, lado, e, r)
            if np.isfinite(tp):
                out.append((k + 1, lado, e, st, tp, f[k + 1]))
    return out


IDEIAS["nq-lidera"] = nq_lidera


# ---------------------------------------------------------------- #791-#794 noite de testes 25-12-2026 (agente 19:03)
def _unid(x):
    return "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"


def _choque25(m1, ini, sair, dias_ok=None, fator=None, max_pts=50.0, tp_r=1.0):
    """Vela de 5m [ini, ini+5) decisiva (corpo >= 50% do range) -> a favor na abertura seguinte; stop no extremo oposto -/+ 1 tick
    (salta se > max_pts, escalado no ES); TP tp_r x R; sai no minuto sair do mesmo dia NY. fator: range da vela >= fator x a media dos
    ranges das 12 velas de 5m anteriores (ini-60 a ini-1). dias_ok: so esses dias (dia NY)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    f = mapa_fim(T, sair)
    lim = max_pts * _esc(m1)
    n = len(c)
    out = []
    for d, k0 in _primeiro(mins, dia, ini).items():
        if dias_ok is not None and d not in dias_ok:
            continue
        k5 = k0 + 5
        if k5 >= n or dia[k5] != d or mins[k0 + 4] != ini + 4 or mins[k5] > ini + 6:
            continue
        hh, ll = h[k0:k5].max(), l[k0:k5].min()
        rg = hh - ll
        corpo = c[k0 + 4] - o[k0]
        if rg <= 0 or abs(corpo) < 0.5 * rg:
            continue
        if fator is not None:
            a0 = max(k0 - 80, 0)
            sel = np.arange(a0, k0)
            sel = sel[(dia[sel] == d) & (mins[sel] >= ini - 60) & (mins[sel] < ini)]
            if len(sel) < 50:
                continue
            blocos = pd.DataFrame({"b": mins[sel] // 5, "h": h[sel], "l": l[sel]}).groupby("b").agg(h=("h", "max"), l=("l", "min"))
            if len(blocos) < 10 or rg < fator * float((blocos["h"] - blocos["l"]).mean()):
                continue
        lado = 1 if corpo > 0 else -1
        e = o[k5]
        st = ll - 0.25 if lado == 1 else hh + 0.25
        r = lado * (e - st)
        if 0 < r <= lim and f[k5] > k5:
            out.append((k5, lado, e, st, e + lado * tp_r * r, f[k5]))
    return out


def ism_10h(m1):
    """#791: dias do ISM (1.o e 3.o dia de bolsa do mes), vela de choque 10:00-10:04; sai 11:00."""
    T = tempo(m1)
    ds = sorted(_primeiro(T["mins"], T["dia"], 570))
    mes = pd.to_datetime(ds, unit=_unid(ds[-1])).to_period("M")
    ok, cont = set(), {}
    for d, m in zip(ds, mes):
        cont[m] = cont.get(m, 0) + 1
        if cont[m] in (1, 3):
            ok.add(d)
    return _choque25(m1, 600, 660, dias_ok=ok)


def choque_830(m1):
    """#792: vela 8:30-8:34 com range >= 2x a media das 12 velas de 5m anteriores e corpo >= 50%; sai 9:25."""
    T = tempo(m1)
    semana = {d for d, i in _primeiro(T["mins"], T["dia"], 510).items() if T["dow"][i] < 5}
    return _choque25(m1, 510, 565, dias_ok=semana, fator=2.0)


def choque_londres(m1):
    """#793: vela 3:00-3:04 NY (abertura europeia) com range >= 2x a media das 12 velas de 5m anteriores e corpo >= 50%; sai 5:00."""
    T = tempo(m1)
    semana = {d for d, i in _primeiro(T["mins"], T["dia"], 180).items() if T["dow"][i] < 5}
    return _choque25(m1, 180, 300, dias_ok=semana, fator=2.0)


def balanco_meio(m1):
    """#794: range 9:30-11:29 < 0.5 ATR; 11:30-14:59 1.o toque no maximo/minimo da manha -> limite no nivel, contra; stop nivel +- 0.1 ATR
    (<= 50 pts); TP = meio do range da manha (>= 1R); sai 15:55; 1 por dia."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    lim = 50.0 * _esc(m1)
    from .intraday import rng_sessao
    manha = rng_sessao(m1, T, 570, 690)
    out = []
    feito = set()
    for k in np.nonzero((mins >= 690) & (mins < 900))[0]:
        d = dia[k]
        if d in feito or d not in manha.index or not np.isfinite(a[k]):
            continue
        H, L = float(manha.at[d, "h"]), float(manha.at[d, "l"])
        if H - L >= 0.5 * a[k]:
            feito.add(d)
            continue
        toca_h, toca_l = h[k] >= H, l[k] <= L
        if not (toca_h or toca_l):
            continue
        feito.add(d)
        if toca_h and toca_l:
            continue
        lado = -1 if toca_h else 1
        e = H if toca_h else L
        if lado * (o[k] - e) < 0:   # abriu para la do nivel: o limite enche na abertura
            e = o[k]
        r = min(0.1 * a[k], 1e9)
        st = (H + r) if lado == -1 else (L - r)
        rr = lado * (e - st)
        tp = (H + L) / 2
        if 0 < rr <= lim and lado * (tp - e) >= rr:
            out.append((k, lado, e, st, tp, f[k]))
    return out


IDEIAS.update({"ism-10h": ism_10h, "choque-830": choque_830, "choque-londres": choque_londres, "balanco-meio": balanco_meio})


# ---------------------------------------------------------------- #795-#797 variantes da #790 (noite de testes 2026-12-25 19:18)
_PERNAS790 = ("rg-dol3-meia", "rompe-manha-2l-tp5-p100-dol", "eventos-reacao-tp5-p100-dol", "rg2l-retoma-tp5-p100-dol",
              "range-segunda")


def _f790_945(nome):
    """#795: salta sinais com entrada antes das 9:45 NY."""
    def f(m1):
        T = tempo(m1)
        return [s for s in IDEIAS[nome](m1) if T["mins"][s[0]] >= 585]
    return f


def _f790_ibs(nome):
    """#796: long so se o IBS cash de ontem >= 0.5; short so se < 0.5 (ontem = ultimo dia cash antes do dia do sinal)."""
    def f(m1):
        T = tempo(m1)
        G = _cash_dias(m1, T)
        rng = (G["h"] - G["l"]).replace(0, np.nan)
        ibs = ((G["c"] - G["l"]) / rng).shift(1)
        ib = pd.Series(T["dia"]).map(ibs).to_numpy()
        out = []
        for s in IDEIAS[nome](m1):
            v = ib[s[0]]
            if np.isfinite(v) and ((s[1] == 1 and v >= 0.5) or (s[1] == -1 and v < 0.5)):
                out.append(s)
        return out
    return f


def _f790_atr(nome, k=0.25):
    """#797: salta sinais cujo stop fica a mais de k x ATR diario de 14 dias da entrada."""
    def f(m1):
        T = tempo(m1)
        a = _atr_d(m1, T)
        return [s for s in IDEIAS[nome](m1) if np.isfinite(a[s[0]]) and abs(s[2] - s[3]) <= k * a[s[0]]]
    return f


for _n in _PERNAS790:
    IDEIAS[_n + "-x945"] = _f790_945(_n)
    IDEIAS[_n + "-xibs"] = _f790_ibs(_n)
    IDEIAS[_n + "-xatr25"] = _f790_atr(_n)
# ---------------------------------------------------------------- #799-#801 (noite de testes 25-12-2026, sessao 19:33)
def _fecho16_saida(m1, entra, sai, max_d=5, stop_atr=0.5):
    """Sinal no fecho das 16:00 (vela 15:59) -> long na abertura da vela das 16:00 desse dia; sai na abertura das 16:00 do 1.o dia
    seguinte com sai(k_dia_entrada, k_dia) verdadeiro, ou no max_d-esimo dia; stop stop_atr x ATR diario; sem alvo.
    entra(k)/sai(k0, k): k = posicao na lista de dias com fecho das 16:00 (so dados ate esse fecho)."""
    T, o, h, l, c = _base(m1)
    a = _atr_d(m1, T)
    p16 = _primeiro(T["mins"], T["dia"], 960)
    c16 = _c16(m1, T)
    ds = [d for d in c16.index if d in p16]
    out = []
    k = 0
    n = len(ds)
    while k < n:
        i = p16[ds[k]]
        if not entra(ds, k) or not np.isfinite(a[i]):
            k += 1
            continue
        fim, kk = None, None
        for j in range(k + 1, min(k + max_d, n - 1) + 1):
            if sai(ds, k, j) or j == k + max_d:
                fim, kk = p16[ds[j]], j
                break
        if fim is None:   # demo: saida ainda nao chegou -> fica aberta
            out.append((i, 1, o[i], o[i] - stop_atr * a[i], NAN, len(o)))
            break
        out.append((i, 1, o[i], o[i] - stop_atr * a[i], NAN, fim))
        k = kk   # 1 de cada vez: o proximo sinal so depois da saida (pode entrar no mesmo fecho da saida)
    return out


def _rsi2(x):
    d = x.diff()
    up = d.clip(lower=0).ewm(alpha=0.5, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=0.5, adjust=False).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def rsi2_16h_sma5_reg(m1):
    """#799: RSI(2) dos fechos das 16:00 < 10 e fecho > media 200 -> long 16:00; sai no 1.o fecho > media 5; max 5 dias; stop 0.5 ATR."""
    T = tempo(m1)
    c16 = _c16(m1, T)
    p16 = _primeiro(T["mins"], T["dia"], 960)
    c16 = c16[[d in p16 for d in c16.index]]
    r2 = _rsi2(c16).to_numpy()
    s200 = c16.rolling(200).mean().to_numpy()
    s5 = c16.rolling(5).mean().to_numpy()
    v = c16.to_numpy()
    return _fecho16_saida(m1, lambda ds, k: r2[k] < 10 and v[k] > s200[k], lambda ds, k0, k: v[k] > s5[k])


def ibs_16h_maxontem(m1):
    """#800: IBS cash (9:30-16:00) < 0.2 -> long 16:00; sai no 1.o fecho das 16:00 acima do maximo cash do dia anterior; max 5 dias."""
    T = tempo(m1)
    from .intraday import rng_sessao
    cash = rng_sessao(m1, T, 570, 960)
    c16 = _c16(m1, T)
    p16 = _primeiro(T["mins"], T["dia"], 960)
    c16 = c16[[d in p16 and d in cash.index for d in c16.index]]
    H = cash["h"].reindex(c16.index).to_numpy()
    L = cash["l"].reindex(c16.index).to_numpy()
    v = c16.to_numpy()
    rg = H - L
    ibs = np.where(rg > 0, (v - L) / np.where(rg > 0, rg, 1), np.nan)
    return _fecho16_saida(m1, lambda ds, k: ibs[k] < 0.2, lambda ds, k0, k: v[k] > H[k - 1])


def ib_meio_reg(m1):
    """#801: regime de alta (ontem); IB 9:30-10:29 com fecho das 10:29 no quarto de cima; 10:30-12:59 1.o toque no meio do IB ->
    long com limite no meio; stop minimo do IB - 1 tick (<= 100 pts); TP maximo do IB; sai 15:55; 1 por dia."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    f = mapa_fim(T, 955)
    lim = PROP_MAX * _esc(m1)
    from .intraday import rng_sessao
    ib = rng_sessao(m1, T, 570, 630)
    c16 = _c16(m1, T)
    up = (c16 > c16.rolling(200).mean()).shift(1)
    reg = set(up.index[up.fillna(False).astype(bool).to_numpy()])
    out, feito = [], set()
    for k in np.nonzero((mins >= 630) & (mins < 780))[0]:
        d = dia[k]
        if d in feito or d not in reg or d not in ib.index:
            continue
        H, L, i1 = float(ib.at[d, "h"]), float(ib.at[d, "l"]), int(ib.at[d, "i1"])
        if mins[i1] != 629 or H <= L or c[i1] < L + 0.75 * (H - L):
            feito.add(d)
            continue
        M = (H + L) / 2
        if l[k] > M:
            continue
        feito.add(d)
        e = min(M, o[k])
        st = L - 0.25
        r = e - st
        if 0 < r <= lim and H - e > 0 and f[k] > k:
            out.append((k, 1, e, st, H, f[k]))
    return out


IDEIAS.update({"rsi2-16h-sma5-reg": rsi2_16h_sma5_reg, "ibs-16h-maxontem": ibs_16h_maxontem, "ib-meio-reg": ib_meio_reg})


# ---------------------------------------------------------------- #803-#804 (noite de testes 25-12-2026, sessao 20:03)
def rg2l_alvo_altura(m1):
    """#803: #473 com TP = nivel rompido +- altura do range Globex (measured move); salta se o TP nao fica alem da entrada."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    out = []
    for (i, lado, e, st, al, fim) in _rompe(m1, gh, gl, lambda d: {1, -1}):
        H, L = gh[i - 1], gl[i - 1]
        alt = H - L
        tp = H + alt if lado == 1 else L - alt
        if alt > 0 and (tp - e) * lado > 0:
            out.append((i, lado, e, st, tp, fim))
    return out


def rg2l_60min_falha(m1):
    """#804: #473; 60 min depois da entrada, se o fecho desse minuto nao esta do lado da trade, sai na abertura seguinte."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    c = m1["close"].to_numpy()
    dia = T["dia"]
    n = len(c)
    out = []
    for (i, lado, e, st, al, fim) in _rompe(m1, gh, gl, lambda d: {1, -1}):
        j = i + 59   # vela do 60.o minuto desde a entrada (abertura da vela i)
        if j + 1 < n and j + 1 < fim and dia[j] == dia[i] and (c[j] - e) * lado <= 0:
            fim = j + 1
        out.append((i, lado, e, st, al, fim))
    return out


IDEIAS.update({"rg2l-alvo-altura": rg2l_alvo_altura, "rg2l-60min-falha": rg2l_60min_falha})


# ---------------------------------------------------------------- #811-#812 (noite de testes 25-12-2026, sessao 20:33)
def rg2l_aceita(m1):
    """#811: #473 com aceitacao: o fecho de 5m seguinte ao 1.o fecho fora do range Globex (antes das 11:00) tem de ficar do mesmo
    lado; entra na abertura seguinte. Se volta para dentro, nao ha trade nesse dia. Stop no extremo desde as 9:30, teto 0.4 ATR."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    f = mapa_fim(T, 955)
    out, feito, lo, hi, pend = [], set(), {}, {}, {}
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if d in feito or (mins[k] + 1) % 5 or k + 1 >= n or not np.isfinite(a[k]):
            continue
        if d in pend:   # 2.o fecho de 5m depois do 1.o fora do range
            lado = pend.pop(d); feito.add(d)
            if lado == 1 and c[k] > gh[k]:
                stop = lo[d] - 0.25
                if o[k + 1] - stop <= 0.4 * a[k]:
                    out.append((k + 1, 1, o[k + 1], stop, NAN, f[k + 1]))
            elif lado == -1 and c[k] < gl[k]:
                stop = hi[d] + 0.25
                if stop - o[k + 1] <= 0.4 * a[k]:
                    out.append((k + 1, -1, o[k + 1], stop, NAN, f[k + 1]))
            continue
        if np.isfinite(gh[k]) and c[k] > gh[k]:
            pend[d] = 1
        elif np.isfinite(gl[k]) and c[k] < gl[k]:
            pend[d] = -1
    return out


def rg2l_alvo_atr(m1):
    """#812: #473 com TP = minimo do dia de negociacao (desde as 18:00) + 1 ATR diario (long) / maximo - 1 ATR (short), com os
    extremos ate a vela do sinal; salta se o TP nao fica alem da entrada."""
    T = tempo(m1)
    gh, gl = _globex(m1, T)
    a = _atr_d(m1, T)
    g = pd.Series(T["tday"])
    lo = pd.Series(m1["low"].to_numpy()).groupby(g).cummin().to_numpy()
    hi = pd.Series(m1["high"].to_numpy()).groupby(g).cummax().to_numpy()
    out = []
    for (i, lado, e, st, al, fim) in _rompe(m1, gh, gl, lambda d: {1, -1}):
        tp = lo[i - 1] + a[i - 1] if lado == 1 else hi[i - 1] - a[i - 1]
        if np.isfinite(tp) and (tp - e) * lado > 0:
            out.append((i, lado, e, st, tp, fim))
    return out


IDEIAS.update({"rg2l-aceita": rg2l_aceita, "rg2l-alvo-atr": rg2l_alvo_atr})


def noite_reg_trava(m1):
    """#815 (2026-12-25): = noite-reg; a +0.5R (+0.25 ATR) o stop passa para entrada + 0.2R."""
    return noite_reg(m1)


noite_reg_trava.be = 0.5
noite_reg_trava.trava = 0.2


def tom_curto_trava(m1):
    """#816 (2026-12-25): = tom-curto; a +1R o stop passa para entrada + 0.5R (trava do #807)."""
    return tom_curto(m1)


tom_curto_trava.be = 1.0
tom_curto_trava.trava = 0.5


def rg2l_tend20(m1):
    """#818 (2026-12-25): = #473 rompe-globex-2l so a favor do momento de 1 mes (fecho 16:00 de ontem vs 20 sessoes antes)."""
    T = tempo(m1)
    c16 = _c16(m1, T)
    mom = (c16.shift(1) - c16.shift(21)).to_dict()   # so fechos ja conhecidos antes das 9:30
    out = []
    for s in rompe_globex_2l(m1):
        v = mom.get(T["dia"][s[0]])
        if v is None or not np.isfinite(v) or v == 0:
            continue
        if (s[1] == 1 and v > 0) or (s[1] == -1 and v < 0):
            out.append(s)
    return out


IDEIAS.update({"noite-reg-trava": noite_reg_trava, "tom-curto-trava": tom_curto_trava, "rg2l-tend20": rg2l_tend20})


# ---------------------------------------------------------------- #820 perna IBS da #474 no motor de 1m, com a trava do #807
def _ibs_cash_sinais(m1):
    """#820 (2026-12-25): IBS da sessao cash 9:30-16:00 no fecho das 15:59 NY < 0.2 -> long na abertura das 16:00; stop 3 ATR(14)
    de 1h (velas de 1h ja fechadas, media simples do true range como sr/swing.atr); sai na abertura das 16:00 do 1.o dia seguinte
    com IBS > 0.7 ou no 5.o dia de bolsa seguinte. So usa dados ate ao fecho das 15:59 do dia do sinal."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    df = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]})
    g = df.groupby("d").agg(h=("h", "max"), l=("l", "min"))
    k59 = np.nonzero(mins == 959)[0]
    p16 = _primeiro(mins, dia, 960)
    # ATR de 1h: velas de 1h (horas UTC; a vela que acaba as 16:00 NY ja fechou no fecho das 15:59)
    b = m1[["high", "low", "close"]].resample("1h", label="left", closed="left").agg({"high": "max", "low": "min", "close": "last"}).dropna()
    tr = pd.concat([b["high"] - b["low"], (b["high"] - b["close"].shift()).abs(), (b["low"] - b["close"].shift()).abs()], axis=1).max(axis=1)
    a1h = tr.rolling(14).mean()
    hora = m1.index[k59].floor("h")
    atr_k = a1h.reindex(hora).to_numpy()
    dias, ibs, atr_d = [], [], []
    for n_, k in enumerate(k59):
        d = dia[k]
        if d not in g.index or d not in p16:
            continue
        rg = g.at[d, "h"] - g.at[d, "l"]
        if not rg > 0:
            continue
        dias.append(d); ibs.append((c[k] - g.at[d, "l"]) / rg); atr_d.append(atr_k[n_])
    out = []
    for q in range(len(dias)):
        if not (ibs[q] < 0.2 and np.isfinite(atr_d[q])):
            continue
        i = p16[dias[q]]
        fim = None
        for r in range(q + 1, min(q + 6, len(dias))):
            if ibs[r] > 0.7 or r == q + 5:
                fim = p16[dias[r]]; break
        if fim is None:
            fim = len(m1)   # ainda aberta no fim dos dados
        out.append((i, 1, o[i], o[i] - 3.0 * atr_d[q], NAN, fim))
    return out


def ibs_cash_trava(m1):
    """#820: perna IBS (#321) no motor de 1m; a +1R o stop passa para entrada + 0.5R (trava do #807)."""
    return _ibs_cash_sinais(m1)


ibs_cash_trava.be = 1.0
ibs_cash_trava.trava = 0.5


def ibs_cash_intra(m1):
    """Controlo do #820: os mesmos sinais sem trava (para comparar com o #321 do motor de swing)."""
    return _ibs_cash_sinais(m1)


IDEIAS.update({"ibs-cash-trava": ibs_cash_trava, "ibs-cash-intra": ibs_cash_intra})

def noite_reg_825(m1):
    """#822 (2026-12-25): = noite-reg; sai na abertura da vela das 8:25 NY do dia da saida (antes dos dados das 8:30)."""
    T = tempo(m1)
    mins, dia = T["mins"], T["dia"]
    p825 = _primeiro(mins, dia, 505)
    out = []
    for (i, lado, e, st, al, j) in noite_reg(m1):
        if j >= len(mins):
            out.append((i, lado, e, st, al, j))
            continue
        k = p825.get(dia[j])
        if k is not None and i < k < j:
            out.append((i, lado, e, st, al, k))
    return out


def rg2l_largo_trava(m1):
    """#823 (2026-12-25): = #478 rg2l-largo; a +1R o stop passa para entrada + 0.5R (trava do #807)."""
    return rg2l_largo(m1)


rg2l_largo_trava.be = 1.0
rg2l_largo_trava.trava = 0.5
IDEIAS.update({"noite-reg-825": noite_reg_825, "rg2l-largo-trava": rg2l_largo_trava})


# ---------------------------------------------------------------- #830 perna IBS com reentrada explicita depois de um stop
def ibs_cash_reentra(m1):
    """#830 (2026-12-25): sinais do #820 (sem trava) + reentrada: se a trade sai no stop e a saida do sinal ainda nao chegou, volta a
    entrar na abertura das 16:00 de cada dia de bolsa seguinte ate essa saida (stop novo 3 ATR de 1h desse fecho). O simulador so
    aceita uma posicao de cada vez, por isso a reentrada so acontece se a anterior ja fechou (no stop). Um dia com sinal novo (IBS < 0.2)
    usa o seu proprio sinal. So dados ate ao fecho das 15:59 de cada dia de entrada."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    cash = (mins >= 570) & (mins < 960)
    df = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]})
    g = df.groupby("d").agg(h=("h", "max"), l=("l", "min"))
    k59 = np.nonzero(mins == 959)[0]
    p16 = _primeiro(mins, dia, 960)
    b = m1[["high", "low", "close"]].resample("1h", label="left", closed="left").agg({"high": "max", "low": "min", "close": "last"}).dropna()
    tr = pd.concat([b["high"] - b["low"], (b["high"] - b["close"].shift()).abs(), (b["low"] - b["close"].shift()).abs()], axis=1).max(axis=1)
    a1h = tr.rolling(14).mean()
    atr_k = a1h.reindex(m1.index[k59].floor("h")).to_numpy()
    dias, ibs, atr_d = [], [], []
    for n_, k in enumerate(k59):
        d = dia[k]
        if d not in g.index or d not in p16:
            continue
        rg = g.at[d, "h"] - g.at[d, "l"]
        if not rg > 0:
            continue
        dias.append(d); ibs.append((c[k] - g.at[d, "l"]) / rg); atr_d.append(atr_k[n_])
    out = []
    for q in range(len(dias)):
        if not (ibs[q] < 0.2 and np.isfinite(atr_d[q])):
            continue
        rfim = None
        for r in range(q + 1, min(q + 6, len(dias))):
            if ibs[r] > 0.7 or r == q + 5:
                rfim = r; break
        fim = p16[dias[rfim]] if rfim is not None else len(m1)
        i = p16[dias[q]]
        out.append((i, 1, o[i], o[i] - 3.0 * atr_d[q], NAN, fim))
        ult = rfim if rfim is not None else len(dias)
        for r in range(q + 1, ult):   # reentradas candidatas (so entram se a posicao anterior ja saiu)
            if ibs[r] < 0.2 or not np.isfinite(atr_d[r]):
                continue   # dia com sinal proprio (ou sem ATR): nao duplica
            i2 = p16[dias[r]]
            out.append((i2, 1, o[i2], o[i2] - 3.0 * atr_d[r], NAN, fim))
    return out


# ---------------------------------------------------------------- #832 vespera de feriado (Lakonishok e Smidt 1988; Ariel 1990)
def _feriados_nyse(ini="2018-01-01", fim="2027-12-31"):
    from pandas.tseries.holiday import (AbstractHolidayCalendar, GoodFriday, Holiday, USLaborDay, USMartinLutherKingJr,
                                        USMemorialDay, USPresidentsDay, USThanksgivingDay, nearest_workday)

    class _NYSE(AbstractHolidayCalendar):
        rules = [Holiday("AnoNovo", month=1, day=1, observance=nearest_workday), USMartinLutherKingJr, USPresidentsDay, GoodFriday,
                 USMemorialDay, Holiday("Juneteenth", month=6, day=19, start_date="2022-01-01", observance=nearest_workday),
                 Holiday("Julho4", month=7, day=4, observance=nearest_workday), USLaborDay, USThanksgivingDay,
                 Holiday("Natal", month=12, day=25, observance=nearest_workday)]
    fer = _NYSE().holidays(ini, fim)
    return set(d for d in fer if not (d.month == 12 and d.day == 31))   # Ano Novo num sabado: a NYSE nao fecha a 31-12


def vespera_feriado(m1):
    """#832 (2026-12-25): long na abertura das 16:00 do dia de bolsa antes da vespera; sai 5 min antes do fecho da vespera (ultimo
    dia de bolsa antes de um feriado da NYSE); stop 0.5 ATR diario. O calendario de feriados e fixo (regras publicas), sem lookahead."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p930, p16 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 960)
    fimv = mapa_fim(T, 955)
    chaves = sorted(p930)
    x = chaves[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    datas = pd.to_datetime(chaves, unit=unid)
    fer = _feriados_nyse()
    bolsa = [(k, d) for k, d in zip(chaves, datas) if d not in fer and d.dayofweek < 5]
    out = []
    for n_ in range(1, len(bolsa)):
        kv, dv = bolsa[n_]
        prox = dv + pd.Timedelta(days=1)
        while prox.dayofweek >= 5:
            prox += pd.Timedelta(days=1)
        if prox not in fer:
            continue
        ka = bolsa[n_ - 1][0]
        if ka not in p16:
            continue
        i = p16[ka]
        j = int(fimv[p930[kv]])
        if np.isfinite(a[i]) and j > i:
            out.append((i, 1, o[i], o[i] - 0.5 * a[i], NAN, j))
    return out


IDEIAS.update({"ibs-cash-reentra": ibs_cash_reentra, "vespera-feriado": vespera_feriado})
def _ibs_cash_dia(m1, T):
    """IBS da sessao cash de cada dia: (fecho das 15:59 - minimo 9:30-15:59) / (maximo - minimo). So dados ate ao fecho das 15:59."""
    mins, dia = T["mins"], T["dia"]
    h, l, c = m1["high"].to_numpy(), m1["low"].to_numpy(), m1["close"].to_numpy()
    cash = (mins >= 570) & (mins < 960)
    g = pd.DataFrame({"h": h[cash], "l": l[cash], "d": dia[cash]}).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    k59 = np.nonzero(mins == 959)[0]
    out = {}
    for k in k59:
        d = dia[k]
        if d in g.index:
            rg = g.at[d, "h"] - g.at[d, "l"]
            if rg > 0:
                out[d] = (c[k] - g.at[d, "l"]) / rg
    return out


def noite_reg_ibs50(m1):
    """#826 (2026-12-25): = noite-reg so nos dias com IBS da sessao cash de hoje < 0.5 (fecho na metade de baixo do dia)."""
    T = tempo(m1)
    ibs = _ibs_cash_dia(m1, T)
    return [s for s in noite_reg(m1) if ibs.get(T["dia"][s[0]], 1.0) < 0.5]


IDEIAS.update({"noite-reg-ibs50": noite_reg_ibs50})


# ---------------------------------------------------------------- #834 VWAP na sessao asiatica (2026-12-25)
def asia_vwap2(m1):
    """#834: VWAP e desvio ponderados pelo volume desde as 18:00 NY (dia de negociacao). Fecho de 1m entre 20:00 e 01:59 NY a
    mais de 2 desvios da VWAP -> contra na abertura da vela seguinte; alvo VWAP do sinal; stop 1.5 x a distancia; sai as 02:55.
    1 trade por lado por noite. So velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, tday = T["mins"], T["tday"]
    v = m1["volume"].to_numpy().astype(float)
    tp = (h + l + c) / 3
    df = pd.DataFrame({"k": tday, "pv": tp * v, "v": v, "p2v": tp * tp * v})
    g = df.groupby("k")
    cpv, cv, cp2 = g["pv"].cumsum().to_numpy(), g["v"].cumsum().to_numpy(), g["p2v"].cumsum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        vw = cpv / cv
        sd = np.sqrt(np.maximum(cp2 / cv - vw * vw, 0))
    ks = np.nonzero((mins >= 175) & (mins < 570))[0]
    fim = {}
    for k in ks:
        fim.setdefault(tday[k], k)
    janela = (mins >= 1200) | (mins < 120)
    out, feito = [], set()
    n = len(c)
    for j in np.nonzero(janela)[0]:
        if j + 1 >= n or tday[j + 1] != tday[j] or not np.isfinite(sd[j]) or sd[j] <= 0:
            continue
        jf = fim.get(tday[j])
        if jf is None or jf <= j + 1:
            continue
        for lado in (1, -1):
            if (tday[j], lado) in feito:
                continue
            if (lado == 1 and c[j] < vw[j] - 2 * sd[j]) or (lado == -1 and c[j] > vw[j] + 2 * sd[j]):
                ent = o[j + 1]
                dist = lado * (vw[j] - ent)
                if dist <= 0:
                    continue
                out.append((j + 1, lado, ent, ent - lado * 1.5 * dist, vw[j], jf))
                feito.add((tday[j], lado))
    return out


# ---------------------------------------------------------------- #835 reversao no fecho de Londres (2026-12-25)
def fecho_londres(m1):
    """#835: mexida 9:30 -> fecho das 11:29 >= 0.5 ATR diario -> contra na abertura das 11:30; stop no extremo da manha;
    alvo no meio da mexida; sai 15:55. So dias de semana e velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia, dow = T["mins"], T["dia"], T["dow"]
    a = _atr_d(m1, T)
    fim = mapa_fim(T, 955)
    p930, p1130 = _primeiro(mins, dia, 570), _primeiro(mins, dia, 690)
    out = []
    for d, i0 in p930.items():
        i1 = p1130.get(d)
        if i1 is None or i1 <= i0 + 1 or dow[i1] >= 5 or not np.isfinite(a[i1]) or a[i1] <= 0:
            continue
        k = i1 - 1
        if mins[k] != 689:
            continue
        mex = c[k] - o[i0]
        if abs(mex) < 0.5 * a[i1]:
            continue
        lado = -1 if mex > 0 else 1
        ent = o[i1]
        stop = h[i0:i1].max() if lado == -1 else l[i0:i1].min()
        alvo = o[i0] + mex / 2
        if lado * (ent - stop) <= 0 or lado * (alvo - ent) <= 0:
            continue
        out.append((i1, lado, ent, stop, alvo, fim[i1]))
    return out


IDEIAS.update({"asia-vwap2": asia_vwap2, "fecho-londres": fecho_londres})


# ---------------------------------------------------------------- #838/#840 (noite de testes 25-12-2026, sessao 23:03)
def rg2l_par_trava(m1):
    """#838 (2026-12-25): = #606 rg2l-par (rutura Globex so com o outro indice a confirmar); a +1R o stop passa para entrada + 0.5R."""
    return rg2l_par(m1)


rg2l_par_trava.be = 1.0
rg2l_par_trava.trava = 0.5


def rebalanco_mes_trava(m1):
    """#840 (2026-12-25): rebalanceamento de fim de mes (Harvey, Mazzoleni e Melone 2025). No fecho das 16:00 do 5.o dia de bolsa
    antes do ultimo dia do mes: mexida do mes (vs fecho das 16:00 do ultimo dia do mes anterior) >= +1 ATR diario -> short na
    abertura das 16:00; <= -1 ATR -> long. Sai na abertura das 16:00 do ultimo dia do mes. Stop 0.5 ATR; trava do #807."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    p16 = _primeiro(mins, dia, 960)
    chaves = sorted(p16)
    if not chaves:
        return []
    x = chaves[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    mes = pd.to_datetime(chaves, unit=unid).to_period("M")
    ultimos = [k for k in range(len(chaves) - 1) if mes[k] != mes[k + 1]]   # indices (em chaves) do ultimo dia de cada mes
    out = []
    for u_ant, u in zip(ultimos[:-1], ultimos[1:]):
        k = u - 5
        if k <= u_ant:
            continue
        i, j, i_ant = p16[chaves[k]], p16[chaves[u]], p16[chaves[u_ant]]
        if i < 1 or i_ant < 1 or mins[i - 1] != 959 or mins[i_ant - 1] != 959 or not np.isfinite(a[i]) or a[i] <= 0:
            continue
        mex = c[i - 1] - c[i_ant - 1]   # fecho das 16:00 (vela das 15:59) desse dia vs o do ultimo dia do mes anterior
        if abs(mex) < a[i]:
            continue
        lado = -1 if mex > 0 else 1
        e = o[i]
        out.append((i, lado, e, e - lado * 0.5 * a[i], NAN, j))
    return out


rebalanco_mes_trava.be = 1.0
rebalanco_mes_trava.trava = 0.5
IDEIAS.update({"rg2l-par-trava": rg2l_par_trava, "rebalanco-mes-trava": rebalanco_mes_trava})


# ---------------------------------------------------------------- #846/#847 (2026-12-25 23:33): filtros de dias na rutura com trava
def rg2l_trava_opex(m1):
    """#846: = #807 rg2l-trava sem trades na 3.a sexta-feira do mes (vencimento mensal de opcoes; pinning, Golez e Jackwerth 2012)."""
    ny = m1.index.tz_convert("America/New_York")
    dom, dow = np.asarray(ny.day), np.asarray(ny.dayofweek)
    return [s for s in rompe_globex_2l(m1) if not (dow[s[0]] == 4 and 15 <= dom[s[0]] <= 21)]


rg2l_trava_opex.be = 1.0
rg2l_trava_opex.trava = 0.5


def rg2l_trava_londres(m1):
    """#847: = #807 rg2l-trava so no sentido da sessao europeia: fecho da vela das 9:29 NY - abertura da vela das 3:00 NY do mesmo dia
    (long se > 0, short se < 0). So usa dados ate as 9:29 (a entrada mais cedo e as 9:35)."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    p3 = _primeiro(mins, dia, 180)
    k929 = np.nonzero(mins == 569)[0]
    f929 = {dia[k]: c[k] for k in k929}
    mex = {d: f929[d] - o[i] for d, i in p3.items() if d in f929}
    out = []
    for s in rompe_globex_2l(m1):
        v = mex.get(dia[s[0]])
        if v is None or not np.isfinite(v) or v == 0:
            continue
        if (s[1] == 1 and v > 0) or (s[1] == -1 and v < 0):
            out.append(s)
    return out


rg2l_trava_londres.be = 1.0
rg2l_trava_londres.trava = 0.5
IDEIAS.update({"rg2l-trava-opex": rg2l_trava_opex, "rg2l-trava-londres": rg2l_trava_londres})

# ---------------------------------------------------------------- #842/#844 saidas da rutura (noite de testes 25-12-2026, 23:18)
def rg2l_trava_cedo(m1):
    """#842: = #473 rompe-globex-2l; a +0.5R o stop passa para entrada + 0.2R (trava do #815)."""
    return rompe_globex_2l(m1)


rg2l_trava_cedo.be = 0.5
rg2l_trava_cedo.trava = 0.2


def rg2l_trava_meiodia(m1):
    """#844: = #807 rg2l-trava; na vela das 12:00 NY, se a trade continua aberta (stop nunca tocado), nunca chegou a +1R (trava
    desligada) e o fecho das 11:59 esta em lucro, sai na abertura das 12:00. So velas ja fechadas ate as 11:59."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    n = len(c)
    out = []
    for (i, lado, e, st, al, fim) in rompe_globex_2l(m1):
        r = abs(e - st)
        j = i
        while j < n and j < fim and dia[j] == dia[i] and mins[j] < 720:
            j += 1
        # j = 1.a vela >= 12:00 do mesmo dia (ou o fim); a decisao usa so as velas [i, j)
        if r <= 0 or j >= n or j >= fim or dia[j] != dia[i] or mins[j] != 720 or j - 1 < i:
            out.append((i, lado, e, st, al, fim))
            continue
        if lado == 1:
            parou = l[i:j].min() <= st
            travou = h[i:j].max() >= e + r
        else:
            parou = h[i:j].max() >= st
            travou = l[i:j].min() <= e - r
        if not parou and not travou and (c[j - 1] - e) * lado > 0:
            fim = j
        out.append((i, lado, e, st, al, fim))
    return out


rg2l_trava_meiodia.be = 1.0
rg2l_trava_meiodia.trava = 0.5
IDEIAS.update({"rg2l-trava-cedo": rg2l_trava_cedo, "rg2l-trava-meiodia": rg2l_trava_meiodia})


# ---------------------------------------------------------------- #851 (noite de testes 26-12-2026, 00:03)
def rg2l_trava_londres_meiodia(m1):
    """#851: = #844 rg2l-trava-meiodia so no sentido da sessao europeia (regra do #847: fecho das 9:29 NY - abertura das 3:00 NY;
    long se > 0, short se < 0). So usa dados ate as 9:29 para o filtro e ate as 11:59 para a saida do meio-dia."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    p3 = _primeiro(mins, dia, 180)
    k929 = np.nonzero(mins == 569)[0]
    f929 = {dia[k]: c[k] for k in k929}
    mex = {d: f929[d] - o[i] for d, i in p3.items() if d in f929}
    out = []
    for s in rg2l_trava_meiodia(m1):
        v = mex.get(dia[s[0]])
        if v is None or not np.isfinite(v) or v == 0:
            continue
        if (s[1] == 1 and v > 0) or (s[1] == -1 and v < 0):
            out.append(s)
    return out


rg2l_trava_londres_meiodia.be = 1.0
rg2l_trava_londres_meiodia.trava = 0.5
IDEIAS.update({"rg2l-trava-londres-meiodia": rg2l_trava_londres_meiodia})


# ---------------------------------------------------------------- #858/#860 volume na rutura (noite de testes 26-12-2026, 00:33)
def _rvol5_sessao(m1, T):
    """Por (dia NY, bloco de 5m): volume do bloco / media do volume do MESMO bloco nos 20 dias anteriores com esse bloco
    (so dias ja passados). Devolve dict {(dia, bloco): rvol}. So 9:30-11:00."""
    mins, dia = T["mins"], T["dia"]
    v = m1["volume"].to_numpy()
    j = (mins >= 570) & (mins < 660)
    df = pd.DataFrame({"d": dia[j], "b": mins[j] // 5, "v": v[j]}).groupby(["b", "d"])["v"].sum().reset_index()
    df = df.sort_values(["b", "d"])
    df["m"] = df.groupby("b")["v"].transform(lambda s: s.shift(1).rolling(20).mean())
    df["r"] = df["v"] / df["m"]
    return {(d, b): r for d, b, r in zip(df["d"], df["b"], df["r"])}


def rg2l_trava_meiodia_rvol(m1):
    """#858: = #844 rg2l-trava-meiodia so se a vela de 5m do sinal (a que fecha fora do range Globex; acaba na vela antes da entrada)
    teve volume >= 1.5x a media da mesma vela de 5m nos 20 dias anteriores."""
    T = tempo(m1)
    mins, dia = T["mins"], T["dia"]
    rv = _rvol5_sessao(m1, T)
    out = []
    for s in rg2l_trava_meiodia(m1):
        k = s[0] - 1   # ultima vela de 1m do bloco de 5m do sinal
        r = rv.get((dia[k], mins[k] // 5))
        if r is not None and np.isfinite(r) and r >= 1.5:
            out.append(s)
    return out


rg2l_trava_meiodia_rvol.be = 1.0
rg2l_trava_meiodia_rvol.trava = 0.5


def rg2l_trava_meiodia_volnoite(m1):
    """#860: = #844 rg2l-trava-meiodia so nos dias de negociacao em que o volume Globex (18:00 -> 9:29 NY) >= a media do volume
    Globex dos 20 dias de negociacao anteriores. O volume da noite fica fechado as 9:29 (antes de qualquer sinal)."""
    T = tempo(m1)
    mins, tday = T["mins"], T["tday"]
    v = m1["volume"].to_numpy()
    g = (mins >= 1080) | (mins < 570)
    G = pd.Series(v[g]).groupby(tday[g]).sum().sort_index()
    ok = G >= G.shift(1).rolling(20).mean()
    bons = set(G.index[ok.to_numpy()])
    out = [s for s in rg2l_trava_meiodia(m1) if tday[s[0]] in bons]
    return out


rg2l_trava_meiodia_volnoite.be = 1.0
rg2l_trava_meiodia_volnoite.trava = 0.5
IDEIAS.update({"rg2l-trava-meiodia-rvol": rg2l_trava_meiodia_rvol, "rg2l-trava-meiodia-volnoite": rg2l_trava_meiodia_volnoite})
# ---------------------------------------------------------------- #854/#855 1.o fecho em lucro depois de falhar o impulso (26-12-2026, 00:18)
def _fpc_depois(sinais, m1, hora, be, trava_r, alvo_fpc=0.2):
    """Para cada sinal (i, lado, e, st, al, fim): na 1.a vela com mins == hora entre i e fim, se a trade continua aberta (stop nunca
    tocado), sem trava (nunca chegou a +be R) e o fecho da vela anterior esta em perda, sai na abertura da vela seguinte ao 1.o
    fecho de 5m (mins % 5 == 4) depois dessa hora com lucro >= alvo_fpc R. So usa velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins = T["mins"]
    n = len(c)
    out = []
    for s in sinais:
        (i, lado, e, st, al, fim) = s[:6]
        r = abs(e - st)
        fim_n = min(int(fim), n)
        hk = np.nonzero(mins[i:fim_n] == hora)[0]
        if r <= 0 or len(hk) == 0:
            out.append(s)
            continue
        j = i + int(hk[0])
        if j - 1 < i:
            out.append(s)
            continue
        if lado == 1:
            parou = l[i:j].min() <= st
            travou = h[i:j].max() >= e + be * r
        else:
            parou = h[i:j].max() >= st
            travou = l[i:j].min() <= e - be * r
        if parou or travou or (c[j - 1] - e) * lado >= 0:
            out.append(s)
            continue
        novo = fim
        for k in range(j, fim_n - 1):
            if mins[k] % 5 == 4 and (c[k] - e) * lado >= alvo_fpc * r:
                novo = k + 1
                break
        out.append((i, lado, e, st, al, novo) + tuple(s[6:]))
    return out


def rg2l_trava_meiodia_fpc(m1):
    """#854: = #844 rg2l-trava-meiodia; se as 12:00 a trade esta aberta, sem trava e em perda, sai no 1.o fecho de 5m com
    lucro >= +0.2R (abertura da vela seguinte)."""
    return _fpc_depois(rg2l_trava_meiodia(m1), m1, 720, 1.0, 0.5)


rg2l_trava_meiodia_fpc.be = 1.0
rg2l_trava_meiodia_fpc.trava = 0.5


def noite_reg_trava_fpc(m1):
    """#855: = #815 noite-reg-trava; se as 3:00 NY a trade esta aberta, sem trava (+0.5R) e em perda, sai no 1.o fecho de 5m
    com lucro >= +0.2R (abertura da vela seguinte); senao segue ate as 9:30."""
    return _fpc_depois(noite_reg(m1), m1, 180, 0.5, 0.2)


noite_reg_trava_fpc.be = 0.5
noite_reg_trava_fpc.trava = 0.2
IDEIAS.update({"rg2l-trava-meiodia-fpc": rg2l_trava_meiodia_fpc, "noite-reg-trava-fpc": noite_reg_trava_fpc})


def noite_reg_trava_fpc_abertura(m1):
    """#866 (2026-12-26): = #855 noite-reg-trava-fpc; se na abertura das 9:30 (saida normal) a trade continua aberta, nunca tocou o
    stop, nunca chegou a +0.5R e o fecho das 9:29 esta em perda, sai na abertura da vela seguinte ao 1.o fecho de 5m entre 9:30 e
    10:59 com lucro >= +0.2R, ou na abertura das 11:00 se nao chegar la. So usa velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    n = len(c)
    out = []
    for s in noite_reg_trava_fpc(m1):
        (i, lado, e, st, al, fim) = s[:6]
        fim = int(fim)
        r = abs(e - st)
        if r <= 0 or fim >= n or fim - 1 <= i or mins[fim] != 570:
            out.append(s)
            continue
        parou = l[i:fim].min() <= st
        travou = h[i:fim].max() >= e + 0.5 * r
        if parou or travou or c[fim - 1] >= e:
            out.append(s)
            continue
        novo = fim
        for k in range(fim, n - 1):
            if dia[k] != dia[fim] or mins[k] >= 660:
                novo = k
                break
            if mins[k] % 5 == 4 and c[k] - e >= 0.2 * r:
                novo = k + 1
                break
        out.append((i, lado, e, st, al, novo) + tuple(s[6:]))
    return out


noite_reg_trava_fpc_abertura.be = 0.5
noite_reg_trava_fpc_abertura.trava = 0.2


def tom_curto_trava_fpc(m1):
    """#867 (2026-12-26): = #816 tom-curto-trava; no fecho das 16:00 do 1.o dia de bolsa depois da entrada, se a trade continua
    aberta, sem trava (+1R) e o fecho das 15:59 esta em perda, sai na abertura da vela seguinte ao 1.o fecho de 5m depois disso
    com lucro >= +0.2R; senao segue igual. So usa velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    n = len(c)
    out = []
    for s in tom_curto_trava(m1):
        (i, lado, e, st, al, fim) = s[:6]
        r = abs(e - st)
        fim_n = min(int(fim), n)
        hk = np.nonzero((mins[i:fim_n] == 960) & (dia[i:fim_n] != dia[i]))[0]
        if r <= 0 or len(hk) == 0:
            out.append(s)
            continue
        j = i + int(hk[0])
        parou = l[i:j].min() <= st
        travou = h[i:j].max() >= e + 1.0 * r
        if parou or travou or c[j - 1] >= e:
            out.append(s)
            continue
        novo = fim
        for k in range(j, fim_n - 1):
            if mins[k] % 5 == 4 and c[k] - e >= 0.2 * r:
                novo = k + 1
                break
        out.append((i, lado, e, st, al, novo) + tuple(s[6:]))
    return out


tom_curto_trava_fpc.be = 1.0
tom_curto_trava_fpc.trava = 0.5
IDEIAS.update({"noite-reg-trava-fpc-abertura": noite_reg_trava_fpc_abertura, "tom-curto-trava-fpc": tom_curto_trava_fpc})


def rg2l_trava_meiodia_fpc_tp2(m1):
    """#872 (2026-12-26): = #854 rg2l-trava-meiodia-fpc com take profit fixo a 2R da entrada (pedido prop: TP obrigatorio, RR 1:2)."""
    out = []
    for s in rg2l_trava_meiodia_fpc(m1):
        (i, lado, e, st, al, fim) = s[:6]
        r = abs(e - st)
        out.append((i, lado, e, st, e + lado * 2.0 * r if r > 0 else al, fim) + tuple(s[6:]))
    return out


rg2l_trava_meiodia_fpc_tp2.be = 1.0
rg2l_trava_meiodia_fpc_tp2.trava = 0.5
IDEIAS.update({"rg2l-trava-meiodia-fpc-tp2": rg2l_trava_meiodia_fpc_tp2})
# ---------------------------------------------------------------- #874 noite em regime de baixa com as saidas da #866 (26-12-2026, 02:03)
def noite_baixa_874(m1):
    """#874: = noite (long 16:00 seg-qui, stop 0.5 ATR diario, sai 9:30) so nos dias com o fecho das 16:00 ABAIXO da media dos 200
    fechos das 16:00 (o contrario do noite-reg)."""
    T = tempo(m1)
    c16 = _c16(m1, T)
    mm = c16.rolling(200).mean()
    ok = set(c16.index[((c16 < mm) & mm.notna()).to_numpy()])
    return [s for s in noite(m1) if T["dia"][s[0]] in ok]


def _fpc_abertura_874(sinais, m1):
    """Mesma regra da #866 aplicada a uma lista de sinais da noite: se na abertura das 9:30 (saida normal) a trade continua aberta,
    nunca tocou o stop, nunca chegou a +0.5R e o fecho das 9:29 esta em perda, sai na abertura da vela seguinte ao 1.o fecho de 5m
    entre 9:30 e 10:59 com lucro >= +0.2R, ou na abertura das 11:00. So usa velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    n = len(c)
    out = []
    for s in sinais:
        (i, lado, e, st, al, fim) = s[:6]
        fim = int(fim)
        r = abs(e - st)
        if r <= 0 or fim >= n or fim - 1 <= i or mins[fim] != 570:
            out.append(s)
            continue
        parou = l[i:fim].min() <= st
        travou = h[i:fim].max() >= e + 0.5 * r
        if parou or travou or c[fim - 1] >= e:
            out.append(s)
            continue
        novo = fim
        for k in range(fim, n - 1):
            if dia[k] != dia[fim] or mins[k] >= 660:
                novo = k
                break
            if mins[k] % 5 == 4 and c[k] - e >= 0.2 * r:
                novo = k + 1
                break
        out.append((i, lado, e, st, al, novo) + tuple(s[6:]))
    return out


def noite_baixa_trava_fpc_abertura(m1):
    """#874 (2026-12-26): = #866 noite-reg-trava-fpc-abertura com o regime ao contrario (NQ abaixo da media de 200 fechos das 16:00)."""
    return _fpc_abertura_874(_fpc_depois(noite_baixa_874(m1), m1, 180, 0.5, 0.2), m1)


noite_baixa_trava_fpc_abertura.be = 0.5
noite_baixa_trava_fpc_abertura.trava = 0.2
IDEIAS.update({"noite-baixa-trava-fpc-abertura": noite_baixa_trava_fpc_abertura})
# ---------------------------------------------------------------- #880/#881 filtros de entrada na base #868 (26-12-2026, 02:33)
def rg2l_trava_meiodia_fpc_sem_fomc(m1):
    """#880 (2026-12-26): = #854 rg2l-trava-meiodia-fpc sem trades nos dias de decisao programada do FOMC (regra do #605)."""
    from .swing_ideas import FOMC_DATES
    T = tempo(m1)
    datas = set(pd.DatetimeIndex(pd.to_datetime(FOMC_DATES)).as_unit(m1.index.unit).asi8)
    return [s for s in rg2l_trava_meiodia_fpc(m1) if T["dia"][s[0]] not in datas]


rg2l_trava_meiodia_fpc_sem_fomc.be = 1.0
rg2l_trava_meiodia_fpc_sem_fomc.trava = 0.5


def noite_reg_trava_fpc_abertura_diaqueda(m1):
    """#881 (2026-12-26): = #866 noite-reg-trava-fpc-abertura so nos dias em que a sessao cash fechou em queda (fecho da vela das
    15:59 abaixo da abertura da vela das 9:30 desse dia). A entrada e na abertura das 16:00: as duas velas ja fecharam."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    k930 = np.nonzero(mins == 570)[0]
    k1559 = np.nonzero(mins == 959)[0]
    ab = dict(zip(dia[k930], o[k930]))
    fe = dict(zip(dia[k1559], c[k1559]))
    ok = {d for d, v in fe.items() if d in ab and v < ab[d]}
    return [s for s in noite_reg_trava_fpc_abertura(m1) if dia[s[0]] in ok]


noite_reg_trava_fpc_abertura_diaqueda.be = 0.5
noite_reg_trava_fpc_abertura_diaqueda.trava = 0.2
IDEIAS.update({"rg2l-trava-meiodia-fpc-sem-fomc": rg2l_trava_meiodia_fpc_sem_fomc,
               "noite-reg-trava-fpc-abertura-diaqueda": noite_reg_trava_fpc_abertura_diaqueda})


# ---------------- NQ 2026-12-26 sessao 02:18 (agente, registada em IDEAS.md antes de correr): #876 ----------------

def _filtro_outro_globex(m1, sinais):
    """Regra do #761: mantem so os sinais em que o outro mercado (ES para o NQ) ja fechou (1m) para la do SEU maximo (long) /
    minimo (short) da sessao Globex desse dia, desde as 9:30 ate a vela antes da entrada. So velas ja fechadas."""
    T = tempo(m1)
    X = _outro(m1)
    xc = X["close"].to_numpy()
    xgh, xgl = _globex(X, T)
    mins, dia = T["mins"], T["dia"]
    out = []
    for (i, lado, e, st, al, j) in sinais:
        k0 = i - 1
        while k0 > 0 and dia[k0 - 1] == dia[i] and mins[k0 - 1] >= 570:
            k0 -= 1
        seg = slice(k0, i)
        if i - k0 <= 0:
            continue
        if lado == 1 and np.nanmax(xc[seg] - xgh[seg]) > 0:
            out.append((i, lado, e, st, al, j))
        elif lado == -1 and np.nanmin(xc[seg] - xgl[seg]) < 0:
            out.append((i, lado, e, st, al, j))
    return out


def rg2l_trava_meiodia_fpc_es(m1):
    """#876 (2026-12-26): = #854 rg2l-trava-meiodia-fpc so quando o ES ja fechou para la do seu nivel Globex no mesmo sentido."""
    return _filtro_outro_globex(m1, rg2l_trava_meiodia_fpc(m1))


rg2l_trava_meiodia_fpc_es.be = 1.0
rg2l_trava_meiodia_fpc_es.trava = 0.5
IDEIAS.update({"rg2l-trava-meiodia-fpc-es": rg2l_trava_meiodia_fpc_es})


# ---------------- NQ 2026-12-26 sessao 03:03 (agente, registada em IDEAS.md antes de correr): #884/#886 ----------------

def _dias_reg_outro_884(m1):
    """Dias em que o OUTRO mercado (ES para o NQ) fechou as 16:00 acima da media dos seus 200 fechos das 16:00 (incluido o do dia,
    ja conhecido na entrada das 16:00; a mesma regra do noite-reg)."""
    T = tempo(m1)
    X = _outro(m1)
    c16 = _c16(X, T)
    mm = c16.rolling(200).mean()
    return set(c16.index[((c16 > mm) & mm.notna()).to_numpy()])


def noite_reg_trava_fpc_abertura_esreg(m1):
    """#884 (2026-12-26): = #866 noite-reg-trava-fpc-abertura so quando o ES tambem esta em regime de alta (fecho das 16:00 acima da
    media de 200 fechos das 16:00)."""
    ok = _dias_reg_outro_884(m1)
    T = tempo(m1)
    return [s for s in noite_reg_trava_fpc_abertura(m1) if T["dia"][s[0]] in ok]


noite_reg_trava_fpc_abertura_esreg.be = 0.5
noite_reg_trava_fpc_abertura_esreg.trava = 0.2


def noite_esreg_trava_fpc_abertura(m1):
    """#886 (2026-12-26): = #866 com o regime medido no ES em vez do NQ (noite long 16:00 seg-qui, stop 0.5 ATR diario, sai 9:30,
    trava, saidas fpc das 3:00 e da abertura iguais)."""
    ok = _dias_reg_outro_884(m1)
    T = tempo(m1)
    base = [s for s in noite(m1) if T["dia"][s[0]] in ok]
    return _fpc_abertura_874(_fpc_depois(base, m1, 180, 0.5, 0.2), m1)


noite_esreg_trava_fpc_abertura.be = 0.5
noite_esreg_trava_fpc_abertura.trava = 0.2
IDEIAS.update({"noite-reg-trava-fpc-abertura-esreg": noite_reg_trava_fpc_abertura_esreg,
               "noite-esreg-trava-fpc-abertura": noite_esreg_trava_fpc_abertura})


# ---------------- NQ 2026-12-26 sessao 03:18 (agente, registada em IDEAS.md antes de correr): #888 ----------------

def _meiodia_generico_888(sinais, m1, be=1.0):
    """Regra do #844 para qualquer lista de sinais: na vela das 12:00 NY, se a trade continua aberta (stop nunca tocado), nunca
    chegou a +be R e o fecho das 11:59 esta em lucro, sai na abertura das 12:00. So velas ja fechadas ate as 11:59."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    n = len(c)
    out = []
    for (i, lado, e, st, al, fim) in sinais:
        r = abs(e - st)
        j = i
        while j < n and j < fim and dia[j] == dia[i] and mins[j] < 720:
            j += 1
        if r <= 0 or j >= n or j >= fim or dia[j] != dia[i] or mins[j] != 720 or j - 1 < i:
            out.append((i, lado, e, st, al, fim))
            continue
        if lado == 1:
            parou = l[i:j].min() <= st
            travou = h[i:j].max() >= e + be * r
        else:
            parou = h[i:j].max() >= st
            travou = l[i:j].min() <= e - be * r
        if not parou and not travou and (c[j - 1] - e) * lado > 0:
            fim = j
        out.append((i, lado, e, st, al, fim))
    return out


def _es_lidera_sinais_888(m1, teto=0.4, sair=955):
    """#888: 9:30-11:00, 1.o fecho de 5m em que o outro mercado (ES) fecha para la do SEU nivel Globex enquanto o NQ ainda nao teve
    nenhum fecho de 5m para la do seu (no mesmo sentido) e continua dentro -> entra no NQ na abertura seguinte nesse sentido.
    Stop no extremo do NQ desde as 9:30 +-1 tick; salta se o risco > teto x ATR diario. 1 por dia. So velas ja fechadas."""
    T, o, h, l, c = _base(m1)
    mins, dia = T["mins"], T["dia"]
    a = _atr_d(m1, T)
    f = mapa_fim(T, sair)
    gh, gl = _globex(m1, T)
    X = _outro(m1)
    xc = X["close"].to_numpy()
    xgh, xgl = _globex(X, T)
    out, feito, lo, hi, nq_cima, nq_baixo = [], set(), {}, {}, set(), set()
    n = len(c)
    for k in np.nonzero((mins >= 570) & (mins < 660))[0]:
        d = dia[k]
        lo[d] = min(lo.get(d, 1e18), l[k]); hi[d] = max(hi.get(d, -1e18), h[k])
        if (mins[k] + 1) % 5:
            continue
        # estado do NQ ate esta vela (inclusive)
        nq_ja_cima = d in nq_cima or (np.isfinite(gh[k]) and c[k] > gh[k])
        nq_ja_baixo = d in nq_baixo or (np.isfinite(gl[k]) and c[k] < gl[k])
        if d not in feito and k + 1 < n and np.isfinite(a[k]):
            if not nq_ja_cima and np.isfinite(xgh[k]) and np.isfinite(xc[k]) and xc[k] > xgh[k]:
                feito.add(d); stop = lo[d] - 0.25
                if 0 < o[k + 1] - stop <= teto * a[k]:
                    out.append((k + 1, 1, o[k + 1], stop, NAN, f[k + 1]))
            elif not nq_ja_baixo and np.isfinite(xgl[k]) and np.isfinite(xc[k]) and xc[k] < xgl[k]:
                feito.add(d); stop = hi[d] + 0.25
                if 0 < stop - o[k + 1] <= teto * a[k]:
                    out.append((k + 1, -1, o[k + 1], stop, NAN, f[k + 1]))
        if nq_ja_cima:
            nq_cima.add(d)
        if nq_ja_baixo:
            nq_baixo.add(d)
    return out


def rg_es_lidera(m1):
    """#888 (2026-12-26): o ES rompe o seu nivel Globex primeiro e o NQ ainda nao -> entra no NQ; saidas do #854."""
    return _fpc_depois(_meiodia_generico_888(_es_lidera_sinais_888(m1), m1, 1.0), m1, 720, 1.0, 0.5)


rg_es_lidera.be = 1.0
rg_es_lidera.trava = 0.5
IDEIAS.update({"rg-es-lidera": rg_es_lidera})


# ---------------- NQ 2026-12-26 sessao 03:33 (agente, registada em IDEAS.md antes de correr): #890/#891 ----------------

def _rg2l_es_50_890(m1, tp_r):
    """Sinais do #473 rompe-globex-2l confirmados pelo ES (regra do #876) e com stop <= 50 pts (escala do ES 0.28); TP fixo tp_r R,
    stop fixo, sai 15:55."""
    lim = 50.0 * _esc(m1)
    out = []
    for (i, lado, e, st, al, j) in _filtro_outro_globex(m1, rompe_globex_2l(m1)):
        r = abs(e - st)
        if r <= 0 or r > lim:
            continue
        out.append((i, lado, e, st, e + lado * tp_r * r, j))
    return out


def rg2l_es_50_tp15(m1):
    """#890 (2026-12-26): rutura Globex confirmada pelo ES, stop <= 50 pts, TP 1.5R."""
    return _rg2l_es_50_890(m1, 1.5)


def rg2l_es_50_tp1(m1):
    """#891 (2026-12-26): = #890 com TP 1R."""
    return _rg2l_es_50_890(m1, 1.0)


IDEIAS.update({"rg2l-es-50-tp15": rg2l_es_50_tp15, "rg2l-es-50-tp1": rg2l_es_50_tp1})


def rompe_tarde_2l_es(m1):
    """#892 (2026-12-26): = #513 rompe-tarde-2l so quando o ES ja fechou (1m) para la do SEU range 9:30-14:30 no mesmo sentido desde
    as 14:30 ate a vela antes da entrada. So velas ja fechadas."""
    T = tempo(m1)
    X = _outro(m1)
    xc = X["close"].to_numpy()
    xh = _max_janela(X, T, 570, 870, 870)
    xl = _min_janela(X, T, 570, 870, 870)
    mins, dia = T["mins"], T["dia"]
    out = []
    for (i, lado, e, st, al, j) in rompe_tarde_2l(m1):
        k0 = i - 1
        while k0 > 0 and dia[k0 - 1] == dia[i] and mins[k0 - 1] >= 870:
            k0 -= 1
        if i - k0 <= 0:
            continue
        seg = slice(k0, i)
        if lado == 1 and np.nanmax(xc[seg] - xh[seg]) > 0:
            out.append((i, lado, e, st, al, j))
        elif lado == -1 and np.nanmin(xc[seg] - xl[seg]) < 0:
            out.append((i, lado, e, st, al, j))
    return out


IDEIAS.update({"rompe-tarde-2l-es": rompe_tarde_2l_es})


def _rg_es_tp100_896(m1):
    """Sinais e stop da #761 (rg-es-confirma); TP = 100 pts da entrada (escala do outro mercado), nunca mais de 2R; stop fixo; 15:55."""
    alvo = 100.0 * _esc(m1)
    out = []
    for (i, lado, e, st, al, j) in rg_es_confirma(m1):
        r = abs(e - st)
        if r <= 0:
            continue
        d = min(alvo, 2.0 * r)
        out.append((i, lado, e, st, e + lado * d, j))
    return out


def rg_es_tp100(m1):
    """#896 (2026-12-26): #761 com TP fixo de 100 pts (no maximo 2R): o formato prop pedido (TP ~100 pts, RR 1:1 a 1:2)."""
    return _rg_es_tp100_896(m1)


def rg_es_tp100_trava(m1):
    """#897 (2026-12-26): = #896 com a trava do #807 (a +1R o stop passa para entrada + 0.5R)."""
    return _rg_es_tp100_896(m1)


rg_es_tp100_trava.be = 1.0
rg_es_tp100_trava.trava = 0.5

IDEIAS.update({"rg-es-tp100": rg_es_tp100, "rg-es-tp100-trava": rg_es_tp100_trava})
