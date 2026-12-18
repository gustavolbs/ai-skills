#!/bin/bash
# usage: compara.sh replica.mp4 OUTDIR  -> per-frame PSNR/SSIM vs reference at 288x512 24fps
set -e
REF=${REF:-/tmp/claude-1000/-Users-gustavobispo-WORK-ai-skills--claude-worktrees-video-tipografia-f8beeb/ae9aecc7-b66c-456c-810a-2ee950351470/scratchpad/ref/colagem.mp4}
OUT=$2; mkdir -p $OUT
F="[0:v]scale=288:512:flags=area,fps=24,format=yuv420p[a];[1:v]fps=24,format=yuv420p[b]"
nice ffmpeg -v error -y -i "$1" -i "$REF" -filter_complex "$F;[a][b]psnr=stats_file=$OUT/psnr.log" -f null -
nice ffmpeg -v error -y -i "$1" -i "$REF" -filter_complex "$F;[a][b]ssim=stats_file=$OUT/ssim.log" -f null -
paste -d' ' <(sed -E 's/.*n:([0-9]+).*psnr_avg:([0-9.inf]+).*/\1 \2/' $OUT/psnr.log) <(sed -E 's/.*All:([0-9.]+).*/\1/' $OUT/ssim.log) | awk 'BEGIN{print "frame psnr ssim"}{print}' > $OUT/metricas.txt
awk 'NR>1{p=($2=="inf")?99:$2; s+=p; q+=$3; n++} END{printf "media psnr %.2f dB  ssim %.4f  (%d quadros)\n", s/n, q/n, n}' $OUT/metricas.txt
echo "piores:"; tail -n +2 $OUT/metricas.txt | sort -k3 -n | head -8 | tr '\n' ';'; echo
