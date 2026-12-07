"""Atualiza a tabela de confirmacao do ES dentro do lucid761.fxr.js (o FX Replay nao da acesso a outro simbolo).
Para cada dia NY: minutos depois das 9:30 em que o ES fechou (1m) acima/abaixo do seu range da noite pela 1.a vez (ate as 11:00).
Mesmo calculo do backtest (sr/intra_ideas.rg_es_confirma). Correr na raiz do repo depois de atualizar data/fut1m:
    python live/fxreplay/es_tabela_761.py"""
import re
import sys

import pandas as pd

sys.path.insert(0, ".")
from sr import intra_ideas as I
from sr.data import load_fut1m
from sr.intraday import tempo

m = load_fut1m("nq", "dev", adjusted=True)
T = tempo(m)
X = I._outro(m)
xc = X["close"].to_numpy()
xgh, xgl = I._globex(X, T)
mins = T["mins"]
ny = m.index.tz_convert("America/New_York")
sel = (mins >= 570) & (mins < 660)
df = pd.DataFrame({"d": ny.strftime("%y%m%d")[sel], "mi": mins[sel], "up": (xc - xgh)[sel] > 0, "dn": (xc - xgl)[sel] < 0})
L = []
for d, g in df.groupby("d", sort=True):
    u, s = g.mi[g.up], g.mi[g.dn]
    a = str(int(u.iloc[0]) - 570) if len(u) else ""
    b = str(int(s.iloc[0]) - 570) if len(s) else ""
    if a or b:
        L.append(f"{d}.{a}.{b}")
ultimo = ny[-1].strftime("%y%m%d")
p = "live/fxreplay/lucid761.fxr.js"
js = open(p).read()
bloco = "const ES = [\n" + ",\n".join("  '" + ";".join(L[i:i + 60]) + "'" for i in range(0, len(L), 60)) + "\n].join(';');"
js = re.sub(r"const ES = \[.*?\]\.join\(';'\);", lambda _: bloco, js, flags=re.S)   # linhas curtas: o editor do FX Replay corta linhas longas
js = re.sub(r"const ES_ULTIMO = '\d+';", f"const ES_ULTIMO = '{ultimo}';", js)
open(p, "w").write(js)
print(len(L), "dias com o ES fora do range; ultimo dia", ultimo)
