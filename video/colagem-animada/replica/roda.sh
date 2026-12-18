#!/bin/bash
# usage: roda.sh vN -> Raea PNG frames, x264 encode like the reference, metrics
set -e; cd /mnt/c/Users/gusta/raea-teste/colagem2; V=$1
until awk '{exit !($1<12)}' /proc/loadavg; do sleep 20; done
rm -rf q-$V; timeout 900 /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "cd C:\Users\gusta\raea-teste\colagem2; & C:\Users\gusta\.raea\bin\raea.exe render replica.tsx --at $(seq -s, 0 119) -o q-$V/" 2>&1 | grep -E "frames|error" | head -3
nice ffmpeg -v error -y -framerate 24 -i q-$V/frame-%05d.png -vf "scale=288:512:flags=area:out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 12 -colorspace bt709 -color_range tv $V.mp4
./compara.sh $V.mp4 m-$V
