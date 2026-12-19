#!/usr/bin/env python3
"""PreToolUse(Bash): bloqueia teste/build pesado que sobrecarrega o WSL.
Regras: (1) load 1min > 30; (2) teste/build direto precisa rodar dentro do slice fila-heavy (limite de consumo, nao de contagem)."""
import json, os, re, sys

LOAD_MAX = 30.0
try:
    cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
except Exception:
    sys.exit(0)

# so olha o inicio de cada comando do pipeline/&&/; (evita falso positivo em echo/grep)
parts = re.split(r"(?:&&|\|\||;|\||\n)", cmd)
runner = lambda p: re.match(r"\s*(?:\w+=\S+\s+)*(?:pnpm\s+(?:exec\s+|dlx\s+)?|npx\s+|yarn\s+|npm\s+(?:exec\s+)?)?(jest|vitest|turbo)\b", p)
heavy = [p for p in parts if runner(p)]
test_script = [p for p in parts if re.match(r"\s*(?:\w+=\S+\s+)*(?:pnpm|npm|yarn)\s+(?:run\s+)?(?:test|test:\w+)\b", p)]
if not heavy and not test_script:
    sys.exit(0)

def deny(msg):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
        "permissionDecision": "deny", "permissionDecisionReason": "cpu-guard: " + msg}}))
    sys.exit(0)

load = os.getloadavg()[0]
if load > LOAD_MAX:
    deny(f"load {load:.0f} > {LOAD_MAX:.0f} (sobrecarga real). Espere cair; confira com uptime.")
# O limite e de CONSUMO, nao de quantidade: todo teste/build direto roda dentro do slice fila-heavy
# (CPU 2000% e RAM 32G globais para todas as sessoes). Quantas tarefas em paralelo e livre.
deny("rode dentro do orcamento de consumo: prefixe o comando com "
     "`systemd-run --user --scope -q --slice=fila-heavy.slice -p MemoryMax=16G -p MemorySwapMax=0 -- bash -lc '<comando>'`. (um comando so dentro das aspas, sem && nem ;). "
     "Sem limite de tarefas ou workers; o slice limita o total de CPU/RAM de todas as sessoes.")
