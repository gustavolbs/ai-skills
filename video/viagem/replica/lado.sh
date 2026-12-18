#!/usr/bin/env bash
# usage: lado.sh ref.mp4 replica.mp4 "f1 f2 ..." out.png  -> rows of [ref | replica | |diff|x3]
set -e
REF=$1; REP=$2; FR=$3; OUT=$4; T=$(mktemp -d)
for f in $FR; do
  ffmpeg -v error -y -i "$REF" -vf "select=eq(n\,$f),scale=288:512:flags=area" -frames:v 1 $T/a$f.png
  ffmpeg -v error -y -i "$REP" -vf "select=eq(n\,$f),scale=288:512:flags=area" -frames:v 1 $T/b$f.png
  ffmpeg -v error -y -i $T/a$f.png -i $T/b$f.png -filter_complex "[0][1]blend=all_mode=difference,curves=all='0/0 0.33/1 1/1'[d];[0][1][d]hstack=3" $T/r$f.png
done
N=$(echo $FR | wc -w)
if [ "$N" = 1 ]; then cp $T/r$FR.png "$OUT"; else
ffmpeg -v error -y $(for f in $FR; do echo -n "-i $T/r$f.png "; done) -filter_complex "$(n=0; for f in $FR; do echo -n "[$n]"; n=$((n+1)); done)vstack=$N" "$OUT"; fi
rm -rf $T
