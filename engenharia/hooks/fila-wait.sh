#!/usr/bin/env bash
# Espera barata (sem tokens): sai quando algum filho muda result.md/done-stamp.json, ou no timeout.
# uso: fila-wait.sh <segundos> <worktree>...   saida: "CHANGED <wt> <arquivo>" ou "TIMEOUT"
max=${1:-1500}; shift
snap() { for w in "$@"; do for f in result.md done-stamp.json; do stat -c "%n %Y" "$w/.claude/state/$f" 2>/dev/null || echo "$w/.claude/state/$f 0"; done; done; }
base=$(snap "$@"); t=0
while [ $t -lt $max ]; do
  sleep 20; t=$((t+20))
  now=$(snap "$@")
  if [ "$now" != "$base" ]; then
    diff <(echo "$base") <(echo "$now") | grep '^>' | awk '{print "CHANGED", $2}'
    exit 0
  fi
done
echo TIMEOUT
