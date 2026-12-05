"""
Demo SIMULADA do NQ (conta 5 do painel, #D5) - pedido do Antonio, 2026-12-02. Nenhuma ordem real, nenhum broker.

Precos: Yahoo Finance NQ=F (futuro do contrato da frente, ~10 min de atraso, gratis). Corre no GitHub Actions
(.github/workflows/nq-paper.yml). Em cada corrida REPETE o backtest com os precos mais recentes e espelha no Supabase as
trades com entrada depois de START: assim a demo decide exatamente como o backtest (mesmo codigo, entradas no fecho/abertura
das velas), so que com dados novos. O atraso do Yahoo so atrasa a hora a que a trade aparece no painel, nao o preco.

Estrategias (cada uma com 1% de risco = 1000 USD numa conta de 100 000):
  * C22 (SUMMARY.md): rsi2-dip-d, #42 ibs-cash-1h, down3-d, ibs-bear-d, double7-d; 1 trade de cada vez; paragem do mes a -3%.
  (2026-12-02 23:58, pedido do Antonio: SO a C22. As funcoes bionic_trades/cont_trades ficam no ficheiro mas nao correm.)
Uso: BT_WRITE_TOKEN=... python live/nq_paper.py   (sem token so imprime o que faria)
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sr import supa  # noqa: E402
from sr.bionic import backtest_bionic  # noqa: E402
from sr.continuacao import backtest_cont  # noqa: E402
from sr.data import SPEC  # noqa: E402
from sr.swing import FUT_COST, run_positions  # noqa: E402
from sr.swing_ideas import IDEAS  # noqa: E402

START = pd.Timestamp(os.environ.get("NQ_START", "2026-12-02T15:30:00Z"))   # a demo so conta trades depois disto
START285 = pd.Timestamp("2026-12-03T12:40:00Z")   # #285 entrou na demo a 2026-12-03 (pedido do Antonio)
CONTA, SALDO0, RISCO_USD, USD_PONTO = 5, 100_000.0, 1000.0, 20.0           # NQ: 20 USD por ponto (MNQ = 2)
C22 = ["rsi2-dip-d", "ibs-cash-1h", "down3-d", "ibs-bear-d", "double7-d"]
FONTE = "Yahoo NQ=F (~10 min de atraso)"


def yahoo(interval: str, rng: str) -> pd.DataFrame:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/NQ%3DF?interval={interval}&range={rng}&includePrePost=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (bottrading demo)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        j = json.load(r)["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    df = pd.DataFrame({k: q[k] for k in ("open", "high", "low", "close")},
                      index=pd.to_datetime(j["timestamp"], unit="s", utc=True)).dropna().astype(float)
    return df[~df.index.duplicated(keep="last")].sort_index()


def com_abertura(df: pd.DataFrame) -> pd.DataFrame:
    """A ultima vela ainda nao fechou: fica so com a abertura (o motor pode entrar nela, como no backtest)."""
    df = df.copy()
    o = df["open"].iloc[-1]
    df.iloc[-1] = [o, o, o, o]
    return df


def velas(df: pd.DataFrame, a, b, n_max: int = 400) -> list:
    if df.index.tz is None:   # velas diarias (datas sem fuso)
        nv = lambda t: pd.Timestamp(t).tz_convert("UTC").tz_localize(None) if pd.Timestamp(t).tzinfo else pd.Timestamp(t)
        a, b = nv(a), nv(b)
    seg = df[(df.index >= a) & (df.index <= b)].tail(n_max)
    return [[int(t.timestamp()), round(o, 2), round(h, 2), round(l, 2), round(c, 2)]
            for t, o, h, l, c in zip(seg.index, seg["open"], seg["high"], seg["low"], seg["close"])]


# ---------------------------------------------------------------- C22
def c22_trades(d1: pd.DataFrame, h1: pd.DataFrame) -> list[dict]:
    todas = []
    for ideia in C22:
        fn, tf, st, tp, mh = IDEAS[ideia]
        b = d1 if tf == "1d" else h1
        tr, cur = run_positions(b, fn(b), st, SPEC["nq"]["cost_pts"], FUT_COST["nq"], tp, mh, return_open=True)
        for t in tr.itertuples():
            todas.append({"ideia": ideia, "tf": tf, "t0": t.time, "t1": t.exit, "side": int(t.dir), "ent": t.entry_px, "sl": t.stop_px,
                          "tp": t.tp_px, "saida": t.exit_px, "R": float(t.R_fut), "risco": t.risk_pts})
        if cur is not None:
            todas.append({"ideia": ideia, "tf": tf, "t0": cur["t"], "t1": None, "side": int(cur["d"]), "ent": cur["entry"],
                          "sl": cur["stop0"], "tp": cur["tp"] if tp > 0 else None, "saida": None, "R": None, "risco": cur["risk"]})
    utc = lambda t: pd.Timestamp(t).tz_localize("UTC") if pd.Timestamp(t).tzinfo is None else pd.Timestamp(t).tz_convert("UTC")
    for x in todas:
        x["t0"], x["t1"] = utc(x["t0"]), (utc(x["t1"]) if x["t1"] is not None else None)
    todas = [x for x in todas if x["t0"] >= START]
    todas.sort(key=lambda x: (x["t0"], C22.index(x["ideia"])))
    keep, aberta, fechadas = [], None, []
    for x in todas:   # regras da carteira C22: 1 trade de cada vez, paragem do mes a -3%
        if aberta is not None and aberta["t1"] is not None and aberta["t1"] <= x["t0"]:
            fechadas.append(aberta)
            aberta = None
        if aberta is not None:
            continue
        if sum(f["R"] for f in fechadas if (f["t1"].year, f["t1"].month) == (x["t0"].year, x["t0"].month)) <= -3:
            continue
        keep.append(x)
        aberta = x
    rows = []
    for x in keep:
        src = d1 if x["tf"] == "1d" else h1
        dt = pd.Timedelta(days=40) if x["tf"] == "1d" else pd.Timedelta(hours=60)
        fim = x["t1"] if x["t1"] is not None else pd.Timestamp(src.index[-1])
        fim = fim.tz_localize("UTC") if fim.tzinfo is None else fim
        motivo = None
        if x["t1"] is not None:
            motivo = "stop" if abs(x["saida"] - x["sl"]) < 1e-6 else "alvo" if x["tp"] and abs(x["saida"] - x["tp"]) < 1e-6 else "sinal de saida ou tempo"
        porque = {"rsi2-dip-d": "RSI(2) diario em sobrevenda com o NQ acima da media de 200 dias",
                  "ibs-cash-1h": "IBS da sessao cash abaixo de 0.2 as 16:00 NY com o fecho acima da media de 200 dias (#42)",
                  "down3-d": "3 dias seguidos a descer dentro da tendencia de subida",
                  "ibs-bear-d": "IBS diario abaixo de 0.2 com o NQ abaixo da media de 200 dias (ressalto)",
                  "double7-d": "fecho no minimo de 7 dias acima da media de 200 dias"}[x["ideia"]]
        rows.append(_row(f"C22|{x['ideia']}|{x['t0'].isoformat()}", f"C22 {x['ideia']}", x["t0"], x["t1"], x["side"], x["ent"], x["sl"],
                         x["tp"], x["saida"], x["R"], motivo, x["risco"], x["tf"],
                         {"porque": f"Entrada da C22: {porque}. Stop a 3 ATR ({x['risco']:.1f} pontos), risco 1% da conta.",
                          "aconteceu": "" if x["t1"] is None else f"Saiu por {motivo} com {x['R']:+.2f}R."},
                         velas(src, x["t0"] - dt, fim + dt / 4)))
    return rows


# ---------------------------------------------------------------- #258 BionicNQ
def bionic_trades(m1: pd.DataFrame, num: str = "#258") -> list[dict]:
    from bionic_export import journal
    if num == "#258":
        tr = backtest_bionic(m1, FUT_COST["nq"], tp_mode="dol", setup="sessao", day_rule="1loss", min_pilares=2, return_open=True)
        nome = "#258 BionicNQ"
    else:   # #254: so para ver ao vivo (perde no backtest)
        tr = backtest_bionic(m1, FUT_COST["nq"], tp_mode="1r2r", setup="htf", return_open=True)
        nome = "#254 BionicNQ 1R-2R (ver ao vivo)"
    rows = []
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["entry_time"]).tz_convert("UTC")
        if t0 < START:
            continue
        t1 = pd.Timestamp(r["exit_time"]).tz_convert("UTC") if r["exit_time"] is not None and not pd.isna(r["exit_time"]) else None
        j = journal(r) if t1 is not None else {"porque": f"Sweep do {r['liq']}, iFVG de 1m com displacement {r['disp']:.1f}x; alvo {r['alvo']}.",
                                               "aconteceu": "Trade aberta."}
        motivo = None if t1 is None else {"TP": "alvo", "SL": "stop", "tempo": "tempo (fim da sessao)"}[r["motivo"]]
        modelo = ("BionicNQ: sweep de liquidez -> iFVG de 1m com displacement >= 1.5x -> entrada no fecho. Stop no extremo do sweep. "
                  + ("Alvo: liquidez do outro lado. Maximo 1 loss por dia; so notas A/B." if num == "#258" else "Alvo: 1R-2R. Condicao: FVG de 15m/30m/1h tocado."))
        j = {**j, **_ficha(m1, r, j["porque"], modelo, t1 is None)}
        rows.append(_row(f"{num}|{t0.isoformat()}", nome, t0, t1, int(r["side"]), r["ent"], r["sl"], r["tp"],
                         None if t1 is None else r["saida"], None if t1 is None else float(r["R"]), motivo, r["risk_pts"], "1m", j,
                         velas(m1, pd.Timestamp(r["sweep_t"]) - pd.Timedelta(minutes=90), (t1 or m1.index[-1]) + pd.Timedelta(minutes=30)),
                         zonas={"liq": [r["liq"], float(r["liq_px"])], "ifvg": [float(r["ifvg_lo"]), float(r["ifvg_hi"])],
                                "cond": [r["cond_tf"], float(r["cond_lo"]), float(r["cond_hi"])] if isinstance(r["cond_tf"], str) else None}))
    return rows


def cont_trades(m1: pd.DataFrame) -> list[dict]:
    """#250 continuacao do Antonio com BE (so para ver ao vivo; perde no backtest: -0.09R, ~3.4 trades/semana)."""
    tr = backtest_cont(m1, FUT_COST["nq"], use_be=True, return_open=True)
    rows = []
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["entry_time"]).tz_convert("UTC")
        if t0 < START:
            continue
        t1 = pd.Timestamp(r["exit_time"]).tz_convert("UTC") if r["exit_time"] is not None and not pd.isna(r["exit_time"]) else None
        lado = "Long" if r["side"] == 1 else "Short"
        porque = (f"{lado} de continuacao ({r['sessao']}): bias de 1h a favor, o preco voltou ao gap de 5m sponsored "
                  f"({r['gap_lo']:.2f}-{r['gap_hi']:.2f}) e inverteu um FVG de 1m com displacement. Stop para la da manipulacao "
                  f"({r['risk_pts']:.1f} pontos); BE quando tocar o 1.o gap de 5m contrario" + (f" ({r['be_lvl']:.2f})." if r["be_lvl"] else "."))
        modelo = ("Continuacao: gap de 5m sponsored a favor do bias de 1h -> recuo ao gap -> IFVG de 1m com displacement -> entrada no fecho. "
                  "Stop para la do gap/wick. Alvo: liquidez entre 1R e 2R, senao 1R. BE no 1.o gap de 5m contrario. Sai as 12:00 / 03:00 NY.")
        fic = _ficha(m1, r, porque, modelo, t1 is None)
        motivo = None
        if t1 is not None:
            motivo = "BE" if r["be"] and abs(r["saida"] - r["ent"]) < 1e-6 else "stop" if abs(r["saida"] - r["sl"]) < 1e-6 else \
                "alvo" if abs(r["saida"] - r["tp"]) < 1e-6 else "tempo (fim da sessao)"
        rows.append(_row(f"#250|{t0.isoformat()}", "#250 Continuacao + BE (ver ao vivo)", t0, t1, int(r["side"]), r["ent"], r["sl"], r["tp"],
                         None if t1 is None else r["saida"], None if t1 is None else float(r["R"]), motivo, r["risk_pts"], "1m",
                         {"porque": porque + " ATENCAO: no backtest 2019-2024 esta estrategia perde (-0.09R por trade); esta aqui so para ver ao vivo.",
                          "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {float(r['R']):+.2f}R.",
                          "estrutura": fic["estrutura"], "modelo": fic["modelo"], "obs": fic["obs"]},
                         velas(m1, pd.Timestamp(r["toque"]) - pd.Timedelta(minutes=90), (t1 or m1.index[-1]) + pd.Timedelta(minutes=30)),
                         zonas={"liq": None, "ifvg": None, "cond": ["5m", float(r["gap_lo"]), float(r["gap_hi"])]}))
    return rows


