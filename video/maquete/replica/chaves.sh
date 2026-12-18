#!/usr/bin/env bash
# Uso: replica/chaves.sh <pasta-ref> <saida.jsonl> [passo] [iteracoes]
# Ajusta a camera quadro-chave a quadro-chave; cada chave parte da anterior.
set -e; D=$(cd "$(dirname "$0")" && pwd); REF=$1; OUT=$2; P=${3:-15}; IT=${4:-12}
CAM='{"az":22,"el":37,"d":52.1,"a":[0.08,-2.27,0],"f":22}'; : > "$OUT"
for k in 1 $(seq $P $P 210); do
  while [ "$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)" -ge 12 ]; do sleep 30; done
  L=$(python3 "$D/ajusta.py" "$D/replica.js" "$REF/$(printf %04d $k).png" $IT --cor --cam "$CAM" | grep MELHOR)
  CAM=$(echo "$L" | sed 's/MELHOR \(.*\) iou.*/\1/'); echo "{\"q\":$k,\"cam\":$CAM,\"nota\":$(echo "$L" | awk '{print $NF}')}" >> "$OUT"
done; echo FIM >> "$OUT.fim"
