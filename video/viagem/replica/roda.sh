#!/usr/bin/env bash
# usage: roda.sh <tag> <reference.mp4>  -> waits for load < 12, renders saida/<tag>.mp4, writes metricas-<tag>.csv
set -e
cd "$(dirname "$0")"
TAG=$1; REF=$2
while [ "$(awk '{print int($1)}' /proc/loadavg)" -ge 12 ]; do sleep 20; done
python3 -I gera-fontes.py
W=$(wslpath -w .)
# Raea's own MP4 encoder darkens colors by 3-4 levels; render PNG frames and encode with ffmpeg instead.
rm -rf "saida/$TAG"
/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "cd '$W'; raea render viagem.tsx -o saida/$TAG" 2>&1 | grep -E "APPLIED|error|didn't" | grep -v usvg || true
ls saida/$TAG | head -2
FIRST=$(ls saida/$TAG/*.png | head -1); PAT=$(echo "$FIRST" | sed -E 's/[0-9]+\.png$//'); NUM=$(basename "$FIRST" .png | grep -oE '[0-9]+$')
ffmpeg -v error -y -framerate 24 -start_number $((10#$NUM)) -i "${PAT}%0${#NUM}d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 saida/$TAG.mp4
python3 -I compara.py "$REF" saida/$TAG.mp4 . $TAG
python3 -I faixas.py "$REF" saida/$TAG.mp4
