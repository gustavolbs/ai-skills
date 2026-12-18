#!/bin/bash
# usage: lado.sh replica.mp4 out.png "f1 f2 ..." (0-based frames) -> rows of ref | replica | diff x4
REF=${REF:?set REF=<path to colagem-animada.mp4>}
sel=$(for f in $3; do printf "eq(n\\\\,%s)+" $f; done); sel=${sel%+}; n=$(echo $3 | wc -w)
nice ffmpeg -v error -y -i "$1" -i "$REF" -filter_complex "[0:v]scale=288:512:flags=area,fps=24,format=rgb24,split[a1][a2];[1:v]fps=24,format=rgb24,split[b1][b2];[a2][b2]blend=all_mode=difference,eq=contrast=4[d];[b1][a1][d]hstack=3,select='$sel',tile=1x$n" -frames:v 1 "$2"
