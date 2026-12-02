import sys, time, math, json
import numpy as np, pandas as pd
from sr.data import load_m1
from sr.swing import FUT_COST
from sr.narrativa import setups, pick
key = sys.argv[1]; thr_fixed = float(sys.argv[2]) if len(sys.argv) > 2 else None
t0=time.time(); m1=load_m1(key,"dev"); st=setups(m1, FUT_COST[key]); weeks=(m1.index[-1]-m1.index[0]).days/7
st.to_pickle(f"/tmp/narr_{key}.pkl")
print(key, "setups", len(st), "em", round(time.time()-t0), "s")
# limiar SO pela contagem (sem olhar para o R)
if thr_fixed is None:
    best=None
    for thr in np.arange(0, 12.5, 0.5):
        k=len(pick(st,thr))/weeks
        if k <= 3.0: best=thr; break
    print("limiar escolhido pela contagem:", best, "->", round(len(pick(st,best))/weeks,2), "trades/semana")
    thr_fixed=best
p=pick(st,thr_fixed); r=p["R"]
t=r.mean()/(r.std(ddof=1)/math.sqrt(len(r)))
print(json.dumps({"mercado":key,"limiar":thr_fixed,"n":len(r),"por_semana":round(len(r)/weeks,2),"meanR":round(r.mean(),3),"t":round(t,2),"win":round((r>0).mean()*100,1),
 "por_ano":{str(y):round(v,1) for y,v in r.groupby(p["exit_time"].dt.year).sum().items()},
 "por_sessao":{s:[int(len(g)),round(g.mean(),3)] for s,g in r.groupby(p["sessao"])}}))
p.to_pickle(f"/tmp/narr_pick_{key}.pkl")
