"""Exporta as trades do modelo BionicNQ (#253/#254) para o painel (web/bt/nq-bionic): velas de 1m reais a volta de cada trade
e o desenho do setup (liquidez varrida, FVG de 15m+ da condicao, iFVG de 1m, wick, entrada, SL, TP).
Uso: python bionic_export.py
"""
import json
import os

import pandas as pd

from sr.bionic import backtest_bionic
from sr.data import load_fut1m
from sr.swing import FUT_COST
from sr.ficha import Contexto, ficha

OUT = os.path.join("web", "bt", "nq-bionic")
STRATS = {"#253": ("BionicNQ, alvo na liquidez do outro lado", "dol", "htf"), "#254": ("BionicNQ, alvo 1R-2R (regras do Antonio)", "1r2r", "htf"),
          "#255": ("BionicNQ, setup de sessao (sem condicao obrigatoria)", "dol", "sessao"),
          "#258": ("BionicNQ sessao, so notas A/B, max 1 loss por dia", "dol", "sessao", {"day_rule": "1loss", "min_pilares": 2}),
          "#259": ("BionicNQ #253 com iFVG ate 4 velas", "dol", "htf", {"wait": 4}),
          "#260": ("BionicNQ #255 com iFVG ate 4 velas", "dol", "sessao", {"wait": 4}),
          "#261": ("BionicNQ #258 com iFVG ate 4 velas", "dol", "sessao", {"day_rule": "1loss", "min_pilares": 2, "wait": 4})}


def journal(r) -> dict:
    """Journal da trade, como o do Antonio no Notion: porque entrou, o que aconteceu, licao e nota. Regras fixas (IDEAS.md)."""
    up = r["side"] == 1
    lado = "Long" if up else "Short"
    zona = "discount" if up else "premium"
    pct = round(r["prem"] * 100)
    cond = isinstance(r["cond_tf"], str)
    bias = "a favor" if r["bias1h"] == r["side"] else "contra" if r["bias1h"] == -r["side"] else "neutro"
    ab = ("abaixo" if up else "acima") + (" das aberturas das 9:30/10:00" if r["sessao"].startswith("NY") else " das aberturas das 20:00/21:00")
    porque = (f"{lado} depois do sweep do {r['liq']} ({r['sweep_pts']:.2f} pts para la do nivel), em {zona} ({pct}% do range das ultimas 24h) "
              f"e {ab} (time {zona}). " + (f"Condicao: tocou um FVG de {r['cond_tf']} e respeitou-o. " if cond else "Sem condicao de 15m+ (setup de sessao). ")
              + f"Confirmacao: iFVG de 1m com displacement de {r['disp']:.1f}x a media. Bias de 1h {bias}. "
              f"Alvo: {r['alvo']} a {r['rr_alvo']:.2f}R" + (" (liquidez com iguais por perto)." if r["lr"] else ".")
              + f" Entrada {r['min_sessao']} min depois da abertura da sessao.")
    mot = {"TP": "Bateu o TP", "SL": "Foi ao SL", "tempo": "Saiu por tempo (12:00 / 03:00 NY)"}[r["motivo"]]
    aconteceu = f"{mot} com {r['R']:+.2f}R. Chegou a +{r['mfe']:.2f}R a favor e -{r['mae']:.2f}R contra; durou {int(r['minutos'])} min."
    if r["motivo"] == "TP":
        causa, licao = "limpa", "Setup a funcionar: sweep, confirmacao e alvo na liquidez." + (" Mesmo contra o bias de 1h." if bias == "contra" else "")
    elif r["motivo"] == "SL" and r["mfe"] < 0.3:
        causa = "falsa partida"
        licao = "O preco nunca andou a favor: a confirmacao falhou logo." + (" Estava contra o bias de 1h." if bias == "contra" else "") + (" Sem condicao de 15m+." if not cond else "")
    elif r["motivo"] == "SL" and r["mfe"] >= 0.7:
        causa = "devolveu o lucro"
        licao = f"Chegou a +{r['mfe']:.2f}R e voltou ao stop: um BE ou parcial a 1R tinha salvo esta trade."
    elif r["motivo"] == "SL":
        causa, licao = "perda normal", "Andou pouco a favor e foi ao stop: perda dentro do normal do setup."
    elif r["R"] > 0:
        causa, licao = "lucro por tempo", f"Com lucro mas sem chegar ao alvo ({r['rr_alvo']:.2f}R): o alvo estava longe para a sessao."
    else:
        causa, licao = "sem forca", "Nao andou ate ao fim da sessao: faltou o 'delivery' para a liquidez."
    pil = int(cond) + int(bias == "a favor") + int(not r["lr"])
    nota = "A" if pil >= 3 else "B" if pil == 2 else "C"
    return {"porque": porque, "aconteceu": aconteceu, "causa": causa, "licao": licao, "nota": nota,
            "pilares": f"{pil}/3 (condicao 15m+, bias de 1h a favor, alvo sem iguais)"}