T285 = dict(use_be=True, gap_tfs=(15, 30, 60), filtro="estrutura", alvo_min=3.0, alvo_max=8.0, stop_mode="wick", sessoes="largas", max_dia=2)


def historico_1m(m1: pd.DataFrame, h1: pd.DataFrame) -> pd.DataFrame:
    """O Yahoo so da 7 dias de 1m. A estrutura (1h + diario com media de 20 dias) precisa de semanas: antes do 1m usa as velas de 1h
    como se fossem velas de 1m (so servem para a estrutura e niveis; as entradas so contam depois de START, ja dentro do 1m)."""
    antes = h1[h1.index < m1.index[0]][["open", "high", "low", "close"]].iloc[-24 * 60:]
    return pd.concat([antes, m1[["open", "high", "low", "close"]]]).sort_index()


def t285_trades(m1: pd.DataFrame, h1: pd.DataFrame) -> list[dict]:
    """#285 SMC (pedido do Antonio, 2026-12-03, so para ver ao vivo): gaps sponsored de 15m/30m/1h, IFVG de 1m, long e short so com o
    1h e o diario a favor, SL na wick, alvo na liquidez 3-8R, BE no 1.o gap contrario; NY 9:30-12:00, Asia 20:00-23:00, Londres 2:00-5:00."""
    mm = historico_1m(m1, h1)
    tr = backtest_cont(mm, FUT_COST["nq"], return_open=True, **T285)
    rows = []
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["entry_time"]).tz_convert("UTC")
        if t0 < START285:
            continue
        t1 = pd.Timestamp(r["exit_time"]).tz_convert("UTC") if r["exit_time"] is not None and not pd.isna(r["exit_time"]) else None
        lado = "Long" if r["side"] == 1 else "Short"
        porque = (f"{lado} SMC ({r['sessao']}): 1h e diario a favor, o preco voltou ao gap de {int(r['gap_tf'])}m sponsored "
                  f"({r['gap_lo']:.2f}-{r['gap_hi']:.2f}), fez a wick e voltou com displacement a inverter um FVG de 1m (IFVG). "
                  f"SL na wick ({r['risk_pts']:.1f} pontos); alvo {r['tp']:.2f} ({abs(r['tp'] - r['ent']) / r['risk_pts']:.1f}R)"
                  + (f"; BE (SL para a entrada) quando tocar {r['be_lvl']:.2f}." if r["be_lvl"] else "."))
        modelo = ("SMC continuacao (#285): gap sponsored de 15m/30m/1h a favor da estrutura de 1h e do diario -> recuo ao gap -> IFVG de 1m "
                  "com displacement -> entrada no fecho. SL na wick da manipulacao. Alvo: liquidez entre 3R e 8R (senao 3R). "
                  "BE no 1.o gap contrario. Ate 2 trades por dia; fecha as 12:00 NY e antes da abertura de NY.")
        fic = _ficha(mm, r, porque, modelo, t1 is None)
        motivo = None
        if t1 is not None:
            motivo = "BE" if abs(r["saida"] - r["ent"]) < 1e-6 else "stop" if abs(r["saida"] - r["sl"]) < 1e-6 else \
                "alvo" if abs(r["saida"] - r["tp"]) < 1e-6 else "tempo (fim da sessao)"
        rows.append(_row(f"#285|{t0.isoformat()}", "#285 SMC 3-8R (ver ao vivo)", t0, t1, int(r["side"]), r["ent"], r["sl"], r["tp"],
                         None if t1 is None else r["saida"], None if t1 is None else float(r["R"]), motivo, r["risk_pts"], "1m",
                         {"porque": porque + " ATENCAO: nao passa o criterio (2019-2026: +0.03R por trade, win 22%, 2019-2021 negativos); "
                                     "esta na demo so para ver ao vivo.",
                          "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {float(r['R']):+.2f}R.",
                          "estrutura": fic["estrutura"], "modelo": fic["modelo"], "obs": fic["obs"]},
                         velas(m1, pd.Timestamp(r["toque"]) - pd.Timedelta(minutes=90), (t1 or m1.index[-1]) + pd.Timedelta(minutes=30)),
                         zonas={"liq": None, "ifvg": None, "cond": [f"{int(r['gap_tf'])}m", float(r["gap_lo"]), float(r["gap_hi"])]}))
    return rows


