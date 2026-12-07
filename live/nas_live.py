"""
#D6 NAS100 - a carteira #511 na conta DEMO da Capital.com (pedido do Antonio, 2026-12-05). Ordens reais, mas so na demo.

Como decide: a cada minuto junta o historico de 1m do CFD NAS100 (Dukascopy no repo + velas da Capital.com guardadas em
data/live/) e REPETE o backtest da #511 (as mesmas funcoes de sr/intra_ideas.py e sr/swing_ideas.py, o mesmo juntar com
no maximo 3 trades abertas). As trades com entrada depois de START que o backtest diz estarem abertas sao abertas na Capital.com
(com o stop do backtest ja no broker); quando o backtest as fecha (tempo, saida do sinal), o bot fecha-as no broker.
Uma entrada so e executada se tiver no maximo MAX_ATRASO minutos; senao fica registada como "perdida".
tests/test_nas_live.py obriga o motor a decidir igual ao backtest (sem lookahead).

Uso:  python live/nas_live.py            (ciclo infinito, 1 corrida por minuto)
      python live/nas_live.py --uma      (uma corrida e sai)
      python live/nas_live.py --seco     (nao envia ordens: so mostra o que faria)
Credenciais no .env (ver .env.example). Sem BT_WRITE_TOKEN nao escreve no painel.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import traceback

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sr import supa  # noqa: E402
from sr.data import SPEC  # noqa: E402
from sr.intra_ideas import IDEIAS  # noqa: E402
from sr.intraday import simular  # noqa: E402
from sr.swing import run_positions  # noqa: E402
from sr.swing_ideas import IDEAS as SWING  # noqa: E402

# Carteira escolhida pela variavel NAS_CARTEIRA (pedido do Antonio, 2026-12-06): "715" = #D6 (conta USD), "731" = #D7 Lucid (conta EUR)
CARTEIRAS = {
    "715": {"conta": 6, "sufixo": "", "max": 3, "num": "#511",
            "fontes": ["intra:noite-reg^teto", "swing:nq-ibs-cash-allreg-1h^teto", "intra:tom-curto^teto", "intra:rg2l-alvo5",
                       "intra:rompe-manha-2l", "intra:eventos-reacao", "intra:rg2l-retoma"]},   # #715 (#511 com TP 5R), max 3
    # #D7 Lucid desde 2026-12-07 22:30 = #790 (pedido do Antonio: "coloca entao em demo"): 5 pernas intraday, stop <= 100 pts, metade no
    # DOL por tomar (1.a liquidez a >= 1R: ontem, 3 dias, semana, mes) e o resto com TP 5R; range de segunda com TP = altura do range.
    # Antes (2026-12-06 -> 12-07) era a #745: rg2l-alvo5 + rompe-manha-2l-tp5 + eventos-reacao-tp5 + rg2l-retoma-tp5. Conta/states ficam "731".
    "731": {"conta": 7, "sufixo": "_731", "max": 1, "num": "#790",
            "fontes": ["intra:rg-dol3-meia", "intra:rompe-manha-2l-tp5-p100-dol", "intra:eventos-reacao-tp5-p100-dol",
                       "intra:rg2l-retoma-tp5-p100-dol", "intra:range-segunda"]},
}
CARTEIRA = os.environ.get("NAS_CARTEIRA", "715")
_C = CARTEIRAS[CARTEIRA]
CONTA = _C["conta"]
SUF = _C["sufixo"]
FONTES = _C["fontes"]
MAX_ABERTAS = _C["max"]
NUM = _C.get("num", "#511")
TETO = 250.0                     # stop maximo em pontos (como no mix_lab)
CUSTO = SPEC["nq"]["cost_pts"]   # spread do CFD NAS100 (2.0 pts) para o R do backtest
RISCO = 0.01                     # 1% do saldo por trade
MAX_ATRASO = 3                   # minutos
DIAS_HIST = 420                  # historico usado nos sinais (regime de 200 fechos + folga)
DIR = os.path.join("data", "live")
CACHE = os.path.join(DIR, f"capital_us100_1m{SUF}.csv.gz")
STATE = os.path.join(DIR, f"nas_state{SUF}.json")
AGG = {"open": "first", "high": "max", "low": "min", "close": "last"}
NOMES = {"noite-reg": "noite 16:00-9:30 (regime)", "nq-ibs-cash-allreg-1h": "IBS 16:00", "tom-curto": "virada do mes",
         "rompe-globex-2l": "rutura Globex", "rg2l-alvo5": "rutura Globex (TP 5R)", "rompe-manha-2l": "rutura da manha", "eventos-reacao": "emprego/FOMC",
         "rg2l-retoma": "retoma da rutura Globex", "rompe-manha-2l-tp5": "rutura da manha (TP 5R)",
         "eventos-reacao-tp5": "emprego/FOMC (TP 5R)", "rg2l-retoma-tp5": "retoma da rutura Globex (TP 5R)",
         "rg-dol3-meia": "rutura Globex (metade no DOL)", "rompe-manha-2l-tp5-p100-dol": "rutura da manha (metade no DOL)",
         "eventos-reacao-tp5-p100-dol": "emprego/FOMC (metade no DOL)", "rg2l-retoma-tp5-p100-dol": "retoma Globex (metade no DOL)",
         "range-segunda": "range de segunda"}
PORQUE = {
    "noite-reg": "Long no fecho das 16:00 NY com o Nasdaq acima da media dos ultimos 200 fechos das 16:00; sai na abertura das 9:30.",
    "nq-ibs-cash-allreg-1h": "A sessao cash fechou no fundo do seu range (IBS < 0.2) as 16:00 NY: compra a queda; sai com IBS alto ou no tempo.",
    "tom-curto": "Virada do mes: long as 16:00 do ultimo dia util, sai as 16:00 do 3.o dia do mes seguinte (entradas de dinheiro).",
    "rompe-globex-2l": "O preco fechou uma vela de 5m fora do maximo/minimo da sessao Globex (18:00-9:30) entre as 9:30 e as 11:00 NY: "
                       "segue a rutura; stop no extremo do dia; sai as 15:55.",
    "rg2l-alvo5": "O preco fechou uma vela de 5m fora do maximo/minimo da sessao Globex (18:00-9:30) entre as 9:30 e as 11:00 NY: "
                  "segue a rutura; stop no extremo do dia; take profit a 5R; senao sai as 15:55 (#714).",
    "rompe-manha-2l": "Rutura do range da manha de NY a tarde; stop no outro lado; sai as 15:55.",
    "eventos-reacao": "Dia do emprego (9:30) ou do FOMC (14:30): entra no sentido da reacao inicial; stop 0.5 ATR; sai as 15:55.",
    "rg2l-retoma": "A rutura Globex de hoje saiu no stop e o preco voltou a fechar fora do range do mesmo lado: reentra; sai as 15:55.",
    "rompe-manha-2l-tp5": "Rutura do range da manha de NY a tarde; stop no extremo do dia; take profit a 5R; senao sai as 15:55 (#745).",
    "eventos-reacao-tp5": "Dia do emprego (9:30) ou do FOMC (14:30): entra no sentido da reacao inicial; stop 0.5 ATR; take profit a 5R; "
                          "senao sai as 15:55 (#745).",
    "rg2l-retoma-tp5": "A rutura Globex de hoje saiu no stop e o preco voltou a fechar fora do range do mesmo lado: reentra; take profit "
                       "a 5R; senao sai as 15:55 (#745).",
    "rg-dol3-meia": "O preco fechou uma vela de 5m fora do maximo/minimo da sessao Globex (18:00-9:30) entre as 9:30 e as 11:00 NY: segue a "
                    "rutura; stop no extremo do dia (<= 100 pts); metade fecha na 1.a liquidez por tomar a >= 1R (maximo/minimo de ontem, "
                    "3 dias, semana ou mes) e o stop do resto passa para a entrada; resto TP 5R; sai 15:55 (#790).",
    "rompe-manha-2l-tp5-p100-dol": "Dia sem rutura Globex ate as 11:00: rutura do range 9:30-11:00 entre as 11:00 e as 14:00; stop no extremo "
                                   "do dia (<= 100 pts); metade no DOL, resto TP 5R; sai 15:55 (#790).",
    "eventos-reacao-tp5-p100-dol": "Dia do emprego (9:30) ou do FOMC (14:30): segue a reacao inicial; stop 0.5 ATR (<= 100 pts); metade no "
                                   "DOL, resto TP 5R; sai 15:55 (#790).",
    "rg2l-retoma-tp5-p100-dol": "A rutura Globex de hoje bateu no stop e o preco voltou a fechar fora do range do mesmo lado: reentra; stop "
                                "no extremo do dia (<= 100 pts); metade no DOL, resto TP 5R; sai 15:55 (#790).",
    "range-segunda": "Terca a quinta: 1.o fecho de 5m fora do range cash de segunda (9:30-15:00); stop no extremo do dia (<= 100 pts); "
                     "TP = altura do range de segunda projetada; sai 15:55 (#790).",
}


# ---------------------------------------------------------------- motor (igual ao backtest)
def barras(m1: pd.DataFrame) -> dict:
    """Velas de 1h/4h/15m/5m e diarias (dia de 18:00 a 17:00 NY) a partir do 1m, sem a ultima vela se ainda nao fechou."""
    fim = m1.index[-1] + pd.Timedelta(minutes=1)
    ny = m1.index.tz_convert("America/New_York")
    d1 = m1.groupby((ny + pd.Timedelta(hours=6)).normalize().tz_localize(None)).agg(AGG)
    out = {"1d": d1[d1.index.day_of_week < 5]}
    for tf, rule, dt in (("1h", "1h", 60), ("4h", "4h", 240), ("15m", "15min", 15), ("5m", "5min", 5)):
        b = m1.resample(rule).agg(AGG).dropna()
        ok = b.index + pd.Timedelta(minutes=dt) <= fim
        out[tf] = b[ok]
        if not ok[-1]:
            out[tf + "_parcial"] = b[~ok]
    return out


def tom_curto_live(m1: pd.DataFrame) -> list:
    """tom-curto com o ultimo dia util do mes decidido pelo CALENDARIO (como o t438_tom do nq_paper). O original (intra_ideas.tom)
    so sabe que o dia e o ultimo do mes quando ja ha velas do dia seguinte (lookahead ao vivo) e os dados da Dukascopy tem velas
    paradas ao fim de semana. Saida: 16:00 do 3.o dia util do mes seguinte; enquanto esse dia nao chega, a trade fica aberta."""
    from sr.intra_ideas import _atr_d, _primeiro
    from sr.intraday import tempo
    T = tempo(m1)
    o = m1["open"].to_numpy()
    a = _atr_d(m1, T)
    p16 = _primeiro(T["mins"], T["dia"], 960)
    ch = sorted(p16)
    if not ch:
        return []
    x = ch[-1]
    unid = "s" if x < 10 ** 11 else "ms" if x < 10 ** 14 else "us" if x < 10 ** 17 else "ns"
    datas = pd.to_datetime(ch, unit=unid)
    por_data = dict(zip(datas, ch))
    out = []
    for d in datas:
        if d.day_of_week >= 5 or (d + pd.offsets.BDay(1)).month == d.month:
            continue
        i = p16[por_data[d]]
        if not np.isfinite(a[i]):
            continue
        fim = d + pd.offsets.BDay(3)
        j = next((p16[por_data[e]] for e in datas if e >= fim), len(o))
        out.append((i, 1, o[i], o[i] - 0.5 * a[i], float("nan"), j))
    return out


def com_teto(sinais: list, teto: float) -> list:
    return [(i, lado, e, (e - lado * min(abs(e - st), teto)) if np.isfinite(st) else st, al, j) for (i, lado, e, st, al, j) in sinais]


def perna(fonte: str, m1: pd.DataFrame, B: dict) -> pd.DataFrame:
    """Trades de uma perna (abertas com t1 = NaT). Colunas: t0, t1, lado, ent, stop, alvo, R, risco, motivo, fonte."""
    tipo, nome = fonte.split(":")
    nome, _, modo = nome.partition("^")
    cols = ["t0", "t1", "lado", "ent", "stop", "alvo", "R", "risco", "motivo", "nivel", "meia"]
    if tipo == "intra":
        sin = tom_curto_live(m1) if nome == "tom-curto" else IDEIAS[nome](m1)
        if modo == "teto":
            sin = com_teto(sin, TETO)
        t = simular(m1, sin, CUSTO, return_open=True)
        if t.empty:
            return pd.DataFrame(columns=cols + ["fonte"])
        for k in ("nivel", "meia"):
            if k not in t:
                t[k] = np.nan
        t = t[cols].copy()
        t["t1"] = pd.to_datetime(t["t1"], utc=True)
        # saida "tempo" na ultima vela = o fim ainda nao chegou (mapa_fim aponta para a ultima vela quando falta o minuto de saida)
        ult = m1.index[-1]
        cedo = (t["motivo"] == "tempo") & (t["t1"] == ult)
        t.loc[cedo, ["t1", "R", "motivo"]] = [pd.NaT, np.nan, None]
    else:
        fn, tf, st, tp, mh = SWING[nome][:5]
        b = B[tf]
        # a vela que ainda esta a formar-se entra so para a ENTRADA na sua abertura (o sinal e o da ultima vela fechada); sem isto
        # a entrada das 16:00 so aparecia quando a vela das 16:00 fechasse (1h de atraso)
        parc = B.get(tf + "_parcial")
        pos = fn(b)
        if parc is not None:
            b = pd.concat([b, parc])
            pos = pos.reindex(b.index).ffill()
        tr, cur = run_positions(b, pos, st, CUSTO, CUSTO, tp, mh, max_risk=TETO if modo == "teto" else 0.0, return_open=True)
        utc = lambda x: pd.Timestamp(x).tz_localize("UTC") if pd.Timestamp(x).tzinfo is None else pd.Timestamp(x).tz_convert("UTC")
        rows = [(utc(x.time), utc(x.exit), int(x.dir), x.entry_px, x.stop_px, np.nan, float(x.R_fut), x.risk_pts, "sinal/stop", np.nan, np.nan)
                for x in tr.itertuples()]
        if cur is not None:
            rows.append((utc(cur["t"]), pd.NaT, int(cur["d"]), cur["entry"], cur["stop0"], np.nan, np.nan, cur["risk"], None, np.nan, np.nan))
        t = pd.DataFrame(rows, columns=cols)
    t["t0"] = pd.to_datetime(t["t0"], utc=True); t["t1"] = pd.to_datetime(t["t1"], utc=True)
    return t.assign(fonte=fonte)


def juntar(ts: list[pd.DataFrame], mx: int) -> pd.DataFrame:
    """Igual ao mix_lab.juntar: por ordem de entrada, no maximo mx abertas ao mesmo tempo (as abertas ocupam ate ao fim)."""
    todas = pd.concat([t for t in ts if len(t)]).sort_values("t0", kind="stable")
    fim = pd.Timestamp.max.tz_localize("UTC")
    keep, abertas = [], []
    for x in todas.itertuples(index=False):
        t1 = fim if pd.isna(x.t1) else x.t1
        abertas = [a for a in abertas if a > x.t0]
        if len(abertas) >= mx:
            continue
        keep.append(x); abertas.append(t1)
    return pd.DataFrame(keep, columns=todas.columns)


def decidir(m1: pd.DataFrame) -> pd.DataFrame:
    B = barras(m1)
    return juntar([perna(f, m1, B) for f in FONTES], MAX_ABERTAS)


# ---------------------------------------------------------------- dados
def _duk_desde(ano: int) -> pd.DataFrame:
    """Le so os ficheiros de 1m da Dukascopy a partir de 'ano' (menos memoria numa VM pequena)."""
    import glob
    parts = []
    for f in sorted(glob.glob("data/m1gz/usatechidxusd_*.csv.gz")):
        if int(f[-11:-7]) >= ano:
            df = pd.read_csv(f)
            df.index = pd.to_datetime(df["timestamp"].astype("int64"), unit="ms", utc=True)
            parts.append(df[["open", "high", "low", "close"]].astype(float))
    m1 = pd.concat(parts).sort_index()
    return m1[~m1.index.duplicated(keep="last")]


def historico() -> pd.DataFrame:
    """Dukascopy (repo) + cache das velas da Capital.com; as da Capital.com mandam onde se sobrepoem."""
    desde = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=DIAS_HIST)
    if getattr(historico, "duk", None) is None:   # a Dukascopy do repo nao muda: le uma vez por arranque (so os anos precisos)
        import glob
        anos = sorted(int(f[-11:-7]) for f in glob.glob("data/m1gz/usatechidxusd_*.csv.gz"))
        a0 = max([y for y in anos if y <= desde.year] or anos[:1])
        historico.duk = _duk_desde(a0)
    duk = historico.duk
    duk = duk[duk.index >= desde]
    if os.path.exists(CACHE):
        cap = pd.read_csv(CACHE, index_col=0)
        cap.index = pd.to_datetime(cap.index, utc=True)
        duk = duk[duk.index < cap.index[0]] if len(cap) else duk
        return pd.concat([duk, cap]).sort_index()
    return duk


def atualizar_cache(cap, epic: str, desde: pd.Timestamp) -> pd.DataFrame:
    """Puxa as velas de 1m da Capital.com desde 'desde' (ou do fim da cache) ate agora, de 1000 em 1000, e grava a cache."""
    os.makedirs(DIR, exist_ok=True)
    old = None
    if os.path.exists(CACHE):
        old = pd.read_csv(CACHE, index_col=0)
        old.index = pd.to_datetime(old.index, utc=True)
        desde = old.index[-1] - pd.Timedelta(minutes=5)
    agora = pd.Timestamp.now(tz="UTC")
    partes, a = [], desde
    while a < agora:
        b = min(a + pd.Timedelta(minutes=999), agora)
        try:
            v = cap.velas(epic, "MINUTE", 1000, de=a, ate=b)
        except Exception as e:   # janela sem dados (fim de semana) ou fora do historico disponivel
            print("velas", a, b, "->", str(e)[:120])
            v = None
        if v is not None and len(v):
            partes.append(v)
        a = b
    novo = pd.concat(([old] if old is not None else []) + partes) if partes or old is not None else pd.DataFrame(columns=list(AGG))
    novo = novo[~novo.index.duplicated(keep="last")].sort_index()
    novo = novo[novo.index + pd.Timedelta(minutes=1) <= agora]   # so velas fechadas
    novo.round(3).to_csv(CACHE, compression="gzip")
    return novo


# ---------------------------------------------------------------- estado e painel
def ler_estado() -> dict:
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {"start": None, "trades": {}}


def gravar_estado(s: dict) -> None:
    os.makedirs(DIR, exist_ok=True)
    tmp = STATE + ".tmp"
    json.dump(s, open(tmp, "w"), indent=1, default=str)
    os.replace(tmp, STATE)


def chave(r) -> str:
    return f"{r.fonte.split(':')[1].split('^')[0]}|{pd.Timestamp(r.t0).isoformat()}"


def velas_json(m1: pd.DataFrame, a, b, n_max: int = 400) -> list:
    seg = m1[(m1.index >= a) & (m1.index <= b)].tail(n_max)
    return [[int(t.timestamp()), round(o, 2), round(h, 2), round(l, 2), round(c, 2)]
            for t, o, h, l, c in zip(seg.index, seg["open"], seg["high"], seg["low"], seg["close"])]


def ficha(m1: pd.DataFrame, r, nome: str) -> dict:
    from sr.ficha import Contexto
    ctx = ficha.ctx if getattr(ficha, "key", None) is m1 else None
    if ctx is None:
        ctx = Contexto(m1); ficha.ctx, ficha.key = ctx, m1
    est, _ = ctx.estrutura(int(pd.Timestamp(r.t0).timestamp()), int(r.lado), float(r.ent), 0.0)
    return {"porque": PORQUE.get(nome, nome) + f" Stop {float(r.risco):.1f} pontos, risco 1% da conta.",
            "estrutura": est, "modelo": f"{NUM}, perna {NOMES.get(nome, nome)} (mesmo codigo do backtest, precos do CFD US100 da Capital.com).",
            "obs": OBS.get(NUM, "")}


OBS = {"#511": "Na #511 em NAS100 (#703, 2019-2026, custos de CFD): +0.083R por trade, win 45%, +36%/ano; a perna mais forte e a "
              "rutura Globex. Financiamento overnight conta nas pernas que dormem.",
       "#790": "Na #790 (futuros MNQ 2019-2026): win 40.6%, +0.193R por trade, +25.3%/ano, todos os anos positivos, pior mes -10.9%; "
               "prop firm 75/100. Win rate baixo: sequencias de 8-10 perdas sao normais."}


def linha_painel(m1, r, info: dict, saldo0: float) -> dict:
    nome = r.fonte.split(":")[1].split("^")[0]
    aberta = info.get("estado") == "aberta"
    R = info.get("R_real")
    jr = ficha(m1, r, nome)
    if not aberta and info.get("motivo"):
        rb = info.get("R_bt")   # pode ser None (trade fechada pelo broker antes de o backtest a fechar)
        jr["aconteceu"] = f"Saiu por {info['motivo']}" + ("" if R is None else f" com {R:+.2f}R") + \
            ("" if rb is None else f" (backtest {rb:+.2f}R)") + "."
    t0 = pd.Timestamp(info.get("t_fill") or r.t0)
    t1 = info.get("t_saida")
    return {"strategy": f"{NUM} {NOMES.get(nome, nome)}", "status": "open" if aberta else "closed",
            "entry_time": t0.isoformat(), "entry_price": round(float(info.get("fill", r.ent)), 2), "stop": round(float(r.stop), 2),
            "tp": None if pd.isna(r.alvo) else round(float(r.alvo), 2), "side": int(r.lado), "qty": info.get("size", 0),
            "fee_eur": 0, "exit_time": t1 or "", "exit_price": info.get("px_saida", ""),
            "exit_reason": info.get("motivo"), "pnl_eur": "" if R is None else round(R * saldo0 * RISCO, 2),
            "r": "" if R is None else round(R, 3), "risk_eur": round(saldo0 * RISCO, 2),
            "spec": {"key": info["key"], "tf": "1m", "fonte": "Capital.com US100 (demo, ordens na conta demo)", "journal": jr,
                     "deal_id": info.get("deal_id"), "entrada_backtest": round(float(r.ent), 2), "R_backtest": info.get("R_bt"),
                     "velas": velas_json(m1, pd.Timestamp(r.t0) - pd.Timedelta(hours=3),
                                         (pd.Timestamp(t1) if t1 else m1.index[-1]) + pd.Timedelta(minutes=30))}}


# ---------------------------------------------------------------- broker
def tamanho(cap, conta: dict, mkt: dict, risco_pts: float) -> tuple[float, str]:
    """Size para arriscar 1% do saldo com o stop a risco_pts pontos. 1 unidade = 1 moeda do instrumento por ponto."""
    moeda_i = mkt.get("instrument", {}).get("currency", "USD")
    risco_conta = conta["saldo"] * RISCO
    fx = 1.0
    if conta["moeda"] and conta["moeda"] != moeda_i:
        par = f"{conta['moeda']}{moeda_i}"
        snap = cap.mercado(par).get("snapshot", {})
        fx = (float(snap["bid"]) + float(snap["offer"])) / 2   # moeda_i por 1 moeda da conta
    size = risco_conta * fx / risco_pts
    reg = mkt.get("dealingRules", {})
    mn = float((reg.get("minDealSize") or {}).get("value", 0.01))
    step = float((reg.get("minSizeIncrement") or {}).get("value", mn))
    size = np.floor(size / step) * step
    if size < mn:
        return 0.0, f"size {size:.4f} abaixo do minimo {mn} (saldo {conta['saldo']:.0f} {conta['moeda']}, stop {risco_pts:.0f} pts)"
    return round(float(size), 6), ""


def _meio(mkt: dict, size: float) -> float:
    """Metade do size arredondada ao passo do broker; 0 se a metade ficar abaixo do minimo (abre-se entao uma so posicao)."""
    reg = mkt.get("dealingRules", {})
    mn = float((reg.get("minDealSize") or {}).get("value", 0.01))
    step = float((reg.get("minSizeIncrement") or {}).get("value", mn))
    meio = np.floor(size / 2 / step) * step
    return round(float(meio), 6) if meio >= mn else 0.0


def ciclo(cap, epic: str, seco: bool) -> None:
    st = ler_estado()
    agora = pd.Timestamp.now(tz="UTC")
    if not st.get("start"):
        st["start"] = os.environ.get("NAS_START") or agora.floor("min").isoformat()
    start = pd.Timestamp(st["start"])
    atualizar_cache(cap, epic, desde=pd.Timestamp("2026-11-13", tz="UTC"))
    m1 = historico()
    m1 = m1[m1.index >= m1.index[-1] - pd.Timedelta(days=DIAS_HIST)]
    cart = decidir(m1)
    cart = cart[cart["t0"] >= start]
    conta = cap.conta()
    if st.get("saldo0") is None:
        st["saldo0"] = conta["saldo"]
    mkt = cap.mercado(epic)
    no_broker = {p["position"]["dealId"]: p for p in cap.posicoes() if p.get("market", {}).get("epic") == epic}
    eventos = []
    for r in cart.itertuples(index=False):
        k = chave(r)
        info = st["trades"].get(k)
        aberta_bt = pd.isna(r.t1)
        if info is None:
            info = {"key": k, "R_bt": None}
            atraso = (agora - r.t0).total_seconds() / 60
            if not aberta_bt:
                info.update(estado="perdida", motivo="ja fechou no backtest antes de o bot a ver")
            elif atraso > MAX_ATRASO:
                info.update(estado="perdida", motivo=f"sinal com {atraso:.0f} min de atraso (bot desligado?)")
            else:
                size, porque = tamanho(cap, conta, mkt, float(r.risco))
                if size <= 0:
                    info.update(estado="perdida", motivo=porque)
                elif seco:
                    info.update(estado="perdida", motivo=f"modo seco: abriria {size} a mercado")
                else:
                    alvo = None if pd.isna(r.alvo) else float(r.alvo)
                    niv = float(r.nivel) if pd.notna(r.nivel) else None
                    meio = _meio(mkt, size) if niv is not None else 0.0
                    # #790: com saida parcial no DOL abre DUAS posicoes de metade: uma com TP no DOL, outra com TP final (stop igual)
                    pedidos = [(meio, niv), (meio, alvo)] if meio > 0 else [(size, alvo)]
                    deals, fill, erro = [], None, None
                    for sz, tp in pedidos:
                        c = cap.abrir(epic, int(r.lado), sz, float(r.stop), tp)
                        if c.get("dealStatus") != "ACCEPTED":
                            erro = f"recusada: {c.get('reason') or c.get('status')}"
                            break
                        deals.append((c.get("affectedDeals") or [{}])[0].get("dealId") or c.get("dealId"))
                        fill = float(c.get("level", r.ent)) if fill is None else fill
                    if not deals:
                        info.update(estado="perdida", motivo=erro)
                    else:
                        info.update(estado="aberta", deal_id=deals[-1], deals=deals, size=size, fill=fill, t_fill=agora.isoformat(),
                                    parcial=niv is not None, be_feito=False, nivel=niv)   # sem metade minima: 1 posicao, BE no DOL
                        if erro:
                            info["aviso"] = f"so abriu {len(deals)} de {len(pedidos)} posicoes ({erro})"
                        eventos.append(("abriu", r, info))
            st["trades"][k] = info
            if info["estado"] == "perdida":
                eventos.append(("perdida", r, info))
            continue
        if info["estado"] != "aberta":
            continue
        deals = info.get("deals") or [info.get("deal_id")]
        vivos = [d for d in deals if d in no_broker]
        # #790: a metade do DOL ja fechou no backtest -> o stop da outra metade passa para a entrada (uma vez)
        if aberta_bt and info.get("parcial") and not info.get("be_feito") and pd.notna(r.meia) and vivos and not seco:
            try:
                cap.alterar(deals[-1], float(info["fill"]), None if pd.isna(r.alvo) else float(r.alvo))
                info["be_feito"] = True
                eventos.append(("be", r, info))
            except Exception as e:
                info["aviso"] = f"nao consegui mover o stop para a entrada: {str(e)[:120]}"
        if not vivos:              # o broker fechou tudo (stop/alvo no servidor)
            px = float(r.stop)
            info.update(estado="fechada", motivo="stop/alvo no broker", px_saida=px, t_saida=agora.isoformat())
        elif not aberta_bt:        # o backtest fechou (tempo, sinal): fecha a mercado o que ainda esta aberto
            px = float(m1["close"].iloc[-1])
            for d in vivos:
                c = cap.fechar(d) if not seco else {}
                px = float(c.get("level", px))
            info.update(estado="fechada", motivo=r.motivo or "saida do backtest", px_saida=px, t_saida=agora.isoformat())
        else:
            continue
        info["R_bt"] = None if pd.isna(r.R) else float(r.R)
        risco = abs(float(info["fill"]) - float(r.stop)) or float(r.risco)
        if info.get("parcial") and info["R_bt"] is not None:
            # duas metades: o resultado real e o do backtest corrigido pela diferenca de preco de entrada
            info["R_real"] = info["R_bt"] * float(r.risco) / risco + int(r.lado) * (float(r.ent) - float(info["fill"])) / risco
        else:
            info["R_real"] = int(r.lado) * (px - float(info["fill"])) / risco
        eventos.append(("fechou", r, info))
    gravar_estado(st)
    # painel + Telegram
    linhas = []
    for r in cart.itertuples(index=False):
        info = st["trades"].get(chave(r), {})
        if info.get("estado") in ("aberta", "fechada"):
            linhas.append(linha_painel(m1, r, info, st["saldo0"]))
    for tipo, r, info in eventos:
        nome = NOMES.get(r.fonte.split(":")[1].split("^")[0], r.fonte)
        lado = "LONG" if r.lado == 1 else "SHORT"
        if tipo == "abriu":
            supa.log_event("demo", f"#D{CONTA} NAS100: {lado} {nome} a {info['fill']:.2f}",
                           [f"Stop {float(r.stop):.2f} ({float(r.risco):.0f} pts), size {info['size']} = 1% da conta", PORQUE.get(nome, "")])
        elif tipo == "be":
            supa.log_event("demo", f"#D{CONTA} NAS100: metade no DOL ({nome}); stop do resto na entrada", [f"Entrada {info['fill']:.2f}"])
        elif tipo == "fechou":
            supa.log_event("demo", f"#D{CONTA} NAS100: fechou {nome} {info['R_real']:+.2f}R", [f"Motivo: {info['motivo']}"])
        else:
            supa.log_event("demo", f"#D{CONTA} NAS100: trade NAO aberta ({nome})", [info.get("motivo", "")])
    px = float(m1["close"].iloc[-1])
    abertas = {chave(r) for r in cart.itertuples(index=False) if st["trades"].get(chave(r), {}).get("estado") == "aberta"}
    estado = [{"estrategia": NOMES[f.split(":")[1].split("^")[0]],
               "agora": "em trade" if any(k.startswith(f.split(":")[1].split("^")[0] + "|") for k in abertas) else "sem sinal"} for f in FONTES]
    supa.set_state("nas_live" + SUF, {"px": round(px, 2), "at": m1.index[-1].isoformat(), "fonte": "Capital.com US100 (demo)",
                                "saldo": conta["saldo"], "moeda": conta["moeda"], "estrategias": estado,
                                "corrida": agora.isoformat(), "start": st["start"]})
    if linhas or eventos:
        if CONTA == 6:
            supa._rpc("nas_paper_sync", {"p_rows": linhas, "p_balance": conta["saldo"], "p_start": st["saldo0"]})
        else:
            supa._rpc("nas_paper_sync_conta", {"p_rows": linhas, "p_balance": conta["saldo"], "p_start": st["saldo0"], "p_account": CONTA})
    print(f"{agora:%Y-%m-%d %H:%M} US100 {px:.2f} | {len(abertas)} aberta(s) | saldo {conta['saldo']:.2f} {conta['moeda']} | "
          f"{len(eventos)} evento(s)")


def preco_ao_vivo(cap, epic: str) -> None:
    """Bid/ask do momento para o painel (state nas_px). Nunca para o bot se falhar."""
    try:
        sn = cap.mercado(epic).get("snapshot", {})
        bid, ofe = float(sn["bid"]), float(sn["offer"])
        supa.set_state("nas_px" + SUF, {"px": round((bid + ofe) / 2, 2), "bid": bid, "offer": ofe, "estado": sn.get("marketStatus"),
                                  "at": pd.Timestamp.now(tz="UTC").isoformat()})
    except Exception as e:
        print("preco ao vivo:", str(e)[:120])


def main():
    from live.capital import Capital, load_env
    ap = argparse.ArgumentParser()
    ap.add_argument("--uma", action="store_true"); ap.add_argument("--seco", action="store_true")
    a = ap.parse_args()
    load_env()
    cap = Capital()
    epic = os.environ.get("CAPITAL_EPIC", "US100")
    while True:
        t = time.time()
        try:
            ciclo(cap, epic, a.seco)
        except Exception:
            traceback.print_exc()
            supa.set_state("nas_live_erro" + SUF, {"at": pd.Timestamp.now(tz="UTC").isoformat(), "erro": traceback.format_exc()[-1500:]})
        if a.uma:
            break
        # ate ao proximo minuto: preco de 5 em 5 s para o painel (as decisoes continuam so no fecho de cada vela de 1m)
        fim = time.time() + max(5.0, 60 - (time.time() % 60) + 4)   # 4 s depois de cada minuto fechar
        while time.time() < fim - 5:
            time.sleep(5)
            preco_ao_vivo(cap, epic)
        time.sleep(max(0.0, fim - time.time()))


if __name__ == "__main__":
    main()
