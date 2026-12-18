#!/usr/bin/env python3
"""UserPromptSubmit: o Gustavo pede em linguagem natural para a IA codar tickets do Jira -> manda invocar a skill fila."""
import json, re, sys

try:
    prompt = json.load(sys.stdin).get('prompt', '')
except Exception:
    sys.exit(0)
p = prompt.lower()
noun = re.search(r'\b(jira|tickets?|tasks?|sprint|backlog|[a-z]{2,5}-\d{1,5})\b', p)
verb = re.search(r'\b(code|codar|codifique|implement\w*|trabalh\w*|toque|tocar|toca|resolv\w*|fa[cç]a|fazer|execut\w*|desenvolv\w*|termin\w*|pegue|pega|entregu\w*|construa)\b', p)
finish = re.search(r'\b(termin\w*|finaliz\w*|conclu\w*|acabe|acabar|complete|entregue)\b', p) and re.search(r'\b(app|aplicativo|plataforma|projeto|curso|m[oó]dulo|[eé]pico|produto|site|sistema|feature|funcionalidade)\b', p)
if ((noun and verb) or finish) and not p.lstrip().startswith('/'):
    msg = ('[fila] O Gustavo pediu para a IA codar tickets do Jira. Invoque AGORA a skill `fila` (Skill tool) e use o pedido dele como escopo. '
           'Não peça confirmação, não pergunte número de lanes nem de sessões, não peça o comando. Rode tudo e volte só com o resultado. Você é o gestor da fila: micro-gerencie os filhos, destrave bloqueios, espere pelo vigia (fila-wait.sh) e nunca encerre o turno parado; leia a seção "Papel" da skill. '
           '"Termine/conclua o X" = todos os tickets abertos do X no Jira (ache pelo nome do épico, projeto ou texto). Se o Jira não tiver esse escopo, use a skill `entrega` com o pedido. '
           'Se for só uma consulta ou pergunta sobre tickets (listar, explicar, "vai funcionar?"), ignore esta instrução. '
           'Sem as ferramentas do Jira nesta sessão (ela roda no WSL?), diga em uma linha que precisa ser dito numa sessão do Mac.')
    print(json.dumps({'hookSpecificOutput': {'hookEventName': 'UserPromptSubmit', 'additionalContext': msg}}))
