"""Ficha de cada trade do NQ (pedido do Antonio, 2026-12-02): porque da entrada, estrutura do mercado, entry model e a
observacao do Claude. Tudo calculado so com o que se sabia ATE a entrada (estrutura), mais o que aconteceu depois (observacao).

Uso:
    ctx = Contexto(m1_ajustado)            # velas de 1m (indice UTC), as mesmas do backtest
    f = ficha(ctx, trade, a, porque, modelo)  # a = ajuste do roll (preco ajustado - preco real) para mostrar precos reais
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"
H = 3600


def _ny(ts) -> str:
    return pd.Timestamp(ts).tz_convert(NY).strftime("%H:%M")


class Contexto:
    """Pre-calcula velas de 1h e diarias (dia de futuros: 18:00 -> 17:00 NY) e os swings de 1h confirmados."""

    def __init__(self, m1: pd.DataFrame):
        self.m1 = m1
        self.t1 = m1.index.as_unit("s").asi8
        self.h, self.l = m1["high"].to_numpy(), m1["low"].to_numpy()
        h1 = m1.resample("1h").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
        self.h1t = h1.index.as_unit("s").asi8 + H           # hora em que a vela fica fechada
        self.h1h, self.h1l, self.h1c = h1["high"].to_numpy(), h1["low"].to_numpy(), h1["close"].to_numpy()
        hh, ll, n = self.h1h, self.h1l, len(h1)
        sh, sl = [], []
        for j in range(2, n - 2):   # fractal 2+2: so fica conhecido 2 horas depois
            if hh[j] == hh[j - 2:j + 3].max():
                sh.append((self.h1t[j + 2], hh[j]))
            if ll[j] == ll[j - 2:j + 3].min():
                sl.append((self.h1t[j + 2], ll[j]))
        self.sh_t = np.array([x[0] for x in sh]); self.sh_p = np.array([x[1] for x in sh])
        self.sl_t = np.array([x[0] for x in sl]); self.sl_p = np.array([x[1] for x in sl])
        ny = m1.index.tz_convert(NY)
        day = (ny + pd.Timedelta(hours=6)).normalize()
        d = m1.groupby(day).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
        self.d_day = d.index
        self.d_h, self.d_l, self.d_c = d["high"].to_numpy(), d["low"].to_numpy(), d["close"].to_numpy()
        self.d_ma = pd.Series(self.d_c).rolling(20).mean().to_numpy()
        self.d_end = np.array([int((x + pd.Timedelta(hours=18)).timestamp()) for x in self.d_day])   # 17:00 NY ~ fim do dia

    def estrutura(self, ts: int, side: int, px: float, a: float) -> tuple[str, dict]:
        """Texto + dados da estrutura no momento ts (segundos UTC), so com informacao ja conhecida."""
        k = np.searchsorted(self.sh_t, ts, side="right"); q = np.searchsorted(self.sl_t, ts, side="right")
        e1 = "sem swings suficientes"
        trend = 0
        if k >= 2 and q >= 2:
            h_up, l_up = self.sh_p[k - 1] > self.sh_p[k - 2], self.sl_p[q - 1] > self.sl_p[q - 2]
            if h_up and l_up:
                trend, e1 = 1, f"ALTA (topo {self.sh_p[k - 1] - a:.2f} > {self.sh_p[k - 2] - a:.2f} e fundo {self.sl_p[q - 1] - a:.2f} > {self.sl_p[q - 2] - a:.2f})"
            elif not h_up and not l_up:
                trend, e1 = -1, f"BAIXA (topo {self.sh_p[k - 1] - a:.2f} < {self.sh_p[k - 2] - a:.2f} e fundo {self.sl_p[q - 1] - a:.2f} < {self.sl_p[q - 2] - a:.2f})"
            else:
                e1 = "LATERAL / em transicao (topos e fundos nao concordam)"
            if px > self.sh_p[k - 1]:
                e1 += f"; preco ja acima do ultimo topo de 1h ({self.sh_p[k - 1] - a:.2f}) = quebra de estrutura para cima"
            elif px < self.sl_p[q - 1]:
                e1 += f"; preco ja abaixo do ultimo fundo de 1h ({self.sl_p[q - 1] - a:.2f}) = quebra de estrutura para baixo"
        # diario: o dia anterior completo e a media de 20 dias
        di = np.searchsorted(self.d_end, ts, side="right") - 1
        e2, dtr, pos = "", 0, None
        if di >= 0:
            pdh, pdl = self.d_h[di], self.d_l[di]
            if px > pdh:
                e2 = f"acima do maximo de ontem (PDH {pdh - a:.2f})"
            elif px < pdl:
                e2 = f"abaixo do minimo de ontem (PDL {pdl - a:.2f})"
            else:
                pos = (px - pdl) / max(pdh - pdl, 1e-9)
                e2 = f"dentro do range de ontem, a {pos:.0%} ({'premium' if pos > 0.5 else 'discount'})"
            if np.isfinite(self.d_ma[di]):
                dtr = 1 if self.d_c[di] > self.d_ma[di] else -1
                e2 = f"{'ALTA' if dtr == 1 else 'BAIXA'} (fecho de ontem {'acima' if dtr == 1 else 'abaixo'} da media de 20 dias); preco " + e2
        # range das ultimas 24h
        i = np.searchsorted(self.t1, ts, side="right")
        j = np.searchsorted(self.t1, ts - 24 * H, side="left")
        hi24, lo24 = self.h[j:i].max(), self.l[j:i].min()
        p24 = (px - lo24) / max(hi24 - lo24, 1e-9)
        lado = "long" if side == 1 else "short"
        al = [x for x, v in (("1h", trend), ("diario", dtr)) if v == side]
        co = [x for x, v in (("1h", trend), ("diario", dtr)) if v == -side]
        concl = (f"O {lado} esta A FAVOR do " + " e do ".join(al) if al else "") + \
                ("; " if al and co else "") + (f"CONTRA o " + " e o ".join(co) if co else "") + \
                ("" if al or co else f"Sem tendencia clara para o {lado}")
        e2 = e2 or "sem dados suficientes"
        txt = (f"1h: {e1}. Diario: {e2}. Range das ultimas 24h: {p24:.0%} ({'premium' if p24 > 0.5 else 'discount'}). {concl}.")
        return txt, {"t1h": trend, "tdia": dtr, "p24": p24, "contra": len(co), "favor": len(al)}

    def depois(self, t0: int, t1: int, side: int, ent: float, sl: float, tp: float, minutos: int = 120) -> dict:
        """MFE/MAE dentro da trade e se o preco foi ao alvo / ao stop original nos `minutos` depois da saida."""
        risk = abs(ent - sl) or 1e-9
        i0, i1 = np.searchsorted(self.t1, t0, side="right"), np.searchsorted(self.t1, t1, side="right")
        i2 = np.searchsorted(self.t1, t1 + minutos * 60, side="right")
        h, l = self.h[i0:i1], self.l[i0:i1]
        if side == 1:
            mfe, mae = ((h.max() - ent) / risk if len(h) else 0.0), ((ent - l.min()) / risk if len(l) else 0.0)
            tp_dep = bool(len(self.h[i1:i2]) and self.h[i1:i2].max() >= tp)
            sl_dep = bool(len(self.l[i1:i2]) and self.l[i1:i2].min() <= sl)
        else:
            mfe, mae = ((ent - l.min()) / risk if len(l) else 0.0), ((h.max() - ent) / risk if len(h) else 0.0)
            tp_dep = bool(len(self.l[i1:i2]) and self.l[i1:i2].min() <= tp)
            sl_dep = bool(len(self.h[i1:i2]) and self.h[i1:i2].max() >= sl)
        return {"mfe": max(mfe, 0.0), "mae": max(mae, 0.0), "tp_depois": tp_dep, "sl_depois": sl_dep, "min": int((t1 - t0) / 60)}


def observacao(e: dict, d: dict, R: float, be: bool, risk_pts: float, cost_pts: float, side: int, rr_tp: float) -> str:
    """A opiniao do Claude sobre a trade: regras fixas, escritas antes de olhar para os resultados (ver IDEAS.md 2026-12-02)."""
    o = []
    win, loss = R > 0.05, R < -0.05
    if be and d["tp_depois"]:
        o.append(f"Foi a BE e a seguir o preco foi ao TP (chegou a +{d['mfe']:.2f}R antes): o BE estava cedo demais nesta.")
    elif be:
        o.append(f"BE bem posto: chegou a +{d['mfe']:.2f}R, voltou a entrada e nao foi ao alvo; sem o BE era perda.")
    elif loss and d["mfe"] >= 0.8:
        o.append(f"Chegou a +{d['mfe']:.2f}R e devolveu tudo ate ao stop: aqui um parcial ou BE a 1R salvava a trade.")
    elif loss and d["mfe"] < 0.2:
        o.append("Nunca andou a favor (menos de 0.2R): falsa partida, a confirmacao nao tinha forca.")
    elif loss and d["tp_depois"]:
        o.append("Tirou o stop e depois foi ao alvo: stop apertado demais / caca de stops por baixo da wick.")
    elif loss:
        o.append(f"Perda normal do setup: andou +{d['mfe']:.2f}R a favor e nao teve forca para o alvo.")
    elif win and d["mae"] < 0.3:
        o.append(f"Trade limpa: quase nao andou contra (-{d['mae']:.2f}R) e entregou.")
    elif win:
        o.append(f"Ganhou mas sofreu ate -{min(d['mae'], 1):.2f}R antes de andar: entrada cedo; esperar mais confirmacao melhorava o R.")
    if e["contra"] == 2:
        o.append("Estava contra o 1h E o diario: eu nao pegava nesta.")
    elif e["contra"] == 1 and e["favor"] == 0:
        o.append("Contra uma das tendencias e sem nenhuma a favor: setup fraco.")
    elif e["favor"] == 2:
        o.append("Tudo alinhado (1h e diario a favor): era das boas para tamanho normal.")
    if side == 1 and e["p24"] > 0.75:
        o.append(f"Long em premium ({e['p24']:.0%} do range de 24h): compra cara, pouco espaco ate ao topo.")
    elif side == -1 and e["p24"] < 0.25:
        o.append(f"Short em discount ({e['p24']:.0%} do range de 24h): venda barata, pouco espaco ate ao fundo.")
    cr = cost_pts / max(risk_pts, 1e-9)
    if cr >= 0.12:
        o.append(f"Stop curto ({risk_pts:.1f} pts): so os custos levam {cr:.2f}R; com stops destes nao ha vantagem que sobreviva.")
    if rr_tp < 1.05:
        o.append(f"Alvo a {rr_tp:.2f}R: com win rate abaixo de 55% isto nao paga.")
    return " ".join(o) if o else "Trade normal do setup, sem nada a apontar."


def ficha(ctx: Contexto, r, a: float, porque: str, modelo: str, cost_pts: float) -> dict:
    """r: linha do backtest (entry_time, exit_time, side, ent, sl, tp, R, risk_pts, be). a: ajuste do roll."""
    t0, t1 = int(pd.Timestamp(r["entry_time"]).timestamp()), int(pd.Timestamp(r["exit_time"]).timestamp())
    side = int(r["side"])
    est, e = ctx.estrutura(t0, side, float(r["ent"]), a)
    d = ctx.depois(t0, t1, side, float(r["ent"]), float(r["sl"]), float(r["tp"]))
    rr_tp = abs(float(r["tp"]) - float(r["ent"])) / max(float(r["risk_pts"]), 1e-9)
    obs = observacao(e, d, float(r["R"]), bool(r.get("be", False)) and abs(float(r["R"])) < 0.1, float(r["risk_pts"]), cost_pts, side, rr_tp)
    obs += f" (MFE +{d['mfe']:.2f}R, MAE -{min(d['mae'], 1.0):.2f}R, {d['min']} min.)"
    return {"porque": porque, "estrutura": est, "modelo": modelo, "obs": obs}
