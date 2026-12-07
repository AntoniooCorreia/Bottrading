"""Relatorio de testes para o Telegram (pedido do Antonio, 2026-12-06: "coloca no telegram de forma a ter uma visao mais clara do
estado de cada teste com o que eu quero").

Para cada teste (#num) envia UMA mensagem (diario -> Telegram) com as metricas que o Antonio quer ver sempre:
veredicto, win rate, profit total, % medio por ano e por mes, pior e melhor mes, % de meses positivos, consistencia,
trades por semana, stop mediano, se cabe na Lucid e a pontuacao prop firm 0-100 com o porque (sr/prop.py).
Precisa do run em results/runs e das trades em web/bt/nq-mix/n<num>.json (bt_trades_export.py).

Uso: python relatorio.py --nums "#730,#731" [--titulo "Testes Lucid"] [--seco]
"""
import argparse
import glob
import json
import os

import numpy as np

from ranking import metricas
from sr.prop import linhas as prop_linhas, pontuacao as prop_pontuacao
from sr import supa


def runs_por_num() -> dict:
    out = {}
    for p in glob.glob("results/runs/*.json"):
        try:
            r = json.load(open(p))
        except Exception:
            continue
        n = (r.get("params") or {}).get("num")
        if n and r.get("period") == "dev":
            out[n] = r
    return out


def pct(v):
    return f"{v:+.1f}%"


def linhas(r: dict, tr: list) -> tuple[str, list]:
    m = metricas(r, tr)
    stops = np.array([t.get("risco", np.nan) for t in tr], dtype=float)
    lucid150 = float(np.mean(stops <= 75) * 100)
    lucid250 = float(np.mean(stops <= 125) * 100)
    nome = (m["nota"] or "").replace(m["num"], "").strip()
    titulo = f"{m['num']} {nome[:70]}: {'PASSA' if m['passa'] else 'REPROVADA'}"
    b = [
        f"Win rate {m['win']}% | {m['r_trade']:+.3f}R por trade | t {m['t']} | {m['n']} trades ({m['por_semana']}/semana)",
        f"Profit total {pct(m['total'])} | {pct(m['pct_ano'])} por ano | {m['pct_mes']:+.2f}% por mes (mediano {pct(m['mes_mediano'])})",
        f"Pior mes {pct(m['pior_mes'])} | melhor mes {pct(m['melhor_mes'])} | pior ano {pct(m['pior_ano'])}",
        f"Meses positivos {m['meses_pos']}% | meses abaixo de -3% {m['meses_neg_3']}% | meses >= +3% {m['meses_pos_3']}% -> {m['consist'].upper()}",
        f"Stop mediano {m['stop']} pts | Lucid: {lucid150:.0f}% das trades cabem com 150 USD, {lucid250:.0f}% com 250 USD",
        f"S&P 500 (confirmacao): {m['es_r']}R por trade (t {m['es_t']})",
    ]
    b += prop_linhas(prop_pontuacao(tr, passa_criterio=m["passa"]))   # pedido do Antonio 2026-12-07: 0-100 compativel com prop firms e porque
    return titulo, b


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nums", required=True)
    ap.add_argument("--titulo", default="")
    ap.add_argument("--seco", action="store_true", help="so imprime, nao envia")
    a = ap.parse_args()
    runs = runs_por_num()
    msgs = []
    for n in [x.strip() for x in a.nums.split(",") if x.strip()]:
        f = f"web/bt/nq-mix/n{n.lstrip('#')}.json"
        if n not in runs or not os.path.exists(f):
            print(n, "sem run ou sem trades (corre bt_trades_export.py primeiro)")
            continue
        msgs.append(linhas(runs[n], json.load(open(f))))
    if a.titulo and msgs:
        resumo = [f"{t}" for t, _ in msgs]
        msgs.insert(0, (a.titulo, resumo))
    for t, b in msgs:
        print(t); [print("  -", x) for x in b]
        if not a.seco:
            supa.log_event("teste", t, b)


if __name__ == "__main__":
    main()
