"""Teste rapido da ligacao a Capital.com (corre no PC/NAS do Antonio, com o .env preenchido). Nao abre nenhuma ordem.
Uso: python live/capital_check.py      -> imprime conta, US100, regras de tamanho e as ultimas velas de 1m (nada secreto)."""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from live.capital import Capital, load_env  # noqa: E402

load_env()
c = Capital()
s = c.login()
print("Ambiente:", "DEMO" if c.demo else "REAL")
print("Contas:", [(a.get("accountName"), a.get("accountType"), a.get("currency"), a.get("balance", {}).get("balance")) for a in c.contas()])
print("Conta ativa:", c.conta())
epic = os.environ.get("CAPITAL_EPIC", "US100")
try:
    m = c.mercado(epic)
except Exception as e:
    print(f"Epic {epic} nao encontrado ({e}); a procurar 'US Tech 100'...")
    for x in c.procurar("US Tech 100")[:10]:
        print("  ", x.get("epic"), "|", x.get("instrumentName"), "|", x.get("instrumentType"))
    sys.exit(0)
ins, regras, snap = m.get("instrument", {}), m.get("dealingRules", {}), m.get("snapshot", {})
print("Instrumento:", json.dumps({k: ins.get(k) for k in ("epic", "name", "type", "currency", "lotSize", "marginFactor", "openingHours")}, default=str)[:600])
print("Regras:", json.dumps(regras)[:600])
print("Agora:", json.dumps(snap)[:300])
v = c.velas(epic, "MINUTE", 10)
print("Ultimas velas de 1m (UTC):"); print(v.tail(5).to_string())
import pandas as pd  # noqa: E402
antigo = c.velas(epic, "MINUTE", 1000, de=pd.Timestamp("2026-11-13", tz="UTC"), ate=pd.Timestamp("2026-11-13 16:00", tz="UTC"))
print("Historico de 1m a 13-11-2026 disponivel:", len(antigo), "velas")
print("Posicoes abertas:", len(c.posicoes()))
print("OK: ligacao a funcionar.")
