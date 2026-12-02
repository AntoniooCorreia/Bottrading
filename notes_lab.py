"""Junta a opiniao do Antonio (pagina Revisao de trades -> tabela trade_notes) a mecanica dos testes.
Para cada teste com notas: o que as trades em que ele "tinha entrado" tem de diferente das outras (resultado, sessao, lado,
hora, risco, e as variaveis do journal do bot), e que tags aparecem nas perdidas. Sai uma lista de REGRAS CANDIDATAS
(filtros simples, parametros fixos) que o agente regista no IDEAS.md ANTES de testar - nunca se testam as notas nas
mesmas trades em que foram escritas sem o dizer (e uma pista, nao uma prova).
Uso: python notes_lab.py [--min 15]
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.request
from collections import Counter, defaultdict

import pandas as pd

from sr import supa


def notas() -> pd.DataFrame:
    req = urllib.request.Request(f"{supa.URL}/rest/v1/trade_notes?select=*&limit=10000",
                                 headers={"apikey": supa.PUBLISHABLE, "Authorization": f"Bearer {supa.PUBLISHABLE}"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return pd.DataFrame(json.load(r))


def trades_nq() -> dict:
    """Variaveis das trades dos testes NQ com grafico (web/bt/*/trades.json), por chave teste|entrada."""
    out = {}
    for d in ("nq-cont", "nq-bionic"):
        p = os.path.join("web", "bt", d, "trades.json")
        if os.path.exists(p):
            for t in json.load(open(p)):
                out[f"{t['num']}|{t['entrada_t']}"] = t
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int, default=15, help="notas minimas num teste para propor regras")
    a = ap.parse_args()
    n = notas()
    if n.empty:
        print("Ainda nao ha notas do Antonio (pagina Revisao de trades).")
        return
    tr = trades_nq()
    print(f"{len(n)} notas do Antonio em {n['teste'].nunique()} testes\n")
    for teste, g in n.groupby("teste"):
        print(f"== {teste}: {len(g)} notas")
        g = g.copy()
        g["r"] = pd.to_numeric(g["r"], errors="coerce")
        for k, h in g.groupby(g["tinha_entrado"].fillna("sem resposta")):
            print(f"   tinha entrado = {k:13s} {len(h):3d} trades, R medio {h['r'].mean():+.2f}, ganhas {100 * (h['r'] > 0).mean():.0f}%")
        for k, h in g.groupby(g["nota"].fillna("-")):
            print(f"   nota {k}: {len(h)} trades, R medio {h['r'].mean():+.2f}")
        tags = Counter(t for ts in g["tags"] for t in (ts or []))
        perdas = Counter(t for ts, r in zip(g["tags"], g["r"]) if r is not None and r <= 0 for t in (ts or []))
        if tags:
            print("   tags mais usadas: " + ", ".join(f"{k} ({v}, {perdas.get(k, 0)} em perdas)" for k, v in tags.most_common(8)))
        # variaveis da mecanica nas trades que ele tinha entrado vs nao
        feats = defaultdict(lambda: defaultdict(list))
        for _, x in g.iterrows():
            t = tr.get(x["trade_key"])
            if not t or x["tinha_entrado"] not in ("sim", "nao"):
                continue
            hora = pd.Timestamp(t["entrada_t"], unit="s", tz="UTC").tz_convert("America/New_York").hour
            for f, v in (("sessao", t.get("sessao")), ("lado", t.get("lado")), ("hora NY", hora), ("risco pts", t.get("risco"))):
                feats[f][x["tinha_entrado"]].append(v)
        regras = []
        for f, d in feats.items():
            s, no = d.get("sim", []), d.get("nao", [])
            if not s or not no:
                continue
            if isinstance(s[0], (int, float)):
                print(f"   {f}: tinha entrado media {pd.Series(s).mean():.1f} vs nao {pd.Series(no).mean():.1f}")
                if abs(pd.Series(s).median() - pd.Series(no).median()) > 0.25 * (pd.Series(s + no).std() or 1):
                    regras.append(f"filtro de {f} perto do que escolhes (mediana {pd.Series(s).median():.1f}; nas que recusas {pd.Series(no).median():.1f})")
            else:
                cs, cn = Counter(s), Counter(no)
                print(f"   {f}: tinha entrado {dict(cs)} | nao {dict(cn)}")
                for k in cs:
                    ps, pn = cs[k] / len(s), cn.get(k, 0) / len(no)
                    if ps - pn > 0.25:
                        regras.append(f"so {f} = {k} ({ps:.0%} das que escolhes, {pn:.0%} das que recusas)")
        for k, v in perdas.most_common(3):
            if v >= 3:
                regras.append(f"evitar o que marcas como '{k}' ({v} perdas) - traduzir em regra mecanica")
        if len(g) >= a.min and regras:
            print("   REGRAS CANDIDATAS (registar no IDEAS.md antes de testar; vistas nas mesmas trades = so pista):")
            for r in regras:
                print("    - " + r)
        elif len(g) < a.min:
            print(f"   (faltam {a.min - len(g)} notas para propor regras)")
        print()


if __name__ == "__main__":
    main()
