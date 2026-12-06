"""Vigia do bot #D6 na maquina (VM Oracle / QNAP). Corre de 2 em 2 minutos pelo cron (deploy/instalar_vigia.sh). So biblioteca padrao.

Pedido do Antonio (2026-12-06): "quero que comuniques com esse pc para o conseguires sempre atualizar e comunicar com ele".
Sem portas abertas na maquina: ela e que vai buscar tudo.
1) Atualiza sozinho: se o GitHub (main) tem commits novos -> git pull + docker compose up -d --build.
2) Comandos: le o state "nas_cmd" do Supabase {"id": n, "cmd": ...}; so aceita a lista fixa COMANDOS (nada de comandos livres).
3) Estado: grava o state "nas_host" (commit, contentor, ultimas linhas do log, ultimo comando) -> o Claude ve tudo no Supabase.
"""
import json
import os
import subprocess
import time
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPOSE = ["docker", "compose", "-f", "deploy/docker-compose.nas.yml"]
URL = "https://ctyndeyumrvcwlxzdgnz.supabase.co"
PUBLISHABLE = "sb_publishable_hMd_xtAGBa1zcJY30QRNIA_LupFPdfp"
FEITO = os.path.join(os.path.expanduser("~"), ".vigia_ultimo_cmd")   # fora de data/live (essa pasta e do contentor, dono root)
COMANDOS = {
    "atualizar": [COMPOSE + ["up", "-d", "--build"]],
    "reiniciar": [COMPOSE + ["restart"]],
    "parar": [COMPOSE + ["stop"]],
    "arrancar": [COMPOSE + ["up", "-d"]],
    "logs": [],          # so envia mais linhas de log no estado
}


def sh(cmd, timeout=900):
    r = subprocess.run(cmd, cwd=RAIZ, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


def token():
    for linha in open(os.path.join(RAIZ, ".env")):
        if linha.startswith("BT_WRITE_TOKEN="):
            return linha.split("=", 1)[1].strip()
    return ""


def ler_cmd():
    req = urllib.request.Request(f"{URL}/rest/v1/state?key=eq.nas_cmd&select=value",
                                 headers={"apikey": PUBLISHABLE, "Authorization": f"Bearer {PUBLISHABLE}"})
    try:
        rows = json.load(urllib.request.urlopen(req, timeout=20))
        return rows[0]["value"] if rows else None
    except Exception:
        return None


def gravar(valor):
    body = json.dumps({"p_token": token(), "p_key": "nas_host", "p_value": valor}).encode()
    req = urllib.request.Request(f"{URL}/rest/v1/rpc/set_state", data=body, method="POST", headers={
        "apikey": PUBLISHABLE, "Authorization": f"Bearer {PUBLISHABLE}", "Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=20)
    except Exception as e:
        print("nao gravou o estado:", e)


def main():
    estado = {"hora": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + " UTC", "atualizou": False, "erros": []}
    # 1) atualizacao automatica
    rc, out = sh(["git", "fetch", "-q", "origin", "main"], 120)
    if rc == 0:
        _, local = sh(["git", "rev-parse", "HEAD"])
        _, remoto = sh(["git", "rev-parse", "origin/main"])
        if local != remoto:
            rc, out = sh(["git", "pull", "-q", "--ff-only", "origin", "main"], 120)
            if rc == 0:
                rc, out = sh(COMPOSE + ["up", "-d", "--build"])
                estado["atualizou"] = rc == 0
            if rc != 0:
                estado["erros"].append(out[-1500:])
    else:
        estado["erros"].append("git fetch: " + out[-500:])
    # 2) comandos da lista fixa
    linhas_log = 40
    cmd = ler_cmd()
    if isinstance(cmd, dict) and cmd.get("id") is not None:
        feito = open(FEITO).read().strip() if os.path.exists(FEITO) else ""
        if str(cmd["id"]) != feito:
            nome = str(cmd.get("cmd", ""))
            if nome in COMANDOS:
                saidas = [sh(c)[1][-800:] for c in COMANDOS[nome]]
                if nome == "logs":
                    linhas_log = 300
                estado["ultimo_cmd"] = {"id": cmd["id"], "cmd": nome, "resultado": saidas}
            else:
                estado["ultimo_cmd"] = {"id": cmd["id"], "cmd": nome, "resultado": "recusado: nao esta na lista"}
            try:
                open(FEITO, "w").write(str(cmd["id"]))
            except OSError as e:
                estado["erros"].append(f"nao gravou o id do comando: {e}")
    # 3) estado da maquina
    estado["commit"] = sh(["git", "log", "-1", "--format=%h %cd %s", "--date=iso"])[1]
    estado["contentor"] = sh(COMPOSE + ["ps", "--format", "{{.Name}} {{.State}} {{.Status}}"])[1]
    estado["log"] = sh(COMPOSE + ["logs", "--no-color", "--tail", str(linhas_log)])[1][-12000:]
    estado["disco"] = sh(["df", "-h", "/"])[1].splitlines()[-1]
    gravar(estado)
    print(estado["hora"], "atualizou" if estado["atualizou"] else "sem novidades", estado.get("ultimo_cmd", ""))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:   # mesmo com erro, o Claude tem de ver o que se passa
        gravar({"hora": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()) + " UTC", "erros": [f"vigia falhou: {e!r}"]})
        raise
