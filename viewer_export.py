"""Exporta as trades do NQ (#249-#252, #262-#264) e as velas de 1m a volta de cada uma para o visualizador (estilo TradingView).

Uso: python viewer_export.py <pasta de saida>
Cria trades.json (uma linha por trade) e c/<AAAA-MM>.json (velas de 1m por janela de sessao). Precos REAIS do contrato
da frente (como o NQ1! do TradingView), nao os ajustados que o backtest usa (a diferenca e constante dentro da janela).
"""
import json
import os
import sys

import pandas as pd

from sr.continuacao import backtest_cont
from sr.data import load_fut1m
from sr.ficha import Contexto, ficha, _ny
from sr.discricao import Discricao
from sr.swing import FUT_COST

STRATS = {
    "#249": ("Continuacao", dict()),
    "#250": ("Continuacao + BE no gap de 5m", dict(use_be=True)),
    "#251": ("Continuacao + ES a confirmar", "es"),
    "#252": ("Continuacao + stop no fim da wick", dict(stop_mode="wick")),
    "#262": ("Continuacao + sweep de liquidez real", dict(liq_sweep=True)),
    "#263": ("Continuacao + BE na liquidez real", dict(use_be=True, be_mode="liq")),
    "#264": ("Continuacao + sweep + BE na liquidez real", dict(liq_sweep=True, use_be=True, be_mode="liq")),
    "#265": ("Continuacao + BE, sem saida por tempo (BE a hora de fecho)", dict(use_be=True, time_exit="be")),
    "#266": ("Continuacao + BE, sem saida por tempo (BE em consolidacao)", dict(use_be=True, time_exit="cons")),
    "#267": ("Continuacao + BE so em gap de 5m sponsored", dict(use_be=True, be_mode="gap5s")),
    "#268": ("Continuacao + BE, so com 1h e diario a favor", dict(use_be=True, filtro="estrutura")),
    "#269": ("Continuacao + BE, long em discount / short em premium", dict(use_be=True, filtro="premium")),
    "#270": ("Continuacao + BE, estrutura a favor, so NY", dict(use_be=True, filtro="estrutura", so_ny=True)),
    "#271": ("Continuacao + BE so a +1R", dict(use_be=True, be_mode="1r")),
    "#272": ("Continuacao com gaps de 15m/30m/1h (sem 5m)", dict(use_be=True, gap_tfs=(15, 30, 60))),
    "#273": ("Continuacao combinada: gaps 15m/30m/1h, so longs, estrutura a favor, alvo 2-4R",
             dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0)),
    "#274": ("#273 com BE so com gap de 5m sponsored a favor",
             dict(use_be=True, be_mode="spons5", gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0)),
    "#275": ("#250 com BE so com gap de 5m sponsored a favor", dict(use_be=True, be_mode="spons5")),
    "#276": ("#273 com SL na wick da estrutura", dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura",
                                                       alvo_min=2.0, alvo_max=4.0, stop_mode="wick")),
    "#277": ("#276 com parcial: metade a +1R, SL para a entrada", dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura",
                                                                     alvo_min=2.0, alvo_max=4.0, stop_mode="wick", parcial=1.0)),
    "#278": ("#276 + discricao (nao choppy, volume >= normal, sem liquidez colada ao SL)",
             dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", discricao=True)),
    "#279": ("#272 + discricao", dict(use_be=True, gap_tfs=(15, 30, 60), discricao=True)),
    "#280": ("#276 com janelas maiores (NY ate 12:00, Asia ate 23:00, Londres) e 2 por dia",
             dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", sessoes="largas", max_dia=2)),
    "#281": ("#280 com shorts quando a estrutura esta em baixa",
             dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=2.0, alvo_max=4.0, stop_mode="wick", sessoes="largas", max_dia=2)),
    "#282": ("#276 com stops relativos ao ATR", dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=2.0,
                                                     alvo_max=4.0, stop_mode="wick", escala="atr")),
    "#283": ("#281 com stops relativos ao ATR", dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=2.0, alvo_max=4.0,
                                                     stop_mode="wick", sessoes="largas", max_dia=2, escala="atr")),
    "#284": ("#276 com alvos 3-8R", dict(use_be=True, gap_tfs=(15, 30, 60), so_long=True, filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick")),
    "#285": ("#281 com alvos 3-8R", dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick",
                                        sessoes="largas", max_dia=2)),
    "#286": ("#285 com parcial a +1R", dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick",
                                           sessoes="largas", max_dia=2, parcial=1.0)),
    "#287": ("#285 com alvo 1:1 e sem BE", dict(use_be=False, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=1.0, alvo_max=1.0, tp_default=1.0,
                                               stop_mode="wick", sessoes="largas", max_dia=2)),
    "#288": ("Modelo bias -> DOL -> key level (discount/premium) -> manipulacao -> IFVG", dict(modelo_dol=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#289": ("#288 com BE", dict(modelo_dol=True, use_be=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#290": ("#288 com SL alem do key level e DOL ate 2.5R", dict(modelo_dol=True, gap_tfs=(15, 30, 60), stop_mode="gap", sessoes="largas", max_dia=2, dol_max=2.5)),
    "#291": ("#288 + gaps de 15m+ tambem como DOL", dict(modelo_dol=True, dol_gaps=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#292": ("#291 sem filtro discount/premium", dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#293": ("#292 com qualquer gap de 15m+ como key level", dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#294": ("#293 com SL alem do key level", dict(modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="gap", sessoes="largas", max_dia=2)),
    "#295": ("#293 so shorts", dict(so_short=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#296": ("#293 so contra a vela diaria de ontem", dict(contra_ontem=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#297": ("#291 so contra a vela diaria de ontem", dict(contra_ontem=True, modelo_dol=True, dol_gaps=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2)),
    "#298": ("SL protegido (CHoCH de 5m) + DOL seguro 1R-3R", dict(dol_max=3.0, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0)),
    "#299": ("#298 so contra a vela de ontem", dict(dol_max=3.0, contra_ontem=True, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0)),
    "#300": ("#298 com DOL 1R-2R", dict(dol_max=2.0, modelo_dol=True, dol_gaps=True, pd_filtro=False, key_todos=True, gap_tfs=(15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, entrada="m5", wait=120, max_risk=80.0)),
    "#304": ("Gap 5m+ sponsored + stophunt de 5m + DOL (equal highs) 1R-3R", dict(sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0)),
    "#305": ("#304 sem stophunt", dict(modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0)),
    "#306": ("#285 com gaps de 5m sponsored", dict(use_be=True, gap_tfs=(5, 15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2)),
    "#307": ("#304 com tolerancia do gap (25 por cento da altura)", dict(tol_gap="gap", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0)),
    "#308": ("#304 com tolerancia do gap (2 por cento do ATR)", dict(tol_gap="atr", sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False, gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0)),
    "#309": ("#306 com tolerancia do gap (25 por cento da altura)", dict(tol_gap="gap", use_be=True, gap_tfs=(5, 15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2)),
}


def main(out: str) -> None:
    os.makedirs(os.path.join(out, "c"), exist_ok=True)
    nq = load_fut1m("nq", "dev", adjusted=True)
    raw = load_fut1m("nq", "dev", adjusted=False)
    es = load_fut1m("es", "dev", adjusted=True)
    adj = (nq["close"] - raw["close"]).round(2)
    rows = []
    for num, (name, kw) in STRATS.items():
        kw = dict(es=es) if kw == "es" else kw
        tr = backtest_cont(nq, FUT_COST["nq"], **kw)
        tr["num"] = num
        rows.append(tr)
    tr = pd.concat(rows, ignore_index=True)
    # janela de velas: do gap (ou 90 min antes do toque) ate 30 min depois da saida
    w0 = pd.concat([tr["gap_t"] - pd.Timedelta(minutes=30), tr["toque"] - pd.Timedelta(minutes=60)], axis=1).min(axis=1)
    tr["w0"] = pd.concat([w0, tr["toque"] - pd.Timedelta(hours=4)], axis=1).max(axis=1)
    tr["w1"] = tr["exit_time"] + pd.Timedelta(minutes=30)
    # junta janelas que se sobrepoem (mesma sessao, estrategias diferentes)
    tr = tr.sort_values("w0").reset_index(drop=True)
    wid, cur_end, ids = -1, None, []
    spans = []
    for w0, w1 in zip(tr["w0"], tr["w1"]):
        if cur_end is None or w0 > cur_end:
            wid += 1
            spans.append([w0, w1])
            cur_end = w1
        else:
            cur_end = max(cur_end, w1)
            spans[-1][1] = cur_end
        ids.append(wid)
    tr["win"] = ids
    files = {}
    for k, (w0, w1) in enumerate(spans):
        seg = raw[(raw.index >= w0) & (raw.index <= w1)]
        t0 = int(seg.index[0].timestamp())
        bars = [[int((ts.timestamp() - t0) // 60), int(round(o * 4)), int(round(h * 4)), int(round(l * 4)), int(round(c * 4))]
                for ts, o, h, l, c in zip(seg.index, seg["open"], seg["high"], seg["low"], seg["close"])]
        month = w0.strftime("%Y-%m")
        files.setdefault(month, {})[str(k)] = {"t0": t0, "b": bars}
    for month, d in files.items():
        with open(os.path.join(out, "c", f"{month}.json"), "w") as f:
            json.dump(d, f, separators=(",", ":"))

    def px(v, a):
        return None if v is None or pd.isna(v) else round(float(v) - a, 2)

    ctx = Contexto(nq)
    MOD = {"#249": "", "#250": " BE quando toca o 1.o gap de 5m contrario.", "#251": " So com o ES no mesmo bias de 1h.",
           "#252": " Stop no fim da wick.", "#262": " So se a manipulacao varrer liquidez real.", "#263": " BE na 1.a liquidez real.",
           "#264": " So com sweep de liquidez real; BE na 1.a liquidez real.",
           "#265": " Sem saida por tempo: so TP ou SL; a hora de fecho da janela, se estiver em lucro, stop para a entrada.",
           "#266": " Sem saida por tempo: so TP ou SL; 30 min com range < 0.5R e em lucro -> stop para a entrada.",
           "#267": " BE so no 1.o gap de 5m contrario SPONSORED.", "#268": " BE no 1.o gap de 5m contrario. So entra com 1h e diario a favor.",
           "#269": " BE no 1.o gap de 5m contrario. Long so em discount, short so em premium (range de 24h).",
           "#270": " BE no 1.o gap de 5m contrario. So entra com 1h e diario a favor. So a sessao de NY 9:30.",
           "#271": " BE so quando a trade anda +1R a favor (sem BE se o alvo for 1R).",
           "#272": " Gaps de 15m, 30m e 1h em vez de 5m (zona de entrada e BE no 1.o gap contrario destes timeframes).",
           "#273": " Gaps de 15m/30m/1h, so longs, so com 1h e diario a favor; alvo na liquidez entre 2R e 4R (senao 2R).",
           "#274": " Gaps de 15m/30m/1h, so longs, estrutura a favor, alvo 2-4R. BE (SL para a entrada) so quando fecha um gap de 5m sponsored a favor com a trade a ganhar.",
           "#275": " BE (SL para a entrada) so quando fecha um gap de 5m sponsored a favor com a trade a ganhar.",
           "#276": " Gaps de 15m/30m/1h, so longs, estrutura a favor, alvo 2-4R, SL na wick da estrutura.",
           "#277": " Como o #276, mas fecha METADE a +1R e o SL da outra metade passa para a entrada (a zeros).",
           "#278": " Como o #276, e so entra se nao estiver choppy (CI < 50), com volume >= normal e sem 2+ niveis de liquidez colados ao SL.",
           "#279": " Como o #272, e so entra se nao estiver choppy (CI < 50), com volume >= normal e sem 2+ niveis de liquidez colados ao SL.",
           "#280": " Como o #276 com janelas NY 9:30-12:00, Asia 20:00-23:00 e Londres 2:00-5:00 (NY), ate 2 trades por dia.",
           "#281": " Como o #280, e tambem shorts quando o 1h e o diario estao em baixa.",
           "#282": " Como o #276, com o stop maximo 0.25x ATR diario e minimo max(4x custos, 0.04x ATR) em vez de pontos fixos.",
           "#283": " Como o #281, com o stop maximo 0.25x ATR diario e minimo max(4x custos, 0.04x ATR) em vez de pontos fixos.",
           "#284": " Como o #276, com alvo na liquidez entre 3R e 8R (senao 3R).",
           "#285": " Como o #281 (janelas largas, long e short com estrutura), com alvo na liquidez entre 3R e 8R (senao 3R).",
           "#286": " Como o #285, mas fecha metade a +1R e o SL da outra metade passa para a entrada.",
           "#287": " Como o #285, mas alvo fixo a 1R (1:1) e sem BE.",
           "#288": " Bias = estrutura de 1h; DOL = 1.a liquidez por tomar a >= 1R; key level = gap de 15m/30m/1h em discount (long) / premium (short) do range ate ao DOL; manipulacao + IFVG de 1m; alvo no DOL; SL na wick.",
           "#289": " Como o #288, com BE no 1.o gap contrario de 15m/30m/1h.",
           "#290": " Como o #288, com o SL para la do key level inteiro e so com o DOL entre 1R e 2.5R.",
           "#291": " Como o #288, mas o DOL tambem pode ser um gap de 15m/30m/1h por tocar (alvo no 1.o toque), o mais perto a >= 1R.",
           "#292": " Como o #291, sem exigir discount/premium: qualquer key level com entry model.",
           "#293": " Como o #292, com qualquer gap de 15m+ como key level (nao so os sponsored).",
           "#294": " Como o #293, com o SL para la do key level inteiro.",
           "#295": " Como o #293, so shorts.",
           "#296": " Como o #293, so trades contra a vela diaria de ontem (ontem subiu -> so shorts; desceu -> so longs).",
           "#297": " Como o #291, so trades contra a vela diaria de ontem.",
           "#298": " Bias estrutura 1h (longs e shorts), key level = gap 15m+; depois da manipulacao espera que o 5m feche para la do ultimo topo/fundo de 5m (CHoCH, vela com corpo forte): o fundo/topo da wick fica protegido e o SL vai la. DOL o mais perto a 1R-3R.",
           "#299": " Como o #298, so contra a vela diaria de ontem.",
           "#300": " Como o #298, com o DOL a 1R-2R.",
           "#304": " Bias do FVG de 1h, key level = gap sponsored de 5m/15m/30m/1h (sem filtro de estrutura); a manipulacao varre um fundo/topo de 5m das 2h antes (stophunt); IFVG de 1m com displacement; SL na wick (ate 80 pts); DOL = liquidez ou relative equal highs/lows a 1R-3R.",
           "#305": " Como o #304, sem exigir o stophunt.",
           "#306": " Como o #285, com os gaps de 5m sponsored de volta.",
           "#307": " Como o #304, mas o gap so morre num fecho de 5m mais de 25% da altura do gap para la dele (o stophunt pode fechar um pouco para la).",
           "#308": " Como o #304, mas o gap so morre num fecho de 5m mais de 2% do ATR diario para la dele.",
           "#309": " Como o #306, com a tolerancia do gap de 25% da altura."}
    recs = []
    for i, r in tr.iterrows():
        a = float(adj.get(r["entry_time"], 0.0))
        up = r["side"] == 1
        wk = nq.loc[r["wick"], "low" if up else "high"] - a
        porque = (f"Bias de 1h {'de alta (long)' if up else 'de baixa (short)'}. As {_ny(r['gap_t'])} NY ficou feito um gap de {int(r.get('gap_tf', 5))}m 'sponsored' "
                  f"a favor ({r['gap_lo'] - a:.2f}-{r['gap_hi'] - a:.2f}). As {_ny(r['toque'])} o preco voltou ao gap (manipulacao), fez a wick em "
                  f"{wk:.2f} as {_ny(r['wick'])} e voltou com uma vela de displacement que inverteu um FVG de 1m (IFVG). "
                  f"Entrada no fecho dessa vela a {r['ent'] - a:.2f}, sessao {r['sessao']}.")
        modelo = ("Continuacao: gap de 5m sponsored (corpo >= 1.5x a media) a favor do bias de 1h -> recuo ao gap ate 3h depois -> "
                  "IFVG de 1m com vela de displacement (>= 1.5x) -> entrada no fecho. Stop " +
                  ("no fim da wick." if r["num"] in ("#252", "#276", "#277", "#278", "#280", "#281", "#282", "#283", "#284", "#285", "#286", "#287", "#288", "#289", "#291", "#292", "#293", "#295", "#296", "#297", "#298", "#299", "#300", "#304", "#305", "#306", "#307", "#308", "#309") else "abaixo do gap/wick (1 pt).") +
                  (" Alvo: o DOL (1.a liquidez por tomar a >= 1R)." if r["num"] in ("#288", "#289", "#290", "#291", "#292", "#293", "#294", "#295", "#296", "#297", "#298", "#299", "#300", "#304", "#305", "#306", "#307", "#308", "#309") else " Alvo fixo a 1R (1:1)." if r["num"] == "#287" else " Alvo: liquidez entre 3R e 8R, senao 3R." if r["num"] in ("#284", "#285", "#286") else " Alvo: liquidez entre 2R e 4R, senao 2R." if r["num"] in ("#273", "#274", "#276", "#277", "#278", "#280", "#281", "#282", "#283", "#284", "#285", "#286", "#287", "#288", "#289", "#291", "#292", "#293", "#295", "#296", "#297", "#298", "#299", "#300", "#304", "#305", "#306", "#307", "#308", "#309") else " Alvo: liquidez entre 1R e 2R, senao 1R.") + ("" if r["num"] in ("#265", "#266") else " Sai as 12:00 / 03:00 NY.") + MOD.get(r["num"], ""))
        fic = ficha(ctx, r, a, porque, modelo, FUT_COST["nq"])
        if "chop" in r and pd.notna(r.get("chop")):   # discricao (2026-12-03): volume, choppiness, liquidez a volta do SL/alvo
            fic["estrutura"] += " " + Discricao.texto({k: r[k] for k in ("rvol", "chop", "resist", "iman_sl")})
        recs.append({
            "id": i, "num": r["num"], "nome": STRATS[r["num"]][0], "lado": "long" if r["side"] == 1 else "short",
            "sessao": r["sessao"], "R": round(float(r["R"]), 3), "be": bool(r["be"]),
            "entrada_t": int(r["entry_time"].timestamp()), "saida_t": int(r["exit_time"].timestamp()),
            "toque_t": int(r["toque"].timestamp()), "wick_t": int(r["wick"].timestamp()), "gap_t": int(r["gap_t"].timestamp()),
            "entrada": px(r["ent"], a), "sl": px(r["sl"], a), "tp": px(r["tp"], a), "saida": px(r["saida"], a),
            "gap_tf": int(r.get("gap_tf", 5)),
            "be_t": None if pd.isna(r.get("be_t")) else int(r["be_t"] // 10 ** 9),
            "be_nivel": px(r["be_lvl"], a), "gap_lo": px(r["gap_lo"], a), "gap_hi": px(r["gap_hi"], a),
            "risco": round(float(r["risk_pts"]), 2), "janela": int(r["win"]), "mes": spans[r["win"]][0].strftime("%Y-%m"),
            "ficha": fic,
        })
    recs.sort(key=lambda x: (x["entrada_t"], x["num"]))
    with open(os.path.join(out, "trades.json"), "w") as f:
        f.write("[\n" + ",\n".join(json.dumps(x, separators=(",", ":"), ensure_ascii=False) for x in recs) + "\n]\n")
    print(len(recs), "trades,", len(spans), "janelas,", len(files), "meses")


if __name__ == "__main__":
    main(sys.argv[1])