def main():
    os.makedirs(os.path.join(OUT, "c"), exist_ok=True)
    nq = load_fut1m("nq", "dev", adjusted=True)
    raw = load_fut1m("nq", "dev", adjusted=False)
    adj = (nq["close"] - raw["close"]).round(2)
    rows = []
    for num, (_, mode, setup, *kw) in STRATS.items():
        tr = backtest_bionic(nq, FUT_COST["nq"], tp_mode=mode, setup=setup, **(kw[0] if kw else {}))
        tr["num"] = num
        rows.append(tr)
    tr = pd.concat(rows, ignore_index=True)
    w0 = pd.concat([tr["liq_t"], tr["cond_t"] - pd.Timedelta(minutes=60), tr["sweep_t"] - pd.Timedelta(hours=3)], axis=1).max(axis=1)
    tr["w0"] = pd.concat([w0, tr["sweep_t"] - pd.Timedelta(minutes=90)], axis=1).min(axis=1)
    tr["cond_t"] = tr["cond_t"].where(tr["cond_tf"].notna(), tr["sweep_t"])
    tr["w1"] = tr["exit_time"] + pd.Timedelta(minutes=30)
    tr = tr.sort_values("w0").reset_index(drop=True)
    spans, ids, end = [], [], None
    for a, b in zip(tr["w0"], tr["w1"]):
        if end is None or a > end:
            spans.append([a, b]); end = b
        else:
            end = max(end, b); spans[-1][1] = end
        ids.append(len(spans) - 1)
    tr["win"] = ids
    files = {}
    for k, (a, b) in enumerate(spans):
        seg = raw[(raw.index >= a) & (raw.index <= b)]
        t0 = int(seg.index[0].timestamp())
        bars = [[int((ts.timestamp() - t0) // 60), int(round(o * 4)), int(round(h * 4)), int(round(l * 4)), int(round(c * 4))]
                for ts, o, h, l, c in zip(seg.index, seg["open"], seg["high"], seg["low"], seg["close"])]
        files.setdefault(a.strftime("%Y-%m"), {})[str(k)] = {"t0": t0, "b": bars}
    for m, d in files.items():
        with open(os.path.join(OUT, "c", f"{m}.json"), "w") as f:
            json.dump(d, f, separators=(",", ":"))
    ts = lambda x: int(pd.Timestamp(x).timestamp())
    ctx = Contexto(nq)
    recs = []
    for i, r in tr.iterrows():
        a = float(adj.get(r["entry_time"], 0.0))
        kw = STRATS[r["num"]][3] if len(STRATS[r["num"]]) > 3 else {}
        j = journal(r)
        modelo = (f"BionicNQ: sweep de liquidez ({'de sessao' if STRATS[r['num']][2] == 'sessao' else 'com condicao: FVG de 15m/30m/1h tocado'}) -> "
                  f"iFVG de 1m com displacement >= 1.5x ate {kw.get('wait', 30)} velas depois do sweep -> entrada no fecho. Stop no extremo do sweep. "
                  + ("Alvo: liquidez do outro lado (draw on liquidity)." if STRATS[r["num"]][1] == "dol" else "Alvo: 1R-2R.")
                  + (" Maximo 1 loss por dia; so notas A/B." if kw.get("day_rule") == "1loss" else " 1 trade por dia."))
        fic = ficha(ctx, r, a, j["porque"], modelo, FUT_COST["nq"])
        p = lambda v: None if v is None or pd.isna(v) else round(float(v) - a, 2)
        up = r["side"] == 1
        recs.append({
            "id": i, "num": r["num"], "nome": STRATS[r["num"]][0], "lado": "long" if up else "short", "sessao": r["sessao"],
            "R": round(float(r["R"]), 3), "be": False, "entrada_t": ts(r["entry_time"]), "saida_t": ts(r["exit_time"]),
            "entrada": p(r["ent"]), "sl": p(r["sl"]), "tp": p(r["tp"]), "saida": p(r["saida"]), "be_nivel": None,
            "risco": round(float(r["risk_pts"]), 2), "janela": int(r["win"]), "mes": spans[r["win"]][0].strftime("%Y-%m"),
            "from_t": ts(r["w0"]), "nota": f"liquidez varrida: {r['liq']} · condicao: {('FVG ' + r['cond_tf']) if isinstance(r['cond_tf'], str) else 'nenhuma'} · alvo: {r['alvo']}" + (" (iguais)" if r["lr"] else ""),
            "zones": ([[ts(r["cond_t"]) - {"15m": 2700, "30m": 5400, "1h": 10800}[r["cond_tf"]], ts(r["entry_time"]), p(r["cond_lo"]), p(r["cond_hi"]),
                        "FVG " + r["cond_tf"] + " (condicao)", "o"]] if isinstance(r["cond_tf"], str) else [])
                     + [[ts(r["ifvg_t"]) - 120, ts(r["entry_time"]), p(r["ifvg_lo"]), p(r["ifvg_hi"]), "iFVG 1m", "p"]],
            "journal": j, "ficha": fic,
            "lines": [[ts(r["liq_t"]), ts(r["sweep_t"]), p(r["liq_px"]), r["liq"] + " (liquidez)"]],
            "marks": [[ts(r["sweep_t"]), "sweep", "#ff9800", "arrowDown" if not up else "arrowUp", "aboveBar" if not up else "belowBar"],
                      [ts(r["wick_t"]), "wick", "#9c27b0", "circle", "aboveBar" if not up else "belowBar"]],
        })
    recs.sort(key=lambda x: (x["entrada_t"], x["num"]))
    with open(os.path.join(OUT, "trades.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in recs) + "\n]\n")
    print(len(recs), "trades,", len(spans), "janelas")


if __name__ == "__main__":
    main()
