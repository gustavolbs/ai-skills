#!/usr/bin/env bash
# Portao de admissao: so deixa iniciar/retomar filho quando a maquina aguenta.
# uso: fila-admit.sh [max_segundos=900] [KEY]   (com KEY e espera > 0 s, grava dur admissao no metricas.jsonl do repo atual)   saida: "OK ..." (exit 0) ou "BUSY ..." (exit 1)
# Criterio e a memoria (o que derruba o WSL): MemAvailable>=10G e pressao de memoria (PSI some avg10) < 5%.
# CPU nao bloqueia: os portoes rodam no fila-heavy.slice com peso idle, entao so usam CPU que sobra.
# Load so trava acima de 2x nucleos (maquina em colapso). Swap em uso nao conta: pagina parada nao e pressao.
# Intervalo minimo de 45 s entre admissoes
# (o load de 1 min demora a subir; sem isso, 10 filhos entram juntos e derrubam o WSL).
max=${1:-900}; last=$HOME/.claude_personal_home/state/fila-admit.last; mkdir -p "$(dirname "$last")"
t=0; key="${2:-}"
logw() {  # cronometro: nunca muda saida nem exit code
  [ -n "$key" ] && [ "$t" -gt 0 ] || return 0
  c=$(cd "$(git rev-parse --git-common-dir 2>/dev/null)/.." 2>/dev/null && pwd) || return 0
  mkdir -p "$c/.claude/state" 2>/dev/null
  python3 "$(dirname "$(readlink -f "$0")")/fila-metricas.py" dur "$c/.claude/state/metricas.jsonl" "$key" admissao "$t" 2>/dev/null || true
}
while :; do
  l=$(cut -d' ' -f1 /proc/loadavg | cut -d. -f1)
  m=$(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo)
  p=$(awk '/^some/{split($2,a,"=");print int(a[2])}' /proc/pressure/memory 2>/dev/null || echo 0)
  now=$(date +%s); prev=$(cat "$last" 2>/dev/null || echo 0)
  if [ "$l" -lt $((2*$(nproc))) ] && [ "$m" -ge 10240 ] && [ "${p:-0}" -lt 5 ] && [ $((now-prev)) -ge 45 ]; then
    echo "$now" > "$last"; logw || true; echo "OK load=$l mem=${m}M psi_mem=${p}%"; exit 0
  fi
  [ $t -ge "$max" ] && { logw || true; echo "BUSY load=$l mem=${m}M psi_mem=${p}%"; exit 1; }
  sleep 15; t=$((t+15))
done
