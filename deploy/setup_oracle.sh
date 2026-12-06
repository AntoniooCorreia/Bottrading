#!/usr/bin/env bash
# Instala o bot #D6 numa VM Ubuntu (Oracle Cloud Always Free ou Google Cloud e2-micro). Corre UMA vez:
#   curl -fsSL https://raw.githubusercontent.com/AntoniooCorreia/Bottrading/main/deploy/setup_oracle.sh | bash
set -euo pipefail
sudo apt-get update -y
sudo apt-get install -y git ca-certificates curl nano
if ! command -v docker >/dev/null; then
  # imagens Ubuntu muito novas podem ainda nao estar no get.docker.com: nesse caso usa o Docker do Ubuntu
  curl -fsSL https://get.docker.com | sudo sh || sudo apt-get install -y docker.io docker-compose-v2
  sudo usermod -aG docker "$USER"
fi
# 1 GB de RAM (e2-micro): swap de 2 GB para o pandas nao morrer
if [ "$(free -m | awk '/Mem:/ {print $2}')" -lt 2000 ] && [ ! -f /swapfile ]; then
  sudo fallocate -l 2G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile
  echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
fi
[ -d ~/Bottrading ] || git clone https://github.com/AntoniooCorreia/Bottrading.git ~/Bottrading
cd ~/Bottrading
[ -f .env ] || cp .env.example .env
echo
echo "Feito. Agora: nano ~/Bottrading/.env  (preenche a chave, a password da API, o email e o BT_WRITE_TOKEN)"
echo "Depois:      cd ~/Bottrading && sudo docker compose -f deploy/docker-compose.nas.yml up -d --build"
echo "Por fim:     sudo usermod -aG docker \$USER && newgrp docker  (uma vez) e  bash deploy/instalar_vigia.sh"
echo "             (o vigia atualiza o bot sozinho a partir do GitHub e envia o estado da maquina para o Claude ver)"
