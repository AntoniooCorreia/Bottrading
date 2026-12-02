"""
Bot da conta DEMO (MT5, STARTRADER) para a carteira C22 - corre no PC do Antonio, nunca na nuvem. So conta DEMO.

C22 (SUMMARY.md, 2026-11-18) = so o US100/NQ com 5 estrategias e as regras de risco do backtest
(portfolio.py --max-open 3 --region-cap 1 --month-stop 3; com um so indice = 1 trade de cada vez):
  * diarias: rsi2-dip-d, down3-d, ibs-bear-d, double7-d (sinal no fecho do dia, entrada na abertura seguinte, stop 3 ATR diario,
    saida por sinal ou ao fim de 10 dias)
  * 1h: ibs-cash-1h (#42: IBS da sessao cash, compra na abertura da vela das 16:00 NY, stop 3 ATR de 1h, sai com IBS > 0.7 ou 115 velas)
  * 1% da conta de risco por trade, no mes em que as trades fechadas perderem 3% nao abre mais nenhuma ate ao mes seguinte
Usa o MESMO codigo das estrategias (sr/swing_ideas.py) e o MESMO motor (sr/swing.py) que o backtest.
ATENCAO: o #42 nao passou o criterio oficial (t 2.8) e a C22 teve 6 anos negativos em 14 e pior queda -12.8%. E para ver ao vivo.

Uso (no PC, com o MT5 aberto e ligado a conta demo):
  pip install MetaTrader5 pandas numpy
  python live/c22_live.py --check          # liga ao MT5, mostra conta, simbolo e sinais de agora (nao negoceia)
  python live/c22_live.py                  # modo ensaio: diz o que faria, nao envia ordens
  python live/c22_live.py --live           # envia ordens (SO aceita conta DEMO)
  python live/c22_live.py --live --once    # uma passagem e sai (para o Agendador de Tarefas do Windows, de minuto a minuto)
Simbolo: live/config_c22.json (criado na primeira corrida; confirma que o US100 da tua conta e o certo).
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live.c5_live import gravar_json, ler_json, lotes  # noqa: E402
from sr.data import SPEC  # noqa: E402
from sr.swing import FUT_COST, run_positions  # noqa: E402
from sr.swing_ideas import IDEAS  # noqa: E402

IDEIAS_D = ["rsi2-dip-d", "down3-d", "ibs-bear-d", "double7-d"]
IDEIAS_H = ["ibs-cash-1h"]
IDEIAS = ["rsi2-dip-d", "ibs-cash-1h", "down3-d", "ibs-bear-d", "double7-d"]   # ordem de prioridade (a mesma do backtest C22)
MONTH_STOP, RISCO_PCT, MAGIC = 3.0, 1.0, 50522
N_D, N_H = 600, 6500   # a media de 200 fechos das 16:00 do #42 precisa de ~4600 velas de 1h
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, "config_c22.json")
STATE = os.path.join(HERE, "state_c22.json")
DIARIO = os.path.join(HERE, "diario_c22.log")
ALTERNATIVAS = ["NAS100", "US100", "USTEC", "NDX100"]


# ---------------------------------------------------------------- logica (sem MT5: testada em tests/test_live_c22.py)
def motor(bars: pd.DataFrame, idea: str, abertura: float, novo_t) -> dict | None:
    """bars: velas COMPLETAS do timeframe da ideia; abertura: open da vela nova (que comeca em novo_t).
    Junta essa vela so com a abertura e corre o motor do backtest. Devolve a trade aberta (campo 'nova' = entra agora) ou None."""
    fn, tf, st, tp, mh = IDEAS[idea]
    b = pd.concat([bars[["open", "high", "low", "close"]],
                   pd.DataFrame({"open": [abertura], "high": [abertura], "low": [abertura], "close": [abertura]}, index=[novo_t])])
    _, cur = run_positions(b, fn(b), st, SPEC["nq"]["cost_pts"], FUT_COST["nq"], tp, mh, return_open=True)
    if cur is None:
        return None
    cur["nova"] = cur["t"] == novo_t
    cur["chave"] = pd.Timestamp(novo_t if cur["nova"] else cur["t"]).strftime("%Y-%m-%d %H:%M")
    return cur


def decidir(estados: dict, posicao: dict | None, mes_pct: float) -> list:
    """estados: {ideia: trade do motor ou None} so para as ideias com vela nova agora. posicao: a trade aberta do bot ou None.
    Devolve [("fechar", pos, motivo)] e/ou [("abrir", ideia, trade)] / [("saltar", ideia, motivo)]. 1 trade de cada vez."""
    acoes, aberta = [], posicao
    if posicao is not None and posicao["ideia"] in estados:
        cur = estados[posicao["ideia"]]
        if cur is None or cur["nova"] or cur["chave"] != posicao["chave"]:
            acoes.append(("fechar", posicao, "o motor saiu (sinal, stop ou tempo maximo)"))
            aberta = None
    for ideia in IDEIAS:
        cur = estados.get(ideia)
        if not cur or not cur["nova"]:
            continue
        if aberta is not None:
            acoes.append(("saltar", ideia, f"ja ha uma trade aberta ({aberta['ideia']})"))
        elif mes_pct <= -MONTH_STOP:
            acoes.append(("saltar", ideia, f"o mes ja perdeu {mes_pct:.1f}% (paragem a -{MONTH_STOP:g}%)"))
        else:
            acoes.append(("abrir", ideia, cur))
            aberta = {"ideia": ideia, "chave": cur["chave"]}
    return acoes


# ---------------------------------------------------------------- MT5
def log(msg: str, pontos: list | None = None, painel: bool = False):
    linha = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}"
    print(linha + "".join(f"\n    - {p}" for p in (pontos or [])))
    with open(DIARIO, "a", encoding="utf-8") as f:
        f.write(linha + "".join(f" | {p}" for p in (pontos or [])) + "\n")
    if painel and os.environ.get("BT_WRITE_TOKEN"):
        try:
            from sr import supa
            supa.log_event("demo", "C22: " + msg, pontos or [])
        except Exception as e:  # o painel nunca pode parar o bot
            print(f"   (painel falhou: {e})")


class MT5:
    def __init__(self, live: bool):
        import MetaTrader5 as mt5
        self.mt5, self.live = mt5, live
        if not mt5.initialize():
            raise SystemExit(f"Nao consegui ligar ao MT5 (esta aberto e com sessao iniciada?): {mt5.last_error()}")
        self.conta = mt5.account_info()
        if live and self.conta.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
            raise SystemExit("Esta conta NAO e demo. Este bot so envia ordens em conta demo.")
        cfg = ler_json(CONFIG, None)
        if cfg is None:
            todos = {s.name for s in (mt5.symbols_get() or [])}
            sim = next((a for a in ALTERNATIVAS if a in todos), next((s for s in todos for a in ALTERNATIVAS if s.startswith(a)), "NAS100"))
            cfg = {"simbolo": sim}
            gravar_json(CONFIG, cfg)
            log(f"Criei {CONFIG} com o simbolo {sim}; confirma com --check.")
        self.s = cfg["simbolo"]
        mt5.symbol_select(self.s, True)

    def offset_h(self) -> int:
        """Diferenca entre a hora do servidor do MT5 e UTC (a STARTRADER costuma estar em UTC+2/+3)."""
        t = self.mt5.symbol_info_tick(self.s).time
        return round((t - datetime.now(timezone.utc).timestamp()) / 3600)

    def diarias(self):
        r = self.mt5.copy_rates_from_pos(self.s, self.mt5.TIMEFRAME_D1, 0, N_D)
        if r is None or len(r) < 260:
            return None, None
        df = pd.DataFrame(r)
        df.index = pd.to_datetime(df["time"], unit="s").dt.normalize()
        df = df[df.index.dayofweek < 5]
        return df.iloc[:-1][["open", "high", "low", "close"]].astype(float), (df.index[-1], float(df["open"].iloc[-1]))

    def horas(self):
        r = self.mt5.copy_rates_from_pos(self.s, self.mt5.TIMEFRAME_H1, 0, N_H)
        if r is None or len(r) < 5000:
            return None, None
        df = pd.DataFrame(r)
        off = self.offset_h()
        df.index = (pd.to_datetime(df["time"], unit="s") - pd.Timedelta(hours=off)).dt.tz_localize("UTC")
        return df.iloc[:-1][["open", "high", "low", "close"]].astype(float), (df.index[-1], float(df["open"].iloc[-1]))

    def posicao(self, estado):
        for p in self.mt5.positions_get(symbol=self.s) or []:
            if p.magic != MAGIC:
                continue
            info = estado.get("posicao") or {}
            if not info:
                parts = (p.comment or "").split("|")
                if len(parts) < 3:
                    continue
                info = {"ideia": parts[1], "chave": parts[2].replace("_", " ")}
            return {**info, "ticket": p.ticket, "volume": p.volume, "lucro": p.profit}
        return None

    def resultado_mes(self):
        agora = datetime.now()
        deals = self.mt5.history_deals_get(datetime(agora.year, agora.month, 1), agora + timedelta(days=1)) or []
        tot = sum(d.profit + d.commission + d.swap for d in deals if d.magic == MAGIC and d.entry == self.mt5.DEAL_ENTRY_OUT)
        base = self.mt5.account_info().balance - tot
        return tot, (tot / base * 100 if base > 0 else 0.0)

    def _enchimento(self):
        fm = self.mt5.symbol_info(self.s).filling_mode
        return self.mt5.ORDER_FILLING_FOK if fm & 1 else self.mt5.ORDER_FILLING_IOC if fm & 2 else self.mt5.ORDER_FILLING_RETURN

    def abrir(self, ideia, risco_pts, chave):
        mt5, s = self.mt5, self.s
        info, tick = mt5.symbol_info(s), mt5.symbol_info_tick(s)
        preco = tick.ask
        sl = preco - risco_pts
        perda = -(mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, s, 1.0, preco, sl) or 0.0)
        conta = mt5.account_info()
        vol = lotes(conta.equity * RISCO_PCT / 100, perda, info.volume_min, info.volume_step, info.volume_max)
        if vol <= 0:
            return None, f"conta pequena demais para 1% (minimo {info.volume_min} lotes arrisca {perda * info.volume_min:.0f})"
        sl = round(sl, info.digits)
        if not self.live:
            return None, f"ENSAIO: comprava {vol} lotes de {s} a ~{preco}, stop {sl} (arrisca ~{perda * vol:.0f} {conta.currency})"
        req = {"action": mt5.TRADE_ACTION_DEAL, "symbol": s, "volume": vol, "type": mt5.ORDER_TYPE_BUY, "price": preco,
               "sl": sl, "deviation": 50, "magic": MAGIC, "comment": f"C22|{ideia}|{chave.replace(' ', '_')}"[:31],
               "type_time": mt5.ORDER_TIME_GTC, "type_filling": self._enchimento()}
        r = mt5.order_send(req)
        if r is None or r.retcode != mt5.TRADE_RETCODE_DONE:
            return None, f"ordem recusada: {getattr(r, 'retcode', None)} {getattr(r, 'comment', mt5.last_error())}"
        return r.order, f"comprou {vol} lotes de {s} a {r.price}, stop {sl} (arrisca ~{perda * vol:.0f} {conta.currency})"

    def fechar(self, pos):
        mt5, s = self.mt5, self.s
        if not self.live:
            return True, f"ENSAIO: fechava {pos['volume']} lotes de {s} (resultado atual {pos['lucro']:.0f})"
        tick = mt5.symbol_info_tick(s)
        req = {"action": mt5.TRADE_ACTION_DEAL, "symbol": s, "volume": pos["volume"], "type": mt5.ORDER_TYPE_SELL,
               "position": pos["ticket"], "price": tick.bid, "deviation": 50, "magic": MAGIC, "comment": "C22|saida",
               "type_time": mt5.ORDER_TIME_GTC, "type_filling": self._enchimento()}
        r = mt5.order_send(req)
        if r is None or r.retcode != mt5.TRADE_RETCODE_DONE:
            return False, f"fecho recusado: {getattr(r, 'retcode', None)} {getattr(r, 'comment', mt5.last_error())}"
        return True, f"fechou {pos['volume']} lotes de {s} a {r.price} (resultado ~{pos['lucro']:.0f})"


def estados_agora(b: MT5, estado: dict, forcar: bool = False) -> dict:
    """Corre o motor so para as ideias cujo timeframe comecou uma vela nova desde a ultima passagem."""
    est = {}
    d, hoje = b.diarias()
    if d is not None and (forcar or estado.get("ultimo_d") != str(hoje[0])):
        for ideia in IDEIAS_D:
            est[ideia] = motor(d, ideia, hoje[1], hoje[0])
        estado["ultimo_d"] = str(hoje[0])
    h, agora = b.horas()
    if h is not None and (forcar or estado.get("ultimo_h") != str(agora[0])):
        for ideia in IDEIAS_H:
            est[ideia] = motor(h, ideia, agora[1], agora[0])
        estado["ultimo_h"] = str(agora[0])
    return est


def passagem(b: MT5, estado: dict):
    est = estados_agora(b, estado)
    if not est:
        return
    pos = b.posicao(estado)
    if pos is None and estado.get("posicao"):
        log(f"A trade {estado['posicao']['ideia']} ja nao esta aberta (stop no MT5).")
        estado["posicao"] = None
    _, mes_pct = b.resultado_mes()
    for a in decidir(est, pos, mes_pct):
        if a[0] == "fechar":
            ok, txt = b.fechar(a[1])
            log(f"SAIDA {a[1]['ideia']}: {txt}", [a[2]], painel=b.live)
            if ok and b.live:
                estado["posicao"] = None
        elif a[0] == "abrir":
            _, ideia, cur = a
            ticket, txt = b.abrir(ideia, cur["risk"], cur["chave"])
            tf = IDEAS[ideia][1]
            log(f"ENTRADA {ideia}: {txt}", [f"stop a 3 ATR de {tf} = {cur['risk']:.1f} pontos; risco 1% da conta"], painel=b.live)
            if ticket:
                estado["posicao"] = {"ideia": ideia, "chave": cur["chave"]}
        else:
            log(f"SINAL IGNORADO {a[1]}: {a[2]}")
    gravar_json(STATE, estado)


def check(b: MT5):
    c = b.conta
    demo = c.trade_mode == b.mt5.ACCOUNT_TRADE_MODE_DEMO
    print(f"Conta {c.login} {c.server} | {'DEMO' if demo else 'REAL (o bot NAO negoceia aqui)'} | saldo {c.balance:.2f} {c.currency}")
    print(f"Simbolo: {b.s} | hora do servidor = UTC{b.offset_h():+d}")
    est = estados_agora(b, {}, forcar=True)
    for ideia in IDEIAS:
        cur = est.get(ideia)
        print(f"  {ideia:12s} {'ENTRADA AGORA' if cur and cur['nova'] else ('em trade desde ' + cur['chave']) if cur else 'sem sinal'}")
    tot, pct = b.resultado_mes()
    print(f"Resultado fechado do mes (bot C22): {tot:.2f} ({pct:+.2f}%)")


def main():
    ap = argparse.ArgumentParser(description="Bot da conta demo para a carteira C22 (US100)")
    ap.add_argument("--live", action="store_true", help="envia ordens (so em conta demo)")
    ap.add_argument("--once", action="store_true", help="uma passagem e sai")
    ap.add_argument("--check", action="store_true", help="mostra conta, simbolo e sinais; nao negoceia")
    a = ap.parse_args()
    b = MT5(live=a.live)
    if a.check:
        check(b)
        return
    estado = ler_json(STATE, {"posicao": None})
    log(f"Bot C22 iniciado ({'DEMO - envia ordens' if a.live else 'ENSAIO - nao envia ordens'}) na conta {b.conta.login}", painel=a.live)
    while True:
        try:
            passagem(b, estado)
        except Exception as e:
            log(f"ERRO: {e}", painel=a.live)
        if a.once:
            break
        time.sleep(60)


if __name__ == "__main__":
    main()
