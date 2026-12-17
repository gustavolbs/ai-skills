#!/usr/bin/env bash
# Abre o Postiz num endereco https pelo Cloudflare Tunnel. Uso: ./publicar.sh post.seudominio.com
# Na primeira vez abre a pagina do Cloudflare para a pessoa autorizar o dominio.
set -euo pipefail
HOST="${1:?Uso: ./publicar.sh post.seudominio.com}"; DIR="${POSTIZ_DIR:-$HOME/postiz}"; NOME="${TUNEL_NOME:-postiz}"; CF="$HOME/.cloudflared"
cd "$DIR"
grep -q '^DISABLE_REGISTRATION=true' .env || { echo "Pare: crie a conta de dono em http://localhost:4007 e ponha DISABLE_REGISTRATION=true em $DIR/.env antes de abrir para a internet."; exit 1; }
if ! command -v cloudflared >/dev/null; then
  mkdir -p "$HOME/.local/bin"; A=amd64; [ "$(uname -m)" = aarch64 ] && A=arm64
  curl -fsSL -o "$HOME/.local/bin/cloudflared" "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-$A"; chmod +x "$HOME/.local/bin/cloudflared"; export PATH="$HOME/.local/bin:$PATH"
fi
[ -f "$CF/cert.pem" ] || cloudflared tunnel login
umask 077; mkdir -p tunel
ID="$(cloudflared tunnel list --name "$NOME" --output json | grep -oE '"id": *"[0-9a-f-]{36}"' | head -1 | grep -oE '[0-9a-f-]{36}' || true)"
[ -n "$ID" ] || { cloudflared tunnel create "$NOME"; ID="$(cloudflared tunnel list --name "$NOME" --output json | grep -oE '"id": *"[0-9a-f-]{36}"' | head -1 | grep -oE '[0-9a-f-]{36}')"; }
[ -f "tunel/$ID.json" ] || cloudflared tunnel token --cred-file "tunel/$ID.json" "$ID"
# MCP e o login dele respondem na raiz do endereco, direto no backend (3000); o nginx da imagem (5000) so leva /api ate la
cat > tunel/config.yml <<C
tunnel: $ID
credentials-file: /etc/cloudflared/$ID.json
ingress:
  - hostname: $HOST
    path: ^/(mcp|\.well-known/oauth-)
    service: http://postiz:3000
  - hostname: $HOST
    service: http://postiz:5000
  - service: http_status:404
C
cloudflared tunnel --config tunel/config.yml ingress validate
cloudflared tunnel route dns "$ID" "$HOST"   # sem forcar: se o nome ja existir, para aqui
sed -i "s#^POSTIZ_URL=.*#POSTIZ_URL=https://$HOST#" .env
docker compose --profile publico up -d
for _ in $(seq 60); do curl -fsS "https://$HOST/.well-known/oauth-authorization-server/mcp-oauth-dynamic" 2>/dev/null | grep -q "https://$HOST" && { echo "No ar: https://$HOST   MCP: https://$HOST/mcp-oauth-dynamic"; exit 0; }; sleep 5; done
echo "O endereco ainda nao respondeu. Veja: docker compose logs tunel postiz"; exit 1
