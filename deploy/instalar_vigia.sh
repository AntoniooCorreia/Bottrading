#!/usr/bin/env bash
# Instala o vigia do bot #D6 (deploy/vigia.py) no cron: de 2 em 2 minutos atualiza sozinho a partir do GitHub, executa os comandos
# da lista fixa e envia o estado da maquina para o painel. Corre UMA vez, na pasta do repo:  bash deploy/instalar_vigia.sh
set -uo pipefail
cd "$(dirname "$0")/.."
# Ubuntu Minimal nao traz o cron
if ! command -v crontab >/dev/null; then
  sudo apt-get update -y && sudo apt-get install -y cron && sudo systemctl enable --now cron
fi
LINHA="*/2 * * * * cd $PWD && /usr/bin/python3 deploy/vigia.py >> $HOME/vigia.log 2>&1"
{ crontab -l 2>/dev/null | grep -v 'deploy/vigia.py' || true; echo "$LINHA"; } | crontab -
echo "Linha no cron:"; crontab -l | grep vigia
python3 deploy/vigia.py
echo "Vigia instalado. Log: tail -f ~/vigia.log"
