#!/usr/bin/env bash
# Render the Colagem test in Raea (Windows) and encode it. Usage: ./roda.sh [frames, e.g. 0,90,200]
set -euo pipefail
cd "$(dirname "$0")"
load=$(cut -d' ' -f1 /proc/loadavg)
if [ "${FORCE:-0}" != 1 ] && awk "BEGIN{exit !($load > 12)}"; then echo "load $load > 12: wait"; exit 3; fi
W=/mnt/c/Users/gusta/AppData/Local/Temp/colagem-jorge
mkdir -p "$W/fontes" "$W/recortes"
cp ../fontes/*.ttf "$W/fontes/"; cp ../cliente-sumiu/recortes/{fone,dedo}.png "$W/recortes/"; cp folhas.html "$W/"
rm -rf "$W/q"
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "cd \$env:TEMP\\colagem-jorge; raea render folhas.html -o q ${1:+--at $1}" | tail -2
rm -rf quadros && mkdir quadros && cp "$W"/q/frame-*.png quadros/
if [ -z "${1:-}" ]; then
  ffmpeg -loglevel error -y -framerate 24 -i quadros/frame-%05d.png -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -threads 4 seu-jorge.mp4
  echo "ok seu-jorge.mp4"
fi
