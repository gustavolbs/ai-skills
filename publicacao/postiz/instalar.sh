#!/usr/bin/env bash
# Instala ou atualiza o Postiz. Uso: ./instalar.sh [https://endereco-publico]   (pasta: POSTIZ_DIR, padrao ~/postiz)
# SO_PREPARAR=1 monta e valida os arquivos sem subir nada.
set -euo pipefail
AQUI="$(cd "$(dirname "$0")" && pwd)"; DIR="${POSTIZ_DIR:-$HOME/postiz}"; URL="${1:-}"
command -v docker >/dev/null || { echo "Falta o Docker."; exit 1; }
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull -q --ff-only; else git clone -q --depth 1 https://github.com/gitroomhq/postiz-docker-compose.git "$DIR"; fi
cp "$AQUI/docker-compose.override.yaml" "$DIR/"
cd "$DIR"
if [ ! -f .env ]; then
  umask 077
  { echo "POSTIZ_URL=${URL:-http://localhost:4007}"; echo "JWT_SECRET=$(openssl rand -hex 32)"; echo "DB_PASSWORD=$(openssl rand -hex 24)"
    echo "DISABLE_REGISTRATION=false"; echo "INSTAGRAM_APP_ID="; echo "INSTAGRAM_APP_SECRET="; echo "TUNNEL_TOKEN="; } > .env
elif [ -n "$URL" ]; then
  awk -v u="$URL" '/^POSTIZ_URL=/{$0="POSTIZ_URL=" u}1' .env > .env.novo && cat .env.novo > .env && rm .env.novo
fi
docker compose config -q && echo "Configuracao valida em $DIR"
[ "${SO_PREPARAR:-}" = 1 ] && exit 0
P=(); grep -q '^TUNNEL_TOKEN=.' .env && P=(--profile publico)
docker compose ${P[@]+"${P[@]}"} up -d
for _ in $(seq 60); do curl -fsS -o /dev/null http://localhost:4007 2>/dev/null && { echo "Postiz no ar: http://localhost:4007"; exit 0; }; sleep 5; done
echo "Nao respondeu em 5 minutos. Veja: docker compose logs postiz"; exit 1
