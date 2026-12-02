"""#253/#254: modelo BionicNQ no NQ com futuros reais. python bionic_test.py [dol,1r2r]"""
import json, math, sys, time
from sr.data import load_fut1m
from sr.swing import FUT_COST
from sr.bionic import backtest_bionic

nq = load_fut1m("nq", "dev", adjusted=True)
weeks = (nq.index[-1] - nq.index[0]).days / 7
for mode, num, setup in (("dol", "#253", "htf"), ("1r2r", "#254", "htf"), ("dol", "#255", "sessao")):
    if len(sys.argv) > 1 and num.strip("#") not in sys.argv[1].split(","):
        continue
    t0 = time.time()
    tr = backtest_bionic(nq, FUT_COST["nq"], tp_mode=mode, setup=setup)
    r = tr["R"]
    t = r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))
    g = lambda m: [int(m.sum()), round(r[m].mean(), 3) if m.sum() else None, round((r[m] > 0).mean() * 100, 1) if m.sum() else None]
    out = {"num": num, "n": len(r), "por_semana": round(len(r) / weeks, 2), "meanR": round(r.mean(), 3), "t": round(t, 2),
           "win": round((r > 0).mean() * 100, 1), "risco_mediano": round(tr["risk_pts"].median(), 1),
           "custo_medio_R": round((FUT_COST["nq"] / tr["risk_pts"]).mean(), 3),
           "por_ano": {str(y): round(v, 1) for y, v in r.groupby(tr["exit_time"].dt.year).sum().items()},
           "NY": g(tr["sessao"] == "NY 9:30"), "Asia": g(tr["sessao"] == "Asia 20:00"),
           "LR": g(tr["lr"]), "sem_LR": g(~tr["lr"]), "long": g(tr["side"] == 1), "short": g(tr["side"] == -1),
           "cond": {str(k): g(tr["cond_tf"].fillna("nenhuma") == k) for k in ("15m", "30m", "1h", "nenhuma")},
           "motivo": {k: int((tr["motivo"] == k).sum()) for k in ("TP", "SL", "tempo")}, "bias_a_favor": g(tr["bias1h"] == tr["side"]), "bias_contra": g(tr["bias1h"] == -tr["side"]), "segundos": round(time.time() - t0)}
    print(json.dumps(out, ensure_ascii=False))
    tr.to_pickle(f"/tmp/bionic_{num[1:]}.pkl")