# ---------------------------------------------------------------- #431 carteira (pedido do Antonio, 2026-12-05 00:26)
START431 = pd.Timestamp("2026-12-05T00:30:00Z")
T429 = dict(regime200=True, so_long=True, sweep5=True, modelo_dol=True, bias_fvg1h=True, iguais=True, pd_filtro=False,
            gap_tfs=(5, 15, 30, 60), stop_mode="wick", sessoes="largas", max_dia=2, dol_max=3.0, max_risk=80.0)


def historico_59(m1: pd.DataFrame, h1: pd.DataFrame) -> pd.DataFrame:
    """Como historico_1m, mas com ~300 dias de 1h (o regime precisa de 200 fechos das 16:00) e cada vela de 1h marcada no seu
    ultimo minuto (HH:59): assim o fecho da vela das 15:00 conta como o fecho das 16:00 (vela das 15:59), como no backtest de 1m."""
    antes = h1[h1.index < m1.index[0]][["open", "high", "low", "close"]].iloc[-24 * 300:].copy()
    antes.index = antes.index + pd.Timedelta(minutes=59)
    antes = antes[antes.index < m1.index[0]]
    return pd.concat([antes, m1[["open", "high", "low", "close"]]]).sort_index()


def t431_trades(m1: pd.DataFrame, h1: pd.DataFrame) -> list[dict]:
    """#431 (passa o criterio 2019-2026: t 3.86, +0.088R, 5 trades/semana, win 52%, +23%/ano; inflacionada pela escolha da perna SMC).
    3 pernas, cada uma 1 trade de cada vez e 1% de risco: noite com regime, IBS sem regime (#321), SMC so longs a favor do regime (#429)."""
    from sr.intra_ideas import noite_reg
    from sr.intraday import simular
    mm = historico_59(m1, h1)
    rows = []
    # perna 1: noite (16:00 -> 9:30) com regime
    tr = simular(mm, noite_reg(mm), FUT_COST["nq"], return_open=True)
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["t0"]).tz_convert("UTC")
        if t0 < START431:
            continue
        t1 = None if r["t1"] is None or pd.isna(r["t1"]) else pd.Timestamp(r["t1"]).tz_convert("UTC")
        motivo = None if t1 is None else ("stop" if r["motivo"] == "stop" else "abertura das 9:30 (fim da noite)")
        porque = (f"#431 noite: long no fecho das 16:00 NY com o NQ acima da media dos ultimos 200 fechos das 16:00 (regime de alta); "
                  f"sai na abertura das 9:30. Stop 0.5 ATR diario ({r['risco']:.1f} pontos), risco 1%.")
        rows.append(_row(f"#431n|{t0.isoformat()}", "#431/#438 noite (16:00-9:30)", t0, t1, 1, r["ent"], r["stop"], None, r["saida"],
                         None if t1 is None else float(r["R"]), motivo, r["risco"], "1m",
                         {"porque": porque, "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {float(r['R']):+.2f}R.",
                          "estrutura": "Deriva da noite: o retorno do NQ concentra-se fora da sessao cash (Lou, Polk e Skouras 2019).",
                          "modelo": "Entrada no fecho das 16:00 NY, saida na abertura das 9:30; so seg-qui, so em regime de alta.",
                          "obs": "Perna mais frequente da #431 (2019-2026: +0.060R por trade, win 55%, 2.75 por semana)."},
                         velas(m1, t0 - pd.Timedelta(hours=6), (t1 or m1.index[-1]) + pd.Timedelta(hours=1))))
    # perna 2: IBS da sessao cash < 0.2 as 16:00, sem regime (#321)
    fn, tf, st, tp, mh = IDEAS["nq-ibs-cash-allreg-1h"]
    tr, cur = run_positions(h1, fn(h1), st, SPEC["nq"]["cost_pts"], FUT_COST["nq"], tp, mh, return_open=True)
    utc = lambda t: pd.Timestamp(t).tz_localize("UTC") if pd.Timestamp(t).tzinfo is None else pd.Timestamp(t).tz_convert("UTC")
    lst = [(utc(t.time), utc(t.exit), int(t.dir), t.entry_px, t.stop_px, t.exit_px, float(t.R_fut), t.risk_pts) for t in tr.itertuples()]
    if cur is not None:
        lst.append((utc(cur["t"]), None, int(cur["d"]), cur["entry"], cur["stop0"], None, None, cur["risk"]))
    for (t0, t1, d, ent, sl, sai, R, risco) in lst:
        if t0 < START431:
            continue
        motivo = None if t1 is None else ("stop" if abs(sai - sl) < 1e-6 else "IBS > 0.7 as 16:00 ou 115 velas")
        rows.append(_row(f"#431i|{t0.isoformat()}", "#431/#438 IBS 16:00", t0, t1, d, ent, sl, None, sai, R, motivo, risco, "1h",
                         {"porque": f"#431 IBS: a sessao cash fechou no fundo do seu range (IBS < 0.2) as 16:00 NY: compra a queda. "
                                    f"Stop 3 ATR de 1h ({risco:.1f} pontos), risco 1%.",
                          "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {R:+.2f}R."},
                         velas(h1, t0 - pd.Timedelta(hours=60), (t1 or utc(h1.index[-1])) + pd.Timedelta(hours=15))))
    # perna 3: SMC so longs a favor do regime (#429)
    tr = backtest_cont(mm, FUT_COST["nq"], return_open=True, **T429)
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["entry_time"]).tz_convert("UTC")
        if t0 < START431:
            continue
        t1 = pd.Timestamp(r["exit_time"]).tz_convert("UTC") if r["exit_time"] is not None and not pd.isna(r["exit_time"]) else None
        motivo = None
        if t1 is not None:
            motivo = "stop" if abs(r["saida"] - r["sl"]) < 1e-6 else "alvo (DOL)" if abs(r["saida"] - r["tp"]) < 1e-6 else "tempo (fim da sessao)"
        porque = (f"#431 SMC long ({r['sessao']}): regime de alta, stophunt de um fundo de 5m dentro do gap sponsored de {int(r['gap_tf'])}m "
                  f"({r['gap_lo']:.2f}-{r['gap_hi']:.2f}), displacement + IFVG de 1m. SL na wick ({r['risk_pts']:.1f} pontos); "
                  f"alvo no DOL {r['tp']:.2f} ({abs(r['tp'] - r['ent']) / r['risk_pts']:.1f}R).")
        modelo = ("SMC #429: bias do FVG de 1h, so longs com o NQ acima da media de 200 fechos das 16:00; key level = gap sponsored de "
                  "5m/15m/30m/1h; stophunt de um fundo de 5m; IFVG de 1m com displacement; DOL = liquidez ou relative equal highs a 1R-3R.")
        fic = _ficha(mm, r, porque, modelo, t1 is None)
        rows.append(_row(f"#431s|{t0.isoformat()}", "#431 SMC long", t0, t1, 1, r["ent"], r["sl"], r["tp"],
                         None if t1 is None else r["saida"], None if t1 is None else float(r["R"]), motivo, r["risk_pts"], "1m",
                         {"porque": porque, "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {float(r['R']):+.2f}R.",
                          "estrutura": fic["estrutura"], "modelo": fic["modelo"], "obs": fic["obs"]},
                         velas(m1, pd.Timestamp(r["toque"]) - pd.Timedelta(minutes=90), (t1 or m1.index[-1]) + pd.Timedelta(minutes=30)),
                         zonas={"liq": None, "ifvg": None, "cond": [f"{int(r['gap_tf'])}m", float(r["gap_lo"]), float(r["gap_hi"])]}))
    return rows


