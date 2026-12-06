"""Verificacao: porta em Python do motor do lucid731.pine (barra a barra, 1m) vs trades da #745 (mix_lab; #731 com TP 5R em todas). Correr na raiz do repo."""
import json, sys, numpy as np, pandas as pd
sys.path.insert(0, "/home/claude/bottrading")
from sr.data import load_fut1m
from sr.calendario import FECHO_CEDO
from sr.intra_ideas import _nfp
from sr.swing_ideas import FOMC_DATES
m1 = load_fut1m("nq", "dev", adjusted=True)
m1 = m1[m1.index >= "2024-06-01"]
ny = m1.index.tz_convert("America/New_York")
mi_a = ny.hour * 60 + ny.minute
o, h, l, c = (m1[k].to_numpy() for k in ("open", "high", "low", "close"))
NFP = {_nfp(y, m).strftime("%Y-%m-%d") for y in range(2019, 2028) for m in range(1, 13)}
FOMC = set(FOMC_DATES)
dstr = ny.strftime("%Y-%m-%d")
t = m1.index
trs = []; atr = np.nan; sesH = sesL = cAnt = cUlt = np.nan; gH = gL = np.nan; o830 = o1400 = np.nan
dH = dL = mH = mL = np.nan; feitoG = feitoM = feitoR = False; manhaOK = True; vLado = 0; vStop = np.nan; vT = None; parado = False
ld = 0; perna = 0; eT = None; eP = sl = tp = np.nan; pend = 0; pendPerna = 0; pendSl = np.nan; pendTP = False
out = []
for i in range(len(m1)):
    mi = mi_a[i]; miF = (mi + 1) % 1440
    noite = mi >= 1080 or mi < 570
    prev = mi_a[i - 1] if i else 0
    nova = mi >= 1080 and (prev < 1080 or (i and (t[i] - t[i - 1]).total_seconds() > 3600))
    if nova and not np.isnan(sesH):
        tr = sesH - sesL if np.isnan(cAnt) else max(sesH - sesL, abs(sesH - cAnt), abs(sesL - cAnt))
        trs.append(tr); trs = trs[-14:]; atr = np.mean(trs) if len(trs) == 14 else np.nan; cAnt = cUlt
    if nova or np.isnan(sesH): sesH, sesL = h[i], l[i]
    else: sesH, sesL = max(sesH, h[i]), min(sesL, l[i])
    cUlt = c[i]
    if nova: gH, gL, o830, o1400 = h[i], l[i], np.nan, np.nan
    elif noite and not np.isnan(gH): gH, gL = max(gH, h[i]), min(gL, l[i])
    if mi == 510: o830 = o[i]
    if mi == 840: o1400 = o[i]
    hoje = dstr[i]; f = FECHO_CEDO.get(hoje, 9999); lim = min(955, f - 5)
    if pend:
        if pendPerna == 3: pendSl = o[i] - pend * 0.5 * atr
        r0 = pend * (o[i] - pendSl)
        if r0 > 0:
            ld, perna, eT, eP, sl = pend, pendPerna, t[i], o[i], pendSl
            tp = o[i] + pend * 5 * r0 if pendTP else np.nan
        pend = 0
    if ld:
        xp = None
        if (ld == 1 and l[i] <= sl) or (ld == -1 and h[i] >= sl): xp = sl
        elif not np.isnan(tp) and ((ld == 1 and h[i] >= tp) or (ld == -1 and l[i] <= tp)): xp = tp
        elif miF >= lim or miF < 570: xp = c[i]
        if xp is not None:
            out.append((eT, ld, perna, eP, sl, xp)); ld = 0
    if mi >= 570 and mi < 960 and prev < 570:
        dH = dL = np.nan; dH, dL, mH, mL = h[i], l[i], h[i], l[i]
        feitoG = feitoM = feitoR = False; manhaOK = True; vLado = 0; vStop = np.nan; vT = None; parado = False
    elif 570 <= mi < 960:
        dH, dL = max(dH, h[i]), min(dL, l[i])
        if mi < 660: mH, mL = max(mH, h[i]), min(mL, l[i])
    fim5 = miF % 5 == 0
    sinal = 0; sP = 0; sS = np.nan; sTP = False
    if 570 <= mi < 660 and fim5 and not np.isnan(gH) and (c[i] > gH or c[i] < gL): manhaOK = False
    if 570 <= mi < 660 and fim5 and not np.isnan(gH) and not np.isnan(atr) and not feitoG:
        if c[i] > gH or c[i] < gL:
            feitoG = True; s = 1 if c[i] > gH else -1; st = dL - .25 if s == 1 else dH + .25
            if abs(c[i] - st) <= .4 * atr: vLado, vStop, vT, sinal, sP, sS, sTP = s, st, t[i + 1] if i + 1 < len(t) else None, s, 1, st, True
    if sinal == 0 and 660 <= mi < 840 and fim5 and manhaOK and not feitoM and not np.isnan(atr) and not np.isnan(mH):
        if c[i] > mH or c[i] < mL:
            feitoM = True; s = 1 if c[i] > mH else -1; st = dL - .25 if s == 1 else dH + .25
            if abs(c[i] - st) <= .4 * atr: sinal, sP, sS = s, 2, st
    if sinal == 0 and not np.isnan(atr):
        if miF == 570 and hoje in NFP and not np.isnan(o830) and c[i] != o830:
            sinal = 1 if c[i] > o830 else -1; sP = 3; sS = 0
        elif miF == 870 and hoje in FOMC and not np.isnan(o1400) and c[i] != o1400:
            sinal = 1 if c[i] > o1400 else -1; sP = 3; sS = 0
    if vLado and not feitoR and 570 <= mi < 720 and vT is not None and t[i] >= vT:
        if not parado:
            if (vLado == 1 and l[i] <= vStop) or (vLado == -1 and h[i] >= vStop): parado = True
        elif sinal == 0 and fim5 and not np.isnan(atr):
            if (vLado == 1 and c[i] > gH) or (vLado == -1 and c[i] < gL):
                feitoR = True; st = dL - .25 if vLado == 1 else dH + .25
                if abs(c[i] - st) <= .4 * atr: sinal, sP, sS = vLado, 4, st
    if sinal and ld == 0 and pend == 0:
        pend, pendPerna, pendSl, pendTP = sinal, sP, sS, True   # #745: TP 5R em todas
ref = json.load(open("./web/bt/nq-mix/n745.json"))
rs = {(pd.Timestamp(x["entrada_t"], unit="s", tz="UTC"), 1 if x["lado"] == "long" else -1) for x in ref}
ps = {(pd.Timestamp(e).tz_convert("UTC"), s) for e, s, *_ in out}
cut = pd.Timestamp("2024-09-01", tz="UTC")
rs = {x for x in rs if x[0] >= cut}; ps = {x for x in ps if x[0] >= cut}
print("backtest", len(rs), "pine", len(ps), "iguais", len(rs & ps))
print("so backtest", sorted(rs - ps)[:8]); print("so pine", sorted(ps - rs)[:8])

# resultado em R trade a trade (entradas iguais)
refR = {(pd.Timestamp(x["entrada_t"], unit="s", tz="UTC"), 1 if x["lado"] == "long" else -1): x["R"] for x in ref}
dif = 0; n = 0
for e, s_, p_, ep, slp, xp in out:
    k = (pd.Timestamp(e).tz_convert("UTC"), s_)
    if k in refR and k[0] >= cut:
        n += 1; r = s_ * (xp - ep) / abs(ep - slp)
        if abs(r - refR[k]) > 0.15: dif += 1
print("R comparado em", n, "trades; diferentes (>0.15R):", dif)
