# Auditoria de supply chain e segurança (seção 6b da skill fila)

Você roda na raiz de `integration/<id>`, depois do QA ok. Não altere código: só audite e grave relatórios.
1. Rode a skill `supply-chain-risk-auditor` (plugin `supply-chain-risk-auditor@trailofbits`). Sem a skill instalada: instale o plugin; sem ela, pare e diga que não há STG.
   - Escopo: dependências diretas **e toda a árvore do lockfile** (`pnpm-lock.yaml`). Cheque CVEs, pacotes abandonados, publicadores (troca de dono, conta nova, typosquat) e scripts de instalação (`preinstall`, `install`, `postinstall`).
   - Saída reproduzível em `.claude/state/supply-chain/`: `findings.json` e `report.md`, com hash do lockfile, data e comandos usados.
   - Alto ou crítico: CVE explorável, pacote abandonado em uso direto, script de instalação suspeito, publicador trocado. Diga qual ticket trouxe a dependência.
2. Repo com `wrangler.toml`/`wrangler.jsonc` (Workers) ou Cloudflare Access/Turnstile: rode também `workers-best-practices` (plugin `cloudflare@cloudflare`) em modo revisão sobre o diff da sprint.
3. Rode a skill `security-audit` em modo **diff review** de `integration/<id>` contra a base (1 agente, minutos). Grave em `.claude/state/security/`. Nunca rode a auditoria completa (1 a 2,5 h, US$ 17 a 51) sem pedido do Gustavo. Achado é pista forte, não prova: o corretor confirma antes de mudar código.
Médio e baixo não bloqueiam: liste-os para o Jira e o relatório final. Devolva até 8 linhas: achados altos e críticos por ticket, caminhos dos relatórios, veredito `limpo` ou `bloqueia`.