START438 = pd.Timestamp("2026-12-05T00:45:00Z")


def t438_tom(m1: pd.DataFrame, h1: pd.DataFrame) -> list[dict]:
    """#438 (pedido do Antonio, 2026-12-05 00:41): = noite com regime + IBS sem regime (partilhadas com a #431) + turn of the month
    com stop curto (#436): long na abertura das 16:00 do ultimo dia util do mes, sai na abertura das 16:00 do 3.o dia de negociacao
    do mes seguinte, stop 0.5 ATR diario. O ultimo dia util decide-se pelo calendario (o dia util seguinte ja e do mes seguinte)."""
    from sr.intra_ideas import _atr_d, _primeiro
    from sr.intraday import simular, tempo
    mm = historico_59(m1, h1)
    T = tempo(mm)
    o = mm["open"].to_numpy()
    a = _atr_d(mm, T)
    p16 = _primeiro(T["mins"], T["dia"], 960)
    ch = sorted(p16)
    x = ch[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    datas = pd.to_datetime(ch, unit=unid)
    sinais = []
    for k, d in enumerate(datas):
        if (d + pd.offsets.BDay(1)).month == d.month:
            continue
        i = p16[ch[k]]
        if not np.isfinite(a[i]):
            continue
        j = p16[ch[k + 3]] if k + 3 < len(ch) else len(o)   # ainda sem o 3.o dia do mes seguinte -> aberta
        sinais.append((i, 1, o[i], o[i] - 0.5 * a[i], float("nan"), j))
    tr = simular(mm, sinais, FUT_COST["nq"], return_open=True)
    rows = []
    for _, r in tr.iterrows():
        t0 = pd.Timestamp(r["t0"]).tz_convert("UTC")
        if t0 < START438:
            continue
        t1 = None if r["t1"] is None or pd.isna(r["t1"]) else pd.Timestamp(r["t1"]).tz_convert("UTC")
        motivo = None if t1 is None else ("stop" if r["motivo"] == "stop" else "16:00 do 3.o dia do mes")
        rows.append(_row(f"#438t|{t0.isoformat()}", "#438 virada do mes", t0, t1, 1, r["ent"], r["stop"], None, r["saida"],
                         None if t1 is None else float(r["R"]), motivo, r["risco"], "1m",
                         {"porque": f"#438 virada do mes: long no fecho das 16:00 NY do ultimo dia util do mes (entradas de dinheiro no "
                                    f"inicio do mes; Lakonishok e Smidt 1988). Stop 0.5 ATR diario ({r['risco']:.1f} pontos), risco 1%.",
                          "aconteceu": "" if t1 is None else f"Saiu por {motivo} com {float(r['R']):+.2f}R."},
                         velas(h1, t0 - pd.Timedelta(hours=60), (t1 or pd.Timestamp(h1.index[-1])) + pd.Timedelta(hours=10))))
    return rows


def _ficha(m1: pd.DataFrame, r, porque: str, modelo: str, aberta: bool) -> dict:
    """Porque da entrada, estrutura do mercado, entry model e observacao do Claude (sr/ficha.py), como na Revisao de trades."""
    from sr.ficha import Contexto, ficha
    ctx = _ficha.ctx if getattr(_ficha, "key", None) is m1 else None
    if ctx is None:
        ctx = Contexto(m1); _ficha.ctx, _ficha.key = ctx, m1
    t0 = int(pd.Timestamp(r["entry_time"]).timestamp())
    if aberta:
        est, _ = ctx.estrutura(t0, int(r["side"]), float(r["ent"]), 0.0)
        return {"porque": porque, "estrutura": est, "modelo": modelo, "obs": "Trade ainda aberta: a observacao aparece quando fechar."}
    return ficha(ctx, r, 0.0, porque, modelo, FUT_COST["nq"])


def _row(key, strategy, t0, t1, side, ent, sl, tp, saida, R, motivo, risco, tf, journal, vel, zonas=None) -> dict:
    qty = RISCO_USD / float(risco)   # USD por ponto (como as moedas: qty x variacao do preco = USD); MNQ = qty / 2
    return {"strategy": strategy, "status": "open" if t1 is None else "closed", "entry_time": t0.isoformat(),
            "entry_price": round(float(ent), 2), "stop": round(float(sl), 2), "tp": None if tp is None or pd.isna(tp) else round(float(tp), 2),
            "side": side, "qty": round(qty, 4), "fee_eur": round(FUT_COST["nq"] * qty, 2),
            "exit_time": "" if t1 is None else t1.isoformat(), "exit_price": "" if saida is None else round(float(saida), 2),
            "exit_reason": motivo, "pnl_eur": "" if R is None else round(R * RISCO_USD, 2), "r": "" if R is None else round(R, 3),
            "spec": {"key": key, "tf": tf, "fonte": FONTE, "journal": journal, "velas": vel, "zonas": zonas, "mnq": round(qty / 2, 1)}}


def ja_no_painel() -> dict:
    url = f"{supa.URL}/rest/v1/paper_positions?select=spec->>key,status&account=eq.{CONTA}"
    req = urllib.request.Request(url, headers={"apikey": supa.PUBLISHABLE, "Authorization": f"Bearer {supa.PUBLISHABLE}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return {x["key"]: x["status"] for x in json.load(r)}
    except Exception:
        return {}


def main():
    d1 = yahoo("1d", "5y")
    d1.index = d1.index.tz_convert("America/New_York").normalize().tz_localize(None)
    d1 = com_abertura(d1[d1.index.dayofweek < 5])
    h1 = com_abertura(yahoo("60m", "730d"))
    m1 = yahoo("1m", "7d").iloc[:-1]
    rows = c22_trades(d1, h1) + t285_trades(m1, h1) + t431_trades(m1, h1) + t438_tom(m1, h1)   # C22 + #285 + #431 + #438 (2026-12-05)
    fechadas = [r for r in rows if r["status"] == "closed"]
    saldo = SALDO0 + sum(float(r["pnl_eur"]) for r in fechadas)
    print(f"{len(rows)} trades desde {START} ({len(fechadas)} fechadas), saldo {saldo:,.2f} USD; ultimo 1m {m1.index[-1]}")
    # info de mercado para o painel (Conta demo > #D5): ultimo preco, variacao do dia e o que cada estrategia esta a fazer
    hoje = d1.index[-1]
    abertas = {r["strategy"]: r for r in rows if r["status"] == "open"}
    estado = [{"estrategia": f"C22 {i}", "agora": ("em trade desde " + abertas[f"C22 {i}"]["entry_time"][:16].replace("T", " ") + " UTC")
               if f"C22 {i}" in abertas else "sem sinal"} for i in C22]
    estado.append({"estrategia": "#285 SMC 3-8R (ver ao vivo)", "agora": "em trade" if "#285 SMC 3-8R (ver ao vivo)" in abertas else
                   "espera gap de 15m/30m/1h + IFVG de 1m a favor da estrutura: Londres 7:00-10:00, NY 14:30-17:00, Asia 01:00-04:00 (Lisboa)"})
    for nome, espera in (("#431/#438 noite (16:00-9:30)", "entra as 16:00 NY (21:00 Lisboa) seg-qui se o NQ estiver acima da media de 200 fechos"),
                         ("#431/#438 IBS 16:00", "entra as 16:00 NY se a sessao cash fechar no fundo do range (IBS < 0.2)"),
                         ("#431 SMC long", "espera stophunt + gap sponsored + IFVG de 1m, so longs em regime de alta")):
        estado.append({"estrategia": nome, "agora": "em trade" if nome in abertas else espera})
    px = float(m1["close"].iloc[-1])
    supa.set_state("nq_live", {"px": round(px, 2), "at": m1.index[-1].isoformat(), "abertura_dia": round(float(d1["open"].iloc[-1]), 2),
                               "fecho_ontem": round(float(d1["close"].iloc[-2]), 2), "dia": str(hoje.date()), "fonte": FONTE,
                               "max_dia": round(float(m1[m1.index >= m1.index[-1].normalize()]["high"].max()), 2),
                               "min_dia": round(float(m1[m1.index >= m1.index[-1].normalize()]["low"].min()), 2),
                               "estrategias": estado, "corrida": pd.Timestamp.now(tz="UTC").isoformat()})
    antes = ja_no_painel()
    for r in rows:
        k, est = r["spec"]["key"], antes.get(r["spec"]["key"])
        lado = "LONG" if r["side"] == 1 else "SHORT"
        if est is None:
            supa.log_event("demo", f"#D5 NQ: {lado} {r['strategy']} a {r['entry_price']}",
                           [f"Stop {r['stop']}" + (f", alvo {r['tp']}" if r["tp"] else ""), f"{r['spec']['mnq']} MNQ = 1% da conta",
                            r["spec"]["journal"]["porque"], FONTE])
        if r["status"] == "closed" and est != "closed":
            supa.log_event("demo", f"#D5 NQ: fechou {r['strategy']} {float(r['r']):+.2f}R ({float(r['pnl_eur']):+,.0f} USD)",
                           [f"Motivo: {r['exit_reason']}", r["spec"]["journal"].get("aconteceu", ""), r["spec"]["journal"].get("licao", "")])
    if rows or not antes:
        ok = supa._rpc("nq_paper_sync", {"p_rows": rows, "p_balance": round(saldo, 2)})
        print("painel:", "ok" if ok else "sem token / falhou")


if __name__ == "__main__":
    main()
