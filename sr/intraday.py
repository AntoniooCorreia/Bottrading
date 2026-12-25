"""Motor intraday com stops e alvos ao PRECO (2026-12-04, noite de testes NQ).

O motor de swing (sr/swing.py) so faz stops em multiplos de ATR. Os modelos intraday (ORB, ICT, sweeps de sessao) precisam de
stops no grafico (fim da vela, fim da wick, outro lado do range). Aqui cada ideia e uma funcao m1 -> lista de sinais:
    (i, lado, entrada, stop, alvo, i_fim)
i = vela de 1m onde entra (mercado: entrada = abertura dessa vela; limite: o preco do limite, ja confirmado que tocou nessa vela),
lado +1/-1, alvo = nan para sem alvo, i_fim = vela em cuja ABERTURA sai se nada bateu antes.
Simulacao: 1 trade de cada vez; em cada vela verifica primeiro o stop e depois o alvo (conservador); se a vela abre para la do
stop/alvo, sai na abertura. R = lado*(saida-entrada)/risco - custo/risco. Nada usa velas futuras: so o sinal decide quando entra.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

NY = "America/New_York"


def tempo(m1: pd.DataFrame) -> dict:
    """Arrays de apoio em horas de Nova Iorque: minuto do dia, dia (data NY), dia de negociacao (comeca as 18:00)."""
    ny = m1.index.tz_convert(NY)
    mins = np.asarray(ny.hour * 60 + ny.minute)
    dia = np.asarray(ny.normalize().tz_localize(None).asi8)
    tday = np.asarray((ny + pd.Timedelta(hours=6)).normalize().tz_localize(None).asi8)
    # minuto NY em que o mercado fecha nesse dia (9999 = dia normal); pedido do Antonio 2026-12-06: sair 5 min antes do fecho
    from sr.calendario import FECHO_CEDO
    datas = ny.normalize().tz_localize(None)
    fecho = np.asarray(pd.Index(datas.strftime("%Y-%m-%d")).map(lambda d: FECHO_CEDO.get(d, 9999)) if len(FECHO_CEDO) else [9999] * len(ny))
    return {"mins": mins, "dia": dia, "tday": tday, "dow": np.asarray(ny.dayofweek), "fecho": fecho}


def simular(m1: pd.DataFrame, sinais: list, custo: float, min_risk_cost: float = 4.0, return_open: bool = False,
            parcial: float = 0.0, be: float = 0.0, trava: float = 0.0) -> pd.DataFrame:
    """trava (#807, 2026-12-25): com be > 0, o stop passa para entrada + trava*risco em vez da entrada (0 = BE como antes).
    Conservador: se a vela que toca o gatilho tambem toca a trava, sai na trava nessa vela."""
    """be > 0 (#725, 2026-12-06): quando o preco chega a entrada + be*risco o stop passa para a entrada (posicao inteira).
    Conservador: se a vela que toca o nivel tambem volta a entrada, sai a 0 nessa vela."""
    """parcial > 0 (#700, pedido do Antonio 2026-12-05): quando o preco chega a entrada + parcial*risco fecha METADE ai e o stop do
    resto passa para a entrada. Conservador: se a vela que toca o nivel parcial tambem volta a entrada, o resto sai a 0."""
    o, h, l = (m1[k].to_numpy() for k in ("open", "high", "low"))
    n = len(m1)
    out, livre = [], 0
    for sinal in sorted(sinais, key=lambda s: s[0]):
        (i, lado, ent, stop, alvo, i_fim) = sinal[:6]
        niv_parcial = sinal[6] if len(sinal) > 6 else np.nan   # #773 (2026-12-07): preco da saida parcial por trade (ex.: DOL)
        if i < livre or i >= n:
            continue
        risco = abs(ent - stop)
        if not np.isfinite(risco) or risco <= 0 or risco < min_risk_cost * custo or (lado * (ent - stop)) <= 0:
            continue
        aberta = int(i_fim) >= n   # demo: a saida ainda nao chegou
        i_fim = n if aberta else min(int(i_fim), n - 1)
        saida, j_out, motivo = None, i_fim, "tempo"
        meia = None   # preco da metade fechada (parcial)
        nivel = niv_parcial if np.isfinite(niv_parcial) else (ent + lado * parcial * risco if parcial > 0 else np.nan)
        nivel_be = ent + lado * be * risco if be > 0 else np.nan
        movido = False
        for j in range(i, i_fim):
            if meia is not None:   # metade ja fechada: stop na entrada
                stop = ent
            elif movido:   # breakeven / trava: stop na entrada (+ trava)
                stop = ent + lado * trava * risco
            if j > i:   # abertura para la do stop/alvo
                if (lado == 1 and o[j] <= stop) or (lado == -1 and o[j] >= stop):
                    saida, j_out, motivo = o[j], j, "stop"; break
                if np.isfinite(alvo) and ((lado == 1 and o[j] >= alvo) or (lado == -1 and o[j] <= alvo)):
                    saida, j_out, motivo = o[j], j, "alvo"; break
            if (lado == 1 and l[j] <= stop) or (lado == -1 and h[j] >= stop):
                saida, j_out, motivo = stop, j, "stop"; break
            if meia is None and np.isfinite(nivel) and ((lado == 1 and h[j] >= nivel) or (lado == -1 and l[j] <= nivel)) \
                    and not (np.isfinite(alvo) and lado * (alvo - nivel) <= 0):
                meia = nivel if j == i or lado * (o[j] - nivel) < 0 else o[j]
                if (lado == 1 and l[j] <= ent) or (lado == -1 and h[j] >= ent):   # na mesma vela volta a entrada
                    saida, j_out, motivo = ent, j, "parcial+be"; break
            if np.isfinite(alvo) and ((lado == 1 and h[j] >= alvo) or (lado == -1 and l[j] <= alvo)):
                saida, j_out, motivo = alvo, j, "alvo"; break
            if not movido and np.isfinite(nivel_be) and ((lado == 1 and h[j] >= nivel_be) or (lado == -1 and l[j] <= nivel_be)):
                movido = True
                lock = ent + lado * trava * risco
                if (lado == 1 and l[j] <= lock) or (lado == -1 and h[j] >= lock):   # na mesma vela volta a entrada (+ trava)
                    saida, j_out, motivo = lock, j, "be"; break
        if saida is None and aberta:
            if return_open:
                out.append({"t0": m1.index[i], "t1": None, "lado": lado, "ent": ent, "stop": stop, "alvo": alvo,
                            "saida": None, "R": None, "risco": risco, "motivo": None, "meia": meia, "nivel": nivel})
            livre = n
            continue
        if saida is None:
            saida = o[i_fim]
        if meia is not None:
            R = 0.5 * lado * (meia - ent) / risco + 0.5 * lado * (saida - ent) / risco - custo / risco
            if motivo == "stop":
                motivo = "parcial+be"
        else:
            if movido and motivo == "stop":
                motivo = "be"
            R = lado * (saida - ent) / risco - custo / risco
        out.append({"t0": m1.index[i], "t1": m1.index[j_out], "lado": lado, "ent": ent, "stop": ent - lado * risco, "alvo": alvo,
                    "saida": saida, "R": R, "risco": risco, "motivo": motivo, "meia": meia, "nivel": nivel})
        livre = j_out + 1
    return pd.DataFrame(out)


def mapa_fim(T: dict, ate_min: int) -> np.ndarray:
    """Para cada vela, o indice da 1.a vela do MESMO dia NY com minuto >= ate_min (sai na abertura dessa vela).
    Nos dias de fecho cedo (sr/calendario.py) o limite passa a 5 min antes do fecho (nunca fica aberta pelo feriado/fim de semana)."""
    mins, dia = T["mins"], T["dia"]
    n = len(mins)
    lim = np.minimum(ate_min, T["fecho"] - 5) if "fecho" in T else np.full(n, ate_min)
    res = np.full(n, n - 1)
    nxt = n - 1
    for k in range(n - 1, -1, -1):
        if k == n - 1 or dia[k] != dia[k + 1]:
            nxt = k + 1 if k + 1 < n else n - 1   # sem vela >= ate_min nesse dia: sai na 1.a vela do dia seguinte
        if mins[k] >= lim[k]:
            nxt = k
        res[k] = nxt
    return res


def rng_sessao(m1: pd.DataFrame, T: dict, ini: int, fim: int, chave: str = "dia") -> pd.DataFrame:
    """Maximo/minimo de cada dia entre os minutos NY [ini, fim) e o indice da ultima vela dessa janela."""
    mins = T["mins"]
    sel = (mins >= ini) & (mins < fim)
    df = pd.DataFrame({"h": m1["high"].to_numpy()[sel], "l": m1["low"].to_numpy()[sel], "k": T[chave][sel],
                       "i": np.nonzero(sel)[0]})
    return df.groupby("k").agg(h=("h", "max"), l=("l", "min"), i0=("i", "min"), i1=("i", "max"))
