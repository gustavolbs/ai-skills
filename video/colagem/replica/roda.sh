#!/usr/bin/env bash
# One loop pass: render rep.html in Raea (Windows), pull frames back, compare with the template.
# Usage: ./roda.sh path/to/ref.npy [frames, e.g. 0,60,119]   (no frames = all 120)
set -euo pipefail
cd "$(dirname "$0")"
REF=$1; AT=${2:-}
load=$(cut -d' ' -f1 /proc/loadavg)
if [ "${FORCE:-0}" != 1 ] && awk "BEGIN{exit !($load > 12)}"; then echo "load $load > 12: wait"; exit 3; fi
W=/mnt/c/Users/gusta/AppData/Local/Temp/colagem-rep
mkdir -p "$W/assets" "$W/fontes"
cp ../fontes/*.ttf "$W/fontes/"
cp assets/*.png "$W/assets/"
python3 -I gera_curvas.py > "$W/curvas.js"
cp rep.html "$W/"
rm -rf "$W/q"
PS=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
"$PS" -NoProfile -Command "cd \$env:TEMP\\colagem-rep; raea render rep.html -o q ${AT:+--at $AT}" | tail -3
rm -rf quadros && mkdir quadros && cp "$W"/q/frame-*.png quadros/
if [ -z "$AT" ]; then
  echo "== replica PNG frames vs template"; python3 -I compara.py "$REF" quadros metricas-png.csv lado-a-lado-png.png
  # the template is x264 CRF 26 yuv420p bt709 (read from its SEI): encode the replica the same way before comparing
  ffmpeg -loglevel error -y -framerate 24 -i quadros/frame-%05d.png -c:v libx264 -preset slower -crf 26 -pix_fmt yuv420p \
    -colorspace bt709 -color_primaries bt709 -color_trc bt709 -threads 4 quadros/rep.mp4
  echo "== replica encoded like the template vs template"; python3 -I compara.py "$REF" quadros/rep.mp4 metricas.csv lado-a-lado.png
fi
