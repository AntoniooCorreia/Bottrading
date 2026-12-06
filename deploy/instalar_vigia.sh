#!/usr/bin/env bash
# Instala o vigia do bot #D6 (deploy/vigia.py) no cron: de 2 em 2 minutos atualiza sozinho a partir do GitHub, executa os comandos
# da lista fixa e envia o estado da maquina para o painel. Corre UMA vez, na pasta do repo:  bash deploy/instalar_vigia.sh
set -euo pipefail
cd "$(dirname "$0")/.."
LINHA="*/2 * * * * cd $PWD && /usr/bin/python3 deploy/vigia.py >> $HOME/vigia.log 2>&1"
( crontab -l 2>/dev/null | grep -v 'deploy/vigia.py' ; echo "$LINHA" ) | crontab -
python3 deploy/vigia.py
echo "Vigia instalado. Log: tail -f ~/vigia.log"
