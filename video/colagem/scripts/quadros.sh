#!/usr/bin/env bash
# Tira um PNG 1080x1920 por cena de um cenas.html e junta numa folha.
# Uso: bash quadros.sh <pasta-com-cenas.html> [numero-de-cenas=6]
set -euo pipefail
dir=$(cd "$1" && pwd); n=${2:-6}
mkdir -p "$dir/quadros"
for i in $(seq 1 "$n"); do
  google-chrome --headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files \
    --window-size=1080,1920 --virtual-time-budget=3000 \
    --screenshot="$dir/quadros/cena$i.png" "file://$dir/cenas.html#$i" 2>/dev/null
done
ffmpeg -v error -y -i "$dir/quadros/cena%d.png" -frames:v 1 \
  -vf "scale=360:-1,pad=376:656:8:8:#222222,tile=${n}x1" "$dir/quadros/folha.png"
echo "$dir/quadros/folha.png"
