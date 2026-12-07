"""Ranking dos testes NQ pelos objetivos do Antonio (pedido de 2026-12-05): Top 1, 2 e 3 com o porque, o que falta as outras
face ao Top 1 e o que o Top 1 ainda precisa de melhorar.

Objetivos (Antonio, 2026-12-05): win rate alto (meta 70%, nem que as trades sejam mais curtas); o minimo possivel de meses
negativos; um mes negativo nunca pior que -3%; os meses positivos com pelo menos +3%; lucro perto da #474; tudo a caber em 1 MNQ.

Le results/runs/*.json (testes NQ com trades no painel: params.chart = "nq-mix") e as trades em web/bt/nq-mix/n<num>.json.
So entram no Top os testes que passam o criterio oficial (>= 100 trades, meanR > 0, t >= 3.0, ES >= 0) e cabem em 1 MNQ.
Grava o state "ranking" no Supabase (pagina Ranking do painel) com --push.

Uso: python ranking.py [--push]
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import numpy as np
import pandas as pd

from sr import supa
from sr.prop import pontuacao as prop_pontuacao

META_WR, WR_REAL, MES_NEG_MAX, MES_POS_MIN, MNQ_MAX = 70.0, 60.0, -3.0, 3.0, 250.0


def metricas(run: dict, tr: list) -> dict:
    df = pd.DataFrame(tr)
    r = df["R"].astype(float)
    saida = pd.to_datetime(df["saida_t"], unit="s", utc=True).dt.tz_convert("Europe/Lisbon")
    meses = r.groupby(saida.dt.strftime("%Y-%m")).sum()
    todos = pd.period_range(saida.min().strftime("%Y-%m"), saida.max().strftime("%Y-%m"), freq="M").astype(str)
    meses = meses.reindex(todos, fill_value=0.0)
    anos = r.groupby(saida.dt.year).sum()
    dur = (df["saida_t"] - df["entrada_t"]) / 3600.0
    semanas = max((df["entrada_t"].max() - df["entrada_t"].min()) / 604800.0, 1.0)
    es = ((run.get("markets") or {}).get("es") or {})
    pooled = run.get("pooled") or {}
    n = len(r)
    t = float(r.mean() / (r.std(ddof=1) / np.sqrt(n))) if n > 2 and r.std(ddof=1) > 0 else 0.0
    return {
        "num": run["params"]["num"], "nota": run["params"].get("nota", ""), "variant": run["variant"],
        "passa": str(run.get("verdict", "")).startswith("PASSA"), "n": n, "t": round(t, 2),
        "r_trade": round(float(r.mean()), 3), "win": round(float((r > 0).mean() * 100), 1),
        "por_semana": round(n / semanas, 2), "pct_ano": round(float(anos.mean()), 1), "total": round(float(r.sum()), 1), "por_ano": {str(k): round(float(v), 1) for k, v in anos.items()}, "pior_ano": round(float(anos.min()), 1),
        "meses": len(meses), "meses_neg": round(float((meses < 0).mean() * 100), 1),
        "meses_neg_3": round(float((meses < MES_NEG_MAX).mean() * 100), 1),
        "meses_pos_3": round(float((meses >= MES_POS_MIN).mean() * 100), 1),
        "pior_mes": round(float(meses.min()), 1), "mes_mediano": round(float(meses.median()), 1), "melhor_mes": round(float(meses.max()), 1),
        "pct_mes": round(float(meses.mean()), 2), "meses_pos": round(float((meses > 0).mean() * 100), 1),
        "consist": consistencia(meses),
        "dur_h": round(float(dur.median()), 1), "stop": round(float(pd.Series([x.get("risco", np.nan) for x in tr]).median()), 1),
        "es_r": es.get("meanR"), "es_t": es.get("t"), "t_run": pooled.get("t"),
        "ganho_medio": round(float(r[r > 0].mean()), 2) if (r > 0).any() else 0.0,
        "perda_media": round(float(r[r <= 0].mean()), 2) if (r <= 0).any() else 0.0,
    }


def consistencia(meses: pd.Series) -> str:
    """Regra fixa (pedido do Antonio, 2026-12-06): consistente = >= 70% dos meses positivos e pior mes > -5%;
    media = >= 55% dos meses positivos; irregular = o resto."""
    pos = (meses > 0).mean() * 100
    if pos >= 70 and meses.min() > -5:
        return "consistente"
    return "media" if pos >= 55 else "irregular"


def pontuacao(m: dict) -> float:
    """0-100, pelos objetivos do Antonio. Win rate pesa mais; depois a consistencia mensal; depois o lucro."""
    s = 30 * min(m["win"] / META_WR, 1.0)
    s += 20 * m["meses_pos_3"] / 100
    s += 20 * (1 - m["meses_neg_3"] / 100)
    s += 15 * min(max(m["pct_ano"], 0) / 40.0, 1.0)
    s += 10 * min(max((m["pior_mes"] + 10) / 10.0, 0.0), 1.0)
    s += 5 * (1.0 if m["dur_h"] <= 8 else 0.5 if m["dur_h"] <= 24 else 0.0)
    return round(s, 1)


def porque_top(m: dict, pos: int) -> list[str]:
    b = [f"Pontuacao {m['score']}/100: win rate {m['win']}%, {m['meses_pos_3']}% dos meses com +3% ou mais, "
         f"{m['meses_neg_3']}% dos meses abaixo de -3%, {m['pct_ano']:+.1f}%/ano."]
    b.append(f"Passa o criterio oficial: {m['n']} trades, {m['r_trade']:+.3f}R por trade, t {m['t']}, ES {m['es_r']} (t {m['es_t']}).")
    b.append(f"Pior ano {m['pior_ano']:+.1f}%, pior mes {m['pior_mes']:+.1f}%, mes mediano {m['mes_mediano']:+.1f}%; "
             f"{m['por_semana']} trades/semana, duracao mediana {m['dur_h']}h; stop mediano {m['stop']} pts (cabe em 1 MNQ).")
    b.append(f"Prop firm (Lucid 50K, 200 USD por trade): {m.get('prop')}/100 {m.get('prop_nivel', '')}.")
    return b


def falta_face(m: dict, top: dict) -> list[str]:
    f = []
    if not m["passa"]:
        motivos = []
        if m["n"] < 100: motivos.append(f"so {m['n']} trades")
        if m["r_trade"] <= 0: motivos.append(f"R por trade negativo ({m['r_trade']:+.3f})")
        if m["t"] < 3.0: motivos.append(f"t {m['t']} < 3.0 (vantagem nao e clara)")
        if m["es_r"] is not None and m["es_r"] < 0: motivos.append(f"o ES nao confirma ({m['es_r']:+.3f}R)")
        f.append("Nao passa o criterio oficial: " + (", ".join(motivos) or "veredicto REPROVADA") + ".")
    if m["stop"] > MNQ_MAX: f.append(f"Stop mediano {m['stop']} pts: nao cabe em 1 MNQ.")
    comp = [("win", "win rate", "%", 3), ("meses_pos_3", "meses >= +3%", "%", 5), ("pct_ano", "%/ano", "", 5),
            ("pior_mes", "pior mes", "%", 2)]
    for k, nome, u, tol in comp:
        if m[k] < top[k] - tol:
            f.append(f"{nome}: {m[k]}{u} contra {top[k]}{u} do Top 1.")
    if m["meses_neg_3"] > top["meses_neg_3"] + 5:
        f.append(f"meses abaixo de -3%: {m['meses_neg_3']}% contra {top['meses_neg_3']}% do Top 1.")
    if m["t"] < top["t"] - 0.5:
        f.append(f"vantagem menos clara: t {m['t']} contra {top['t']} do Top 1.")
    return f or ["Muito perto do Top 1; fica atras por pouco na pontuacao."]


def melhorias(m: dict) -> list[str]:
    out = []
    if m["win"] < META_WR:
        out.append(f"Win rate {m['win']}% (meta do Antonio 70%; realista >= 60%). Caminhos: fechar metade a +1R e passar o resto "
                   f"para a entrada; mais pernas de reversao com win rate alto; filtros que cortem as falsas ruturas.")
    if m["meses_neg"] > 0:
        out.append(f"{m['meses_neg']}% dos meses sao negativos ({m['meses_neg_3']}% abaixo de -3%; pior mes {m['pior_mes']:+.1f}%). "
                   f"Objetivo: nenhum mes abaixo de -3% -> paragem mensal a -3% (parar de abrir trades no resto do mes) e testar.")
    if m["meses_pos_3"] < 80:
        out.append(f"So {m['meses_pos_3']}% dos meses tem +3% ou mais (objetivo: todos os positivos com >= +3%). Mes mediano "
                   f"{m['mes_mediano']:+.1f}%: mais trades com vantagem (pernas pouco correlacionadas) sobem o mes tipico.")
    if m["dur_h"] > 8:
        out.append(f"Duracao mediana {m['dur_h']}h: o Antonio aceita trades mais curtas se a win rate subir (ex.: sair ao 1.o fecho "
                   f"com lucro).")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true")
    a = ap.parse_args()
    ms, props = [], []
    for p in sorted(glob.glob("results/runs/*.json")):
        try:
            run = json.load(open(p))
        except Exception:
            continue
        pr = run.get("params") or {}
        if pr.get("chart") != "nq-mix" or not pr.get("num"):
            continue
        f = f"web/bt/nq-mix/n{pr['num'].lstrip('#')}.json"
        if not os.path.exists(f):
            continue
        tr = json.load(open(f))
        if len(tr) < 30:
            continue
        m = metricas(run, tr)
        m["score"] = pontuacao(m)
        p = prop_pontuacao(tr, passa_criterio=m["passa"])   # pedido do Antonio 2026-12-07: compatibilidade com prop firms 0-100 em todos os testes
        m["prop"] = p["score"]; m["prop_nivel"] = p["nivel"]
        m["prop_porque"] = [f"{x['nome']} {x['pts']:.0f}/{x['max']}: {x['porque']}" for x in p["partes"]]
        props.append({"num": m["num"], "nota": m["nota"], "passa": m["passa"], "prop": p["score"], "nivel": p["nivel"],
                      "partes": p["partes"], "falta": p["falta"], "passa_pct": p["passa_pct"], "semanas": p["semanas"],
                      "por_semana_agora": p["por_semana"], "cabe_pct": p["cabe_pct"], "win": m["win"], "r_trade": m["r_trade"],
                      "pct_ano": m["pct_ano"], "pior_mes": m["pior_mes"], "stop": m["stop"], "n": m["n"], "t": m["t"]})
        ms.append(m)
    elegiveis = sorted([m for m in ms if m["passa"] and m["stop"] <= MNQ_MAX], key=lambda m: -m["score"])
    resto = sorted([m for m in ms if m not in elegiveis[:3]], key=lambda m: -m["score"])
    top = elegiveis[:3]
    if not top:
        print("nenhum teste elegivel"); return
    out = {
        "gerado": pd.Timestamp.now(tz="Europe/Lisbon").strftime("%Y-%m-%d %H:%M"),
        "objetivos": {"win_meta": META_WR, "win_real": WR_REAL, "mes_neg_max": MES_NEG_MAX, "mes_pos_min": MES_POS_MIN, "mnq_max": MNQ_MAX,
                      "texto": "Win rate alto (meta 70%, nem que as trades sejam mais curtas); o minimo de meses negativos e nenhum "
                               "abaixo de -3%; meses positivos com pelo menos +3%; lucro perto da #474; tudo a caber em 1 MNQ."},
        "pesos": "Win rate 30 · meses >= +3% 20 · meses abaixo de -3% 20 · %/ano 15 · pior mes 10 · duracao curta 5",
        "top": [{**m, "pos": i + 1, "porque": porque_top(m, i + 1)} for i, m in enumerate(top)],
        "melhorias_top1": melhorias(top[0]),
        "outros": [{**m, "falta": falta_face(m, top[0])} for m in resto],
        # aba "Ranking prop firm" (pedido do Antonio, 2026-12-07): todos os testes pela nota de sr/prop.py, com o porque
        "prop_rank": sorted(props, key=lambda x: (-x["prop"], -x["r_trade"])),
        "prop_conta": "Lucid Flex 50K · MNQ · 200 USD por trade (10% da perda maxima) · alvo 3 000 · perda maxima 2 000 (fecho do dia) · tudo fechado antes das 16:45 NY",
        "prop_pesos": "Cabe no risco 25 · passa a avaliacao 20 · tempo ate passar 10 · trades regulares 15 · fecha no dia 10 · aguenta a perda maxima 10 · SL e TP na entrada 10",
        "prop_tetos": "Perde dinheiro (R medio <= 0) -> maximo 30. Reprovado no criterio oficial ou passa < 50% das avaliacoes -> maximo 49. >= 75 compativel; 50-74 com reservas; < 50 nao compativel.",
    }
    print(json.dumps({"top": [(x["num"], x["score"], x["win"], x["pct_ano"], x["meses_neg_3"]) for x in out["top"]],
                      "n": len(ms)}, ensure_ascii=False))
    with open("results/ranking.json", "w") as fh:
        json.dump(out, fh, ensure_ascii=False)
    # aba "Ranking prop firm" (2026-12-07): copia estatica no site (Vercel), para a aba funcionar mesmo sem --push
    pf = {k: out[k] for k in ("gerado", "prop_rank", "prop_conta", "prop_pesos", "prop_tetos")}
    with open("web/bt/prop_rank.json", "w") as fh:
        json.dump(pf, fh, ensure_ascii=False, separators=(",", ":"))
    if a.push:
        print("painel:", supa.set_state("ranking", out))


if __name__ == "__main__":
    main()
