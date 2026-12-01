"""
Revisao da semana (pedido do Antonio, 2026-12-01): sexta 23h -> sabado 05h o agente estuda a semana da demo e cria melhorias.
Este script junta os FACTOS da semana para o agente pensar (nao decide nada sozinho):
  - por conta demo (#D1..#D4) e por estrategia: trades, win rate, R ao vivo vs o que o backtest esperava (e se e normal ou nao);
  - porque perdeu (causas do diario do bot) e que mudancas ja estao propostas;
  - o mercado da semana: BTC, regime (media 200 dias), estrutura diaria (alta/baixa/mista), volatilidade vs normal.
  python weekly_review.py            -> imprime e grava results/weekly/<data>.md
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import urllib.request

import pandas as pd

from sr import supa
from sr.swing_ideas import _structure_bias_daily

DAYS = 7


def rest(path: str):
    req = urllib.request.Request(f"{supa.URL}/rest/v1/{path}", headers={"apikey": supa.PUBLISHABLE, "Authorization": f"Bearer {supa.PUBLISHABLE}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def kraken_daily(pair="XBTUSD") -> pd.DataFrame:
    j = json.load(urllib.request.urlopen(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=1440", timeout=30))
    k = [x for x in j["result"] if x != "last"][0]
    r = j["result"][k][:-1]
    return pd.DataFrame([[pd.Timestamp(x[0], unit="s"), float(x[2]), float(x[3]), float(x[4])] for x in r],
                        columns=["t", "high", "low", "close"]).set_index("t")


def backtest(s: str) -> dict:
    """O que o backtest 2019-2024 (perpetuos) espera desta estrategia, mesmo que ja nao esteja na demo."""
    try:
        from demo_pick import evaluate
        from sr.demo_spec import SPECS
        return evaluate(s) if s in SPECS else {}
    except Exception:
        return {}


def main():
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=DAYS)).strftime("%Y-%m-%dT%H:%M:%S")
    accs = rest("paper_account?select=id,name,balance,start_balance&order=id.asc")
    pos = rest(f"paper_positions?select=*&status=eq.closed&exit_time=gte.{since}&order=exit_time.asc")
    opn = rest("paper_positions?select=account,coin,strategy,side,entry_time&status=eq.open")
    jr = rest(f"paper_journal?select=*&at=gte.{since}&order=id.asc")
    cfg = (rest("state?select=value&key=eq.demo_exp") or [{}])[0].get("value") or {}
    exp = {e["ideia"]: e for c in cfg.get("contas", []) for e in c.get("estrategias", [])}
    L = [f"# Revisao da semana ({dt.date.today()}, ultimos {DAYS} dias)", ""]

    d = kraken_daily()
    c = d["close"]
    bias = _structure_bias_daily(d).iloc[-1]
    atrp = ((d["high"] - d["low"]) / c).rolling(7).mean().iloc[-1] * 100
    atrp90 = ((d["high"] - d["low"]) / c).rolling(90).mean().iloc[-1] * 100
    L += ["## Mercado", f"- BTC {c.iloc[-1]:,.0f} $ ({(c.iloc[-1] / c.iloc[-8] - 1) * 100:+.1f}% na semana); "
          f"{'ACIMA' if c.iloc[-1] > c.rolling(200).mean().iloc[-1] else 'ABAIXO'} da media de 200 dias "
          f"({(c.iloc[-1] / c.rolling(200).mean().iloc[-1] - 1) * 100:+.1f}%)",
          f"- Estrutura diaria do BTC: {'ALTA (topos e fundos a subir)' if bias > 0 else 'BAIXA (topos e fundos a descer)' if bias < 0 else 'MISTA (sem direcao clara)'}",
          f"- Volatilidade: amplitude diaria media {atrp:.1f}% nesta semana vs {atrp90:.1f}% nos ultimos 90 dias", ""]

    L += ["## Demo por conta (trades fechadas na semana)"]
    for a in accs:
        P = [p for p in pos if (p.get("account") or 1) == a["id"]]
        o = [p for p in opn if (p.get("account") or 1) == a["id"]]
        tot = (float(a["balance"]) / float(a["start_balance"]) - 1) * 100
        L.append(f"### #D{a['id']} {a['name']}: {len(P)} trades, {sum(1 for p in P if float(p['pnl_eur']) > 0)} ganhas, "
                 f"{sum(float(p['r']) for p in P):+.2f}R na semana; {len(o)} abertas; desde o inicio {tot:+.2f}%")
        for s in sorted({p["strategy"] for p in P}):
            Q = [float(p["r"]) for p in P if p["strategy"] == s]
            e = exp.get(s) or backtest(s)
            want = e.get("r_trade")
            line = f"- {s}: {len(Q)} trades, win {100 * sum(q > 0 for q in Q) / len(Q):.0f}% (backtest {e.get('win', '?')}%), {sum(Q):+.2f}R"
            if want is not None:
                exp_sum, sd = len(Q) * want, 1.1 * math.sqrt(len(Q))   # desvio tipico de ~1.1R por trade (stop 1R, alvo 1-2R)
                z = (sum(Q) - exp_sum) / sd
                line += f" vs esperado {exp_sum:+.2f}R -> {'NORMAL' if abs(z) < 2 else 'FORA DO NORMAL'} (z {z:+.1f})"
            L.append(line)
    L.append("")

    L += ["## Diario do bot (porque perdeu)"]
    cnt: dict = {}
    for j in jr:
        cnt[(j["strategy"], j["causa"])] = cnt.get((j["strategy"], j["causa"]), 0) + 1
    for (s, ca), n in sorted(cnt.items(), key=lambda kv: -kv[1]):
        L.append(f"- {s}: {n}x {ca}")
    prop: dict = {}
    for j in jr:
        if j.get("mudanca") and j["estado"] in ("proposta", "em teste"):
            prop.setdefault(j["mudanca"]["texto"], []).append(j["id"])
    if prop:
        L.append("- Mudancas propostas (testa-se com >= 3 perdas iguais): " + "; ".join(f"{k} ({len(v)}x)" for k, v in prop.items()))
    L.append("")
    out = "\n".join(L)
    os.makedirs("results/weekly", exist_ok=True)
    open(f"results/weekly/{dt.date.today()}.md", "w").write(out)
    print(out)


if __name__ == "__main__":
    main()
