#!/usr/bin/env bash
# fila-wt.sh <repo> <KEY> <slug> [base[,base2,...]]   cria (ou reaproveita) o worktree de um ticket e instala dependencias.
# Worktree em <repo>/.claude/worktrees/<KEY> (unico lugar; se a branch ja esta em outro worktree, reaproveita), branch feat/<key>-<slug> a partir de <base> (padrao: base do
# .claude/lanes.json, senao main). Imprime o caminho do worktree na ultima linha. Nunca faz push.
set -euo pipefail
repo="$(cd "${1/#\~/$HOME}" && pwd)"; key="$2"; slug="$3"; base="${4:-}"
if [ -z "$base" ] && [ -f "$repo/.claude/lanes.json" ]; then
  base="$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("base",""))' "$repo/.claude/lanes.json")"
fi
base="${base:-main}"
extra=""; [ "${base#*,}" != "$base" ] && { extra="${base#*,}"; base="${base%%,*}"; }  # varias bases: a 1a e o ponto de partida, as outras entram por merge
wt="$repo/.claude/worktrees/$key"; br="feat/$(echo "$key" | tr 'A-Z' 'a-z')-$slug"
mt() { mkdir -p "$repo/.claude/state" 2>/dev/null; python3 "$(dirname "$(readlink -f "$0")")/fila-metricas.py" add "$repo/.claude/state/metricas.jsonl" "$key" "$@" 2>/dev/null || true; }  # cronometro: nunca falha
git -C "$repo" rev-parse --verify -q "$base" >/dev/null || { echo "base '$base' nao existe em $repo" >&2; exit 1; }
mt setup inicio || true
old="$(git -C "$repo" worktree list --porcelain | awk -v b="branch refs/heads/$br" '/^worktree /{w=substr($0,10)} $0==b{print w}')"
[ -n "$old" ] && [ -d "$old" ] && wt="$old"
ex="$(git -C "$repo" rev-parse --path-format=absolute --git-common-dir)/info"; mkdir -p "$ex"
git -C "$repo" check-ignore -q .claude/worktrees/x || echo '.claude/worktrees/' >> "$ex/exclude"
if [ ! -d "$wt" ]; then
  mkdir -p "$(dirname "$wt")"
  if git -C "$repo" rev-parse --verify -q "$br" >/dev/null; then git -C "$repo" worktree add "$wt" "$br" >&2
  else git -C "$repo" worktree add -b "$br" "$wt" "$base" >&2; fi
fi
cd "$wt"
mkdir -p .claude/state; [ -f .claude/state/base ] || echo "$base" > .claude/state/base  # fluxo_done: gate com escopo do ticket
if [ -n "$extra" ] && [ -z "$(git log --oneline "$base"..HEAD 2>/dev/null | head -1)" ]; then
  IFS=, read -ra bs <<< "$extra"
  for b in "${bs[@]}"; do
    git merge --no-ff -q -m "merge $b (base do ticket $key)" "$b" >&2 || { echo "CONFLITO ao juntar $b em $wt: resolva (sessao Opus) e commite" >&2; echo "$wt"; exit 3; }
  done
fi
if [ -f pnpm-lock.yaml ]; then pnpm install --prefer-offline --frozen-lockfile >&2
elif [ -f package-lock.json ]; then npm ci --prefer-offline --no-audit --no-fund >&2
elif [ -f yarn.lock ]; then GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.git@github.com:TeamSidewinder/.insteadOf GIT_CONFIG_VALUE_0=https://github.com/TeamSidewinder/ YARN_ENABLE_GLOBAL_CACHE=true corepack yarn install --immutable >&2  # cache global; deps git privadas da TeamSidewinder via ssh (sem token)
fi
mt setup fim || true; mt dev inicio || true
echo "$wt"
