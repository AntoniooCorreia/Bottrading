"""#248: setup do Antonio v2 no NQ (sr/antonio_v2.py). python v2_test.py [nq,es,dow]"""
import json, math, sys, time
import pandas as pd
from sr.data import load_m1
from sr.swing import FUT_COST
from sr.antonio_v2 import backtest_v2
for key in (sys.argv[1] if len(sys.argv) > 1 else "nq").split(","):
    t0 = time.time(); m1 = load_m1(key, "dev"); tr = backtest_v2(m1, FUT_COST[key]); weeks = (m1.index[-1]-m1.index[0]).days/7
    r = tr["R"]; t = r.mean()/(r.std(ddof=1)/math.sqrt(len(r)))
    ny = tr["entry_time"].dt.tz_convert("America/New_York").dt.hour
    out = {"mercado": key, "n": len(r), "por_semana": round(len(r)/weeks, 2), "meanR": round(r.mean(), 3), "t": round(t, 2),
           "win": round((r > 0).mean()*100, 1), "be": int(tr["be"].sum()),
           "por_ano": {str(y): round(v, 1) for y, v in r.groupby(tr["exit_time"].dt.year).sum().items()},
           "NY 9:30": [int((ny < 15).sum()), round(r[ny < 15].mean(), 3)], "Asia 20:00": [int((ny >= 15).sum()), round(r[ny >= 15].mean(), 3)],
           "segundos": round(time.time()-t0)}
    print(json.dumps(out)); tr.to_pickle(f"/tmp/v2_{key}.pkl")
