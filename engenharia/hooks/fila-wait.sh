#!/usr/bin/env bash
# Espera barata (sem tokens): sai quando algum filho muda result.md/review.md/done-stamp.json, ou no timeout.
# Tambem sai com SOBRECARGA (load1>40 ou MemAvailable<3G) para o orquestrador parar de soltar filhos.
# uso: fila-wait.sh <segundos> <worktree>...   saida: "CHANGED <wt> <arquivo>" ou "TIMEOUT"
max=${1:-1500}; shift
snap() { for w in "$@"; do for f in result.md review.md done-stamp.json; do stat -c "%n %Y" "$w/.claude/state/$f" 2>/dev/null || echo "$w/.claude/state/$f 0"; done; done; }
# cronometro (falha em silencio): done-stamp -> dev fim + revisao inicio; review.md -> revisao fim. t = mtime do arquivo.
logm() {
  echo "$1" | while read -r _ p; do
    f=$(basename "$p"); wt=${p%/.claude/state/*}; [ "$f" = done-stamp.json ] || [ "$f" = review.md ] || continue
    c=$(cd "$wt" && cd "$(git rev-parse --git-common-dir)/.." && pwd) || continue
    b=$(basename "$wt"); k=${b#"$(basename "$c")"-}; case "$b" in *-integration-*) k=integracao;; esac
    mt=$(stat -c %Y "$p" 2>/dev/null) || continue; mf="$c/.claude/state/metricas.jsonl"; mkdir -p "$c/.claude/state"
    m() { python3 "$(dirname "$(readlink -f "$0")")/fila-metricas.py" add "$mf" "$k" "$1" "$2" "$mt" 2>/dev/null || true; }
    if [ "$f" = done-stamp.json ]; then m dev fim; m revisao inicio; else m revisao fim; fi
  done 2>/dev/null
  return 0
}
base=$(snap "$@"); t=0
while [ $t -lt $max ]; do
  sleep 20; t=$((t+20))
  l=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1); m=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  if [ "$l" -gt 40 ] || [ "$m" -lt 3072 ]; then echo "SOBRECARGA load=$l mem=${m}M"; exit 0; fi
  now=$(snap "$@")
  if [ "$now" != "$base" ]; then
    ch=$(diff <(echo "$base") <(echo "$now") | grep '^>' | awk '{print "CHANGED", $2}')
    echo "$ch"
    logm "$ch" || true
    exit 0
  fi
done
echo TIMEOUT
