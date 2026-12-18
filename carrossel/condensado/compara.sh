#!/bin/bash
# compara.sh <pasta-replica>: original (ampliado) | replica, por slide, em out/compara.png
R=$1; cd ${REF:-~/carrossel-ref}; T=${TMPDIR:-/tmp}; i=0; L=""
for t in 36 25 27 29 32; do i=$((i+1))
  ffmpeg -v error -y -i n$t.png -i $R/out/s$i.png -filter_complex "[0]crop=536:670:14:19,scale=1080:1350[a];[a][1]hstack,scale=-1:675" $T/cmp$i.png; L="$L -i $T/cmp$i.png"; done
ffmpeg -v error -y $L -filter_complex "[0][1][2][3][4]vstack=inputs=5" $R/out/compara.png
