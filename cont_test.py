"""#249-#251: continuacao do Antonio no NQ com futuros reais. python cont_test.py [dev|holdout] [249,250,251]"""
import json, math, sys, time
import pandas as pd
from sr.data import load_fut1m
from sr.swing import FUT_COST
from sr.continuacao import backtest_cont

period = sys.argv[1] if len(sys.argv) > 1 else "dev"
if period == "holdout":
    raise SystemExit("Holdout fechado: so com o OK do Antonio")
which = (sys.argv[2] if len(sys.argv) > 2 else "249,250,251,252").split(",")
nq = load_fut1m("nq", period, adjusted=True)
es = load_fut1m("es", period, adjusted=True) if "251" in which else None
weeks = (nq.index[-1] - nq.index[0]).days / 7
VAR = {"249": dict(), "250": dict(use_be=True), "251": dict(es=es), "252": dict(stop_mode="wick"),
       "262": dict(liq_sweep=True), "263": dict(use_be=True, be_mode="liq"), "264": dict(liq_sweep=True, use_be=True, be_mode="liq"),
       "265": dict(use_be=True, time_exit="be"), "266": dict(use_be=True, time_exit="cons"),
       "267": dict(use_be=True, be_mode="gap5s"), "268": dict(use_be=True, filtro="estrutura"), "269": dict(use_be=True, filtro="premium"),
       "270": dict(use_be=True, filtro="estrutura", so_ny=True),
       "271": dict(use_be=True, be_mode="1r"),
       "272": dict(use_be=True, gap_tfs=(15, 30, 60)),
       "273": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0),
       "274": dict(use_be=True, be_mode="spons5", gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0),
       "275": dict(use_be=True, be_mode="spons5"),
       "276": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick"),
       "277": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", parcial=1.0),
       "278": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", discricao=True),
       "279": dict(use_be=True, gap_tfs=(15, 30, 60), discricao=True),
       "280": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick",
                   sessoes="largas", max_dia=2),
       "281": dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick",
                   sessoes="largas", max_dia=2),
       "282": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", escala="atr"),
       "283": dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick",
                   sessoes="largas", max_dia=2, escala="atr"),
       "284": dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick"),
       "285": dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2),
       "286": dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2,
                   parcial=1.0),
       "287": dict(use_be=False, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=1.0, alvo_max=1.0, tp_default=1.0, stop_mode="wick",
                   sessoes="largas", max_dia=2),
       "288": dict(modelo_dol=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "289": dict(modelo_dol=True, use_be=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "290": dict(modelo_dol=True, gap_tfs=(15, 30, 60), stop_mode="gap", sessoes="largas", max_dia=2, dol_max=2.5),
       "291": dict(modelo_dol=True, dol_gaps=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "292": dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "293": dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "294": dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="gap", sessoes="largas", max_dia=2),
       "295": dict(so_short=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "296": dict(contra_ontem=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "297": dict(contra_ontem=True, modelo_dol=True, dol_gaps=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "298": dict(dol_max=3.0, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0),
       "299": dict(dol_max=3.0, contra_ontem=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0),
       "301": dict(modelo_dol=True, bias_tf=30, iguais=True, pd_filtro=False, key_todos=True, gap_tfs=(30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0),
       "302": dict(entrada="m5", wait=120, max_risk=80.0, modelo_dol=True, bias_tf=30, iguais=True, pd_filtro=False, key_todos=True, gap_tfs=(30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0),
       "303": dict(dol_gaps=True, modelo_dol=True, bias_tf=30, iguais=True, pd_filtro=False, key_todos=True, gap_tfs=(30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0),
       "304": dict(sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "305": dict(modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "306": dict(use_be=True, gap_tfs=(5, 15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2),
       "307": dict(tol_gap="gap", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "308": dict(tol_gap="atr", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "309": dict(tol_gap="gap", use_be=True, gap_tfs=(5, 15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2),
       "412": dict(tol_gap="atr", contra_ontem=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "413": dict(contra_ontem=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "414": dict(sem_ny=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "418": dict(so_asia=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "423": dict(regime200=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "424": dict(regime200=True, tol_gap="atr", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "425": dict(regime200=True, use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2),
       "426": dict(regime200=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2),
       "427": dict(regime200=True, dol_max=3.0, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0),
       "429": dict(regime200=True, so_long=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "442": dict(regime200=True, so_long=True, tol_gap="atr", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0),
       "300": dict(dol_max=2.0, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0)}
for num in which:
    t0 = time.time()
    tr = backtest_cont(nq, FUT_COST["nq"], **VAR[num])
    r = tr["R"]
    t = r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))
    out = {"num": "#" + num, "n": len(r), "por_semana": round(len(r) / weeks, 2), "meanR": round(r.mean(), 3), "t": round(t, 2),
           "win": round((r > 0).mean() * 100, 1), "be": int(tr["be"].sum()), "risco_mediano_pts": round(tr["risk_pts"].median(), 1),
           "custo_medio_R": round((FUT_COST["nq"] / tr["risk_pts"]).mean(), 3),
           "por_ano_R": {str(y): round(v, 1) for y, v in r.groupby(tr["exit_time"].dt.year).sum().items()},
           "sessoes": {s: [int(len(g)), round(g.mean(), 3), round((g > 0).mean() * 100, 1)] for s, g in r.groupby(tr["sessao"])},
           "long_short": {("long" if s == 1 else "short"): [int(len(g)), round(g.mean(), 3)] for s, g in r.groupby(tr["side"])},
           "segundos": round(time.time() - t0)}
    print(json.dumps(out, ensure_ascii=False))
    tr.to_pickle(f"/tmp/cont_{num}.pkl")
