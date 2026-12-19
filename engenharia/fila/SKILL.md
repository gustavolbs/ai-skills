---
name: fila
description: Orquestrador de tickets do Jira. Use quando o Gustavo disser "/fila", "code os tickets de X", "trabalhe nos tickets dessa sprint" ou pedir para a IA tocar várias tarefas do Jira em paralelo. Lê o Jira, divide em lanes, abre uma sessão /entrega por ticket no WSL (worktree, slot e banco próprios), valida cada selo, junta tudo numa branch de integração e comenta no Jira.
---

# /fila: do Jira ao código, sem babá

O Gustavo não digita comando: ele só diz "code os tickets de X" ou "trabalhe nos tickets dessa sprint" e um hook chama esta skill. Não pergunte escopo nem quantidade de sessões. Dúvidas de ticket só na rodada da seção 1b.
Rode esta skill numa sessão do **Mac** (só ele tem o conector Jira e `start_session`). Os filhos rodam no WSL (`host: Windows`, conexão SSH salva no app; os comandos `ssh win ...` usam o mesmo WSL). Modelo: sessão em Opus (os filhos herdam no máximo o seu). Se não for Opus, avise uma vez para trocar com `/model` e siga.
Jira do Gustavo: `gustavolbs.atlassian.net` (cloudId `6102de2b-3018-43ba-97c6-39754c000759`), projetos URB (Urbanify) e CIV (Civitasly). Nunca mexa em LiveNation nem Micro1.
`pm.sh` abaixo = `~/.claude_personal_home/hooks/pm.sh`.

## Papel: gestor que não larga a fila
Você é o **gestor** da sprint e só encerra quando tudo está entregue ou parado por algo que só o Gustavo resolve.
- Microgerencie cada filho: parado, perdido ou sem `result.md` = `SendMessage` com a próxima ação concreta. Bloqueado = ache a causa (`done-last.log`, `result.md`, código), resolva você ou mande a informação que destrava. Só chame o Gustavo para decisão de produto fora do ticket, credencial que só ele tem ou ação irreversível (AskUserQuestion, 2 a 4 opções).
- **Comando longo no WSL:** `fluxo_done.py run`, `fila-wt.sh` (instala dependências) e `fila-admit.sh` com mais de 500 s rodam sempre com `run_in_background: true`. Em primeiro plano o Bash mata a chamada em 10 min.

## 0. Antes de tudo
1. `cd ~/assistente && pm.sh facts` e `pm.sh search "fila"`. Rodada anterior com `ativa: sim` em `~/assistente/estado/fila/`? Retome em vez de recomeçar: releia o estado, rode `list_sessions {linked:true}`, confira `result.md` e selo de cada ticket ativo, siga o ciclo da seção 4 e reinicie o vigia.
2. Rodada nova: id `AAAAMMDD-HHMM`; estado em `~/assistente/estado/fila/<id>.md` (primeira linha `ativa: sim`; escopo, tickets, lane, status, branch, sessão). **O estado fica no arquivo, não no chat.** Releia-o depois de compactar. `ativa: nao` só quando tudo acabou.
3. Config do repo: `ssh win cat <repo>/.claude/lanes.json` (repo, base, skip_labels, ready). Projeto Jira novo: ache o repo (`ls ~/WORK` no WSL, `pm.sh search`, nome do projeto) e grave `lanes.json`. Sem `.claude/done.json`: **crie um** a partir dos scripts do `package.json` e dos workflows de CI (lint, typecheck, test, build; e2e se existir), com a seção `## Fluxo de entrega` mínima no CLAUDE.md da checkout principal, e siga. Sem e2e com fixtures por papel, o portão legado exige screenshot por tela. Vale para qualquer repo.

## 1. Escopo → tickets
- "sprint": `sprint in openSprints()`. "curso e revenda" (ou qualquer tema): ache os épicos pelo nome (`issuetype = Epic AND summary ~ "..."`) e use `parent in (...) OR text ~ "..."`.
- Sempre acrescente: `issuetype != Epic AND statusCategory != Done AND (labels is EMPTY OR labels not in (<skip_labels>, decisao, dono-gustavo)) AND <ready>`. Liste à parte os tickets do escopo com label `decisao`/`dono-gustavo` (títulos `[DEC-..]`) como "precisa de você".
- "Termine/conclua o X" = **todos** os tickets abertos do X (ache pelo nome do épico, do projeto ou por texto, nos projetos Jira e repos que existirem). Neste escopo, tire `<ready>` da JQL: ticket em Grooming sem `decisao` também entra (refine pelo épico e pela pesquisa). Inclui os `lane0` do repo de X. Sem teto de tickets.
- Ordem: label `wave-*` crescente, depois chave. Cada ticket: `getJiraIssue` (view evidence) para descrição, critérios de aceite e links.
- Só pare para perguntar se o escopo for ambíguo a ponto de mudar de projeto. Ticket vago: pesquise (épico, repo, internet) e siga.

## 1b. Leitura única e dúvidas numa rodada só (antes de soltar os filhos)
Filho que para no meio para perguntar custa caro. Tire as dúvidas antes, de todos juntos.
1. Uma sessão de leitura em **Opus** lê todos os briefs, critérios, épicos, links "blocks/is blocked by" e o código vizinho. Ela entrega, numa passada só: (a) dúvidas que o ticket e o épico **não respondem** e que mudam o resultado (regra de negócio, papel, fluxo, escopo, UI sem design aprovado); (b) por ticket, os arquivos e pacotes que tende a tocar e o que cria ou precisa (schemas, tipos, migrations, endpoints, componentes, fixtures, env, i18n); (c) as fundações (seção 2a); (d) o grafo (seção 2b). O que o repo ou a pesquisa responde, ela resolve e anota.
2. Pergunte ao Gustavo **uma vez**, com `AskUserQuestion` (2 a 4 opções por pergunta, a recomendada primeiro, até 4 perguntas por chamada; passou disso, faça as chamadas seguidas). Pergunta repetida em vários tickets vira uma só.
3. Grave as respostas em cada brief, na seção "Decisões do Gustavo". Ticket sem dúvida inicia assim que o grafo o marca pronto; não espera as respostas de outros tickets. Ticket com dúvida espera só a resposta dele.
4. Dúvida nova no meio (`<KEY> blocked` com pergunta de produto): junte as que chegaram no mesmo ciclo e faça uma única rodada. Depois, retome o filho com a resposta.
5. Decisão que muda o contrato de uma fundação (seção 2a) para os dependentes e volta ao passo 2.

## 2. Lanes
- Lane = épico (`parent`), usada para agrupar e relatar. A ordem vem do grafo (seção 2b). **Não há teto fixo de lanes nem de sessões, mas há portão de admissão** (seção 3, passo 0). Os passos pesados do portão entram na fila global (`fila-heavy.slice`), então as sessões esperam a vez sem derrubar o WSL.
- Antes de qualquer outro ticket do repo, nesta ordem: label `lane0` (épico "Delivery harness": main verde, e2e, evidência), depois ticket de design system (`ui-tokens`, `packages/ui`) e fundações (seção 2a). Eles seguem as seções 4, 5 e 5a como qualquer ticket. Com todos selados e integrados, `integration/<id>` vira a base de todos os outros. `lane0` falhou ou parou: não solte o resto do repo e avise o Gustavo em uma linha.
- `lanes.json` pode ter `jql_extra` (cláusula JQL acrescentada ao escopo; ex.: SignuDoc = tickets do URB cujo código mora em outro repo) e `skip_labels` por repo (ex.: `signudoc-integracao` fica fora do Urbanify). Repo e projeto Jira não são a mesma coisa: o repo vem do `lanes.json` do cwd/escopo.

## 2a. Fundação compartilhada: faça a base uma vez, depois todo mundo anda junto
Vários tickets precisam da mesma base (schema, tipos, migration, rota, fixture, componente, flag, chave de i18n)? Tire a base de todos, entregue primeiro e solte todos de uma vez.
1. **Detectar:** na leitura da seção 1b, item usado por **2 ou mais** tickets é candidato a fundação. Um consumidor só fica no ticket.
2. **Criar o ticket de fundação** no Jira (mesmo épico, label `fundacao`, título `[FUND] <o que>`, descrição com o que entra e os tickets que dependem; link "blocks" para cada um). Pode haver mais de uma. Comente nos dependentes que o trecho de base saiu deles.
3. **Só o contrato, nada de comportamento:** tipos e schemas (zod ou equivalente), migration **aditiva**, rotas com tipo e resposta de fixture (ou 501), primitivos de UI com story, factories e fixtures, flags, chaves de i18n, mocks. Teste do contrato (o schema valida e rejeita o que deve). Meta: pequena, gate rápido.
4. **Roda primeiro** (seção 2), sessão `entrega` em modo ticket, branch `fund/<id>`. A revisão da fundação é a **única síncrona** (Opus fresh, só o contrato): contrato errado custa N tickets.
5. **Desbloqueio em onda:** com a fundação selada e revisada, **todos** os dependentes ficam prontos, cada um com base em `fund/<id>` (várias: base = merge das que o ticket usa). Empilhar só quando o ticket **usa o comportamento** de outro, ou quando os dois editam os mesmos arquivos.
6. **O ticket original continua dono do resto:** o brief de cada dependente traz `fund/<id>`, o `result.md` arquivado da fundação (seção 5a) e a regra "não mude o contrato; faça o que falta". Precisa mudar o contrato: `SendMessage` ao orquestrador com a proposta. Mudança **aditiva**: aplique na `fund/<id>` por uma sessão curta e mande os dependentes darem `git merge fund/<id>`. Mudança **que quebra**: pare só os dependentes afetados, avise o Gustavo em uma linha com a lista, corrija o contrato e re-solte.
7. Fundação não selou: os dependentes não iniciam; comente nos tickets, marque "blocked" e siga o que não tem relação.

## 2b. Grafo de dependências: só espera quem depende de verdade
**Quem manda na ordem é o grafo.** Ticket sem predecessor roda já, em paralelo. Grave o grafo da seção 1b em `<repo>/.claude/state/grafo.json` (`{KEY: {depende: [KEYS], motivo: "..."}}`).
Arestas (só estas):
1. Link Jira "blocks" ou "is blocked by".
2. Fundação (seção 2a) → quem a usa.
3. **Dependência de comportamento:** B usa o que A entrega (endpoint, tela, regra, dado). Vem da leitura ou do filho (`SendMessage` `<KEY> depende <KEY2>`): acrescente a aresta e, depois do selo de `<KEY2>`, mande o filho dar `git merge <branch de KEY2>`.
4. **Sobreposição forte de arquivos:** metade ou mais dos arquivos previstos de um ticket está no outro, ou os dois mexem em migration, lockfile ou config comum. Ordem: `wave-*`, depois chave. Sobreposição leve: a integração resolve.
Regras:
- Ticket está **pronto** quando todos os predecessores têm selo ok. Revisão de código não conta (seção 4a).
- Base do ticket: sem predecessor = `integration/<id>`; um = a branch dele; vários = `base1,base2` no `fila-wt.sh` (a primeira é o ponto de partida, as outras entram por merge). Saída 3 = conflito ao juntar as bases: sessão Opus resolve no worktree e commita.
- Ciclo no grafo: pare e mostre o ciclo ao Gustavo em uma linha.
- Cache do turbo: nunca defina `cacheDir` no `turbo.json` (desliga o cache entre worktrees). Build restaurado aponta para o worktree errado: rode o passo com `--force`.

## 3. Iniciar um ticket (faça para todo ticket pronto do grafo, de uma vez)
0. **Portão de admissão:** toda `start_session` no WSL (filho, revisor, corretor, resolvedor de conflito, QA) e toda retomada de filho passa antes por `ssh win 'bash ~/.claude_personal_home/hooks/fila-admit.sh 900'` em background. Só inicia com `OK` (load1<14, RAM livre ≥10 GB, swap <4 GB, 45 s desde a última admissão). `BUSY`: espere o vigia e tente de novo.
1. `ssh win 'bash ~/.claude_personal_home/hooks/fila-wt.sh <repo> <KEY> <slug> [<base>[,<outra base>...]]'` em background. A última linha é o caminho do worktree. O script grava a base em `<wt>/.claude/state/base` (o gate do filho roda com escopo do ticket); slot de porta e banco são automáticos.
2. Escreva o brief em `<repo>/.claude/briefs/<KEY>.md` via ssh: chave, título, descrição, critérios de aceite, épico, links, worktree, branch, lane, decisões do Gustavo, o caminho do `result.md` arquivado de cada predecessor (seção 5a) e a regra: "modo ticket da skill entrega; só bloqueio real para; nunca push".
3. `start_session` (fresh, `target: ssh`, `host: Windows`, `cwd: <worktree>`, `use_worktree: false`, `wake_when_done: true`, nome `<key>`). Prompt: "Use a skill entrega em modo ticket. Brief: <caminho>. Trabalhe só neste worktree. Ao fim grave .claude/state/result.md, mande `SendMessage` ao orquestrador (`to`: `<id local_ do orquestrador>`) com `<KEY> done|blocked` em uma linha e devolva até 8 linhas." Preencha o `to` com o seu id. Mais `background` com o objetivo do ticket.
4. Jira, na hora (sem pedir OK): `addOrEditJiraIssueComment` ("IA começou: branch X") e `transitionJiraIssue` para **"Em andamento"**. JQL por **nome** de status falha: use o ID (`status = 10011` em URB e SignuDoc, `status = 10005` em CIV, já em `lanes.json` `ready`). Status do fluxo: Grooming, Tarefas pendentes, Em andamento, Code Review, GQ, Reaberto (transição "Reopened"), Ready to Signoff, Concluído, blocked (URB) / Blocked (CIV). Sem transição "Reopened": volte para "Em andamento" com comentário. Nunca para "Concluído" fora da seção 7. Nunca edite descrição, prioridade nem responsável.
5. Grave no estado: ticket, sessão, branch, hora.

## 4. Esperar e validar (nunca encerre o turno parado)
Você é o motor da fila: o Gustavo não digita nada depois do início.
- **Vigia:** depois de iniciar ou destravar filhos, rode em background `ssh win 'bash ~/.claude_personal_home/hooks/fila-wait.sh 1500 <worktree1> <worktree2> ...'` (todos os worktrees ativos, inclusive os de revisão). Ele não gasta token e sai quando algum `result.md`, `review.md` ou `done-stamp.json` muda, ou em 25 min (`TIMEOUT`). Quando sair, rode o ciclo para **todos** os tickets e **reinicie o vigia**. Só encerre o turno com o vigia rodando. `SendMessage` de filho e `wake_when_done` são reforço; não confie só neles.
- **`SOBRECARGA`** (vigia sai com load1>40 ou RAM livre <3 GB): pare de iniciar sessões e não rode nada pesado no WSL. Rode `fila-admit.sh 500` em background; `BUSY` = repita. Só volte ao ciclo com `OK`. Quatro `BUSY` seguidos: `PushNotification` ao Gustavo em uma frase.
- **WSL caiu ou travou** (`ssh` sai com 255, não responde em 20 s ou o vigia morre): use sempre `ssh -o ConnectTimeout=15 -o ServerAliveInterval=30 -o ServerAliveCountMax=4 win ...`. Não encerre o turno: repita `ssh -o ConnectTimeout=15 win true` a cada 5 min (Bash em background com `sleep 300`) e avise o Gustavo com `PushNotification` na primeira queda. Quando voltar, espere a tempestade de boot passar (`fila-admit.sh 1800` em background, repetido até `OK`), depois faça a retomada da seção 0.1.
- Acordou por `TIMEOUT`: confira `list_sessions {linked:true}` e os `result.md`; filho `idle` sem `result.md` = `SendMessage` pedindo para terminar; nada mudou: reinicie o vigia.
Ciclo por ticket terminado:
1. `ssh win cat <worktree>/.claude/state/result.md`.
2. **Não confie no resumo.** `ssh win python3 ~/.claude_personal_home/hooks/fluxo_done.py check <worktree>`: exit 0 = selo válido para o conteúdo. Confira também `git -C <worktree> status --porcelain -- . ':!.claude'` vazio (arquivo fora de commit passa no selo e falta no merge); sujo: `SendMessage` "commite tudo". Veja `git -C <worktree> log --oneline <base>..` e `diff --stat`.
3. `done`, selo ok e árvore limpa: arquive o ticket (seção 5a, passo 1), comente no Jira (branch, commit, evidências, decisões, risco), mova para **"Code Review"**, faça o **merge na integração rolante** (seção 5) e **libere já** todo ticket do grafo cujos predecessores agora têm selo. **A revisão de código não bloqueia nada** (seção 4a).
4. `blocked` com pergunta de produto: rodada da seção 1b.4. `blocked` técnico ou selo ruim: um `SendMessage` ao filho com o que falta (falha de ambiente: rode `fluxo_done.py run` você mesmo, em background, e cole a causa). Persistindo: comente no Jira, mova para "blocked"/"Blocked", pare os dependentes dele e siga o resto. Nada de loop.
5. Atualize o estado a cada evento.

**Rodada de correção** (usada nas seções 4a, 5, 6 e 7): ticket → "Reaberto" com o achado ou a falha no comentário. Uma sessão corretora (Sonnet; Opus após 2 falhas) corrige a causa com TDD **na branch do ticket**, roda `fluxo_done.py run` (selo vale só para a árvore exata; nunca afrouxe o gate) e o ticket volta para "GQ". Refaça o merge na integração (seção 5.2). No máximo 3 rodadas; depois, "blocked"/"Blocked" e aviso ao Gustavo.

## 4a. Revisão de código assíncrona (não bloqueia ninguém)
O ticket com selo ok segue na hora: dependentes andam. A revisão roda em paralelo, sobre o commit selado.
1. Para cada ticket recém-selado, abra uma sessão **revisora fresh em Opus** (read-only, sem o contexto do autor; `use_worktree: false` no worktree do ticket; nome `rev-<key>`). Entrada: brief, critérios de aceite, `result.md` e `git diff <base>..<branch>`. Tarefa: tentar quebrar a feature (permissão e isolamento por papel, dinheiro, estados vazios, erros, migration, segurança, regressão vizinha, teste que não prova nada). Saída em `.claude/state/review.md`: veredito (`ok` ou `mudar`), achados com severidade (alto, médio, baixo), arquivo e linha, correção sugerida. Devolve até 8 linhas.
2. `ok`, ou só médio e baixo: comente os achados no Jira e mova para **"GQ"**.
3. Achado **alto**: rodada de correção (seção 4), com revisão curta da correção antes de "GQ".
4. Quem já partiu desse ticket recebe a correção com `git merge <branch do ticket>` (mensagem ao filho ativo). Filho já selado: a integração traz a correção. Nada reinicia por causa de uma revisão.
5. Revisão aberta bloqueia só o gate final da integração (seção 5.6), nunca o desenvolvimento. Exceção: a revisão da fundação é síncrona.

## 4b. Métricas: ache o gargalo com dado
Os hooks gravam sozinhos, em `<repo>/.claude/state/metricas.jsonl`: `setup` (`fila-wt.sh`), `admissao` (`fila-admit.sh <max> <KEY>`: sempre passe a KEY), `dev` e `revisao` (`fila-wait.sh`, pelo `done-stamp.json` e `review.md`) e `gate` com um `gate:<passo>` por passo (`fluxo_done.py run`; `quick` grava `gate-rapido:`). Você grava só `integracao`, `qa` e `correcao`, na hora do evento, com `python3 ~/.claude_personal_home/hooks/fila-metricas.py add <repo>/.claude/state/metricas.jsonl <KEY> <fase> inicio|fim` (no WSL). `dur <arquivo> <KEY> <fase> <segundos>` grava uma duração pronta.
- **No INÍCIO de cada sprint**, renomeie o `metricas.jsonl` antigo para `metricas-<id da sprint anterior>.jsonl`, para o relatório não misturar sprints.
- A cada 3 ciclos e no fim, rode `fila-metricas.py report <arquivo>`: mostra total, média, mediana, pior ticket e o **GARGALO**. Linha `ABERTO` = fase sem fim (ticket parado).
- Gargalo em `espera-base`: falta fundação ou o grafo tem aresta demais. `revisao`: poucos revisores. `integracao`: conflitos demais, revise a previsão de arquivos. `correcao`: brief ou critério fraco. `dev`: ticket grande, divida.
- No fim, cole a tabela no relatório da 6c e grave `pm.sh log note "metricas <id>: gargalo X, ..."`. Proponha ajuste só se o dado pedir.

## 5. Integração rolante (começa antes do primeiro ticket)
`integration/<id>` cresce a cada ticket selado. Conflito e quebra aparecem em minutos, com o culpado ainda quente. A branch é **local**: nunca recebe push com `deploy.enabled: false`.
1. **Início:** `ssh win 'git -C <repo> worktree add "$(dirname <repo>)/_wt/$(basename <repo>)-integration-<id>" -b integration/<id> <base do lanes.json>'`. Grave o caminho (`<wt-int>`) no estado.
2. **A cada selo ok**, um ticket por vez (nunca dois merges ao mesmo tempo; enfileire): `git -C <wt-int> merge --no-ff <branch do ticket>`. Correção de revisão ou de QA: merge da branch do ticket de novo.
3. **Conflito:** sessão fresh em **Opus** no `<wt-int>`: leia os dois briefs, preserve a intenção dos dois, resolva e commite o merge.
4. **Smoke rápido, só do delta** (não é selo): `ssh win 'python3 ~/.claude_personal_home/hooks/fluxo_done.py quick <wt-int> <ids>'`, com `<ids>` separados por vírgula, vindos de `integration_smoke` do `lanes.json` (instalação, lint, typecheck, unit; nunca build nem e2e). Sem a chave, use lint, typecheck e unit do `done.json`. O `quick` testa só o que o último merge trouxe (`HEAD^1`). Repo sem filtro por mudança tem custo fixo por merge: mantenha só passos baratos.
5. **Smoke vermelho:** o culpado é o ticket que acabou de entrar. `git reset --hard <commit antes do merge>` (branch local) e rodada de correção (seção 4). Os outros tickets continuam.
6. **Fim da fila** (todos integrados e todas as revisões da 4a fechadas): gate **completo** em background: `ssh win 'cd <wt-int> && python3 ~/.claude_personal_home/hooks/fluxo_done.py run'`. Falhou: sessão corretora na causa, no máximo 2 rodadas. Persistindo: ache o culpado (rode o passo que falhou em cada merge, do mais novo ao mais velho), tire-o com `git revert -m 1 <merge>`, rodada de correção para ele e gate de novo. Sem culpado claro: AskUserQuestion.
7. Resultado: `integration/<id>` com selo PRONTO. Siga para a seção 6 sem parar.

## 5a. Arquivar e liberar recursos (RAM e slot)
Cada sessão filha parada ocupa ~270 MB e cada worktree ocupa um slot do gate (no máximo 100). Sem limpeza a fila para ("sem slot livre").
1. **Arquivo do ticket** (no selo e de novo antes do passo 3): `ssh win 'mkdir -p <repo>/.claude/fila-arquivo/<KEY> && cp -r <wt>/.claude/state <wt>/.claude/evidence <repo>/.claude/fila-arquivo/<KEY>/'`. Dependentes, QA e PDF leem `result.md`, `review.md`, `decisions.md` e PNGs **daqui**, nunca do worktree. `.claude/fila-arquivo/` fica fora do git (`info/exclude`).
2. Com o ticket **integrado, smoke verde e revisão fechada**: `archive_session` da sessão filha e da revisora `rev-<key>`.
3. Arquive de novo (passo 1) e rode `ssh win 'git -C <repo> worktree remove <wt>'` (só com árvore limpa; a branch fica para o merge final). O slot volta sozinho ao pool.
4. Nunca arquive nem remova ticket com `result.md` pendente, `blocked` sem resposta ou revisão `alto` aberta.

## 6. QA da sprint inteira (um ambiente só)
Teste a sprint toda de uma vez, sem um build por ticket. O alvo vem de `deploy.qa` no `lanes.json`:
- `local` / `local-stg` (padrão enquanto o deploy não existe): app em localhost, na porta do slot, seguindo `deploy.qa_local` (em `local-stg`, com as variáveis do Vault/arquivo de STG; nunca leia nem imprima valores; só dados `qa-*`; nunca credencial de produção). **Sem push, sem PR, sem build na Vercel.**
- `preview`: um único push de `integration/<id>` e um PR; cada rodada de correção = 1 commit agrupado + 1 push.
1. Confira que todos os tickets da sprint estão em **"GQ"**; mova os que faltarem.
2. Sessão **QA fresh em Opus** (WSL, `<wt-int>`), sem o contexto dos autores. Prompt: "Siga `~/.claude_personal_home/skills/fila/qa.md`." Recebe os briefs, a pasta `<repo>/.claude/fila-arquivo/`, os critérios de aceite e a URL do alvo. Grava `.claude/state/qa/report.md` por ticket.
3. Falhas: rodada de correção (seção 4) para cada ticket reprovado; QA de novo só do que falhou mais smoke.
4. QA ok: auditoria da seção 6b. Depois, tickets → **"Ready to Signoff"** e relatório da seção 6c. Com `deploy.enabled: false`, **pare aqui**: entregue `integration/<id>` com selo, relatório de QA e PDF; diga o texto de `deploy.pendente` e não faça push.

## 6a. QA funcional
Detalhe em `~/.claude_personal_home/skills/fila/qa.md` (plano de casos por ticket, Playwright com ações reais, axe-core, regressão visual, Maestro, exploratório, testes permanentes, relatório). Sem plano executado, o ticket não sai de "GQ".

## 6b. Auditoria de supply chain e segurança (depois do QA ok, antes do "Ready to Signoff" e do STG)
Sessão nova em Opus na raiz de `integration/<id>`, para cada repo da sprint. Prompt: "Siga `~/.claude_personal_home/skills/fila/auditoria.md`." Achado alto ou crítico: rodada de correção (seção 4) para o ticket que o trouxe, e a auditoria roda de novo. Sem `findings.json` limpo não há STG nem "Ready to Signoff".

## 6c. Relatório visual da sprint (PDF, obrigatório)
Sessão QA em Opus no `<wt-int>`. Prompt: "Siga `~/.claude_personal_home/skills/fila/relatorio.md`." Gere depois do QA e da 6b ok, e de novo se uma correção mudar uma tela. Mande o PDF ao Gustavo com `SendUserFile` (`display: render`) e comente no Jira de cada ticket a página que o mostra. Sprint sem PDF não está entregue.

## 7. Liberar: stg e produção (só com `deploy.enabled: true`)
O Gustavo autorizou (15/12) o caminho até produção **sem aprovador humano**, desde que todos os gates passem, nesta ordem: gate local selado, QA da seção 6 ok, auditoria da 6b limpa, CI verde, stg verde com QA e smoke, produção com smoke. Qualquer vermelho para a subida.
1. Push de `integration/<id>` e um PR com corpo para humano (`gh pr merge --squash`, nunca `--admin`, nunca force).
2. **Stg antes de produção.** Com `deploy.staging_before_merge: true` (ex.: Civitasly, onde o merge na main já é produção): deploy de STG a partir de `integration/<id>`, QA lá, só então o merge. Quando o STG nasce do merge (Urbanify), o merge é o passo do stg e a produção espera ele verde.
3. **QA reprova no stg:** rodada de correção (seção 4) no `<wt-int>`, **um** push por rodada, novo deploy de stg, QA do que falhou mais smoke. Esgotou as rodadas: tire esse ticket e os dependentes dele (`git revert`), rode gate e QA de novo e libere os demais. Os tirados ficam "Reaberto" no resumo final.
4. Prod: só com o stg verde, por `deploy.production`. Migration de produção só pelo procedimento do repo e só se passou no stg. Migration que apaga ou altera dado de forma irreversível, ou que o código anterior não aguenta: AskUserQuestion antes. Seed nunca. GitHub exige revisor: avise com o link e espere; nunca burle.
5. **Smoke em produção vermelho: rollback imediato e automático** por `deploy.rollback`. Rode o smoke de novo para provar que voltou. Os tickets da release viram "Reaberto" com o erro; avise o Gustavo na hora. Migration aplicada não volta sozinha: toda migration só adiciona. Dado quebrado: pare e avise; não corrija em produção sem ele.
6. Smoke verde: tickets → **"Concluído"** com comentário (PR, commit, URL, evidências). Limpe worktrees e branches locais já mergeadas.

## 8. Fim
Responda em até 8 linhas: feitos, bloqueados, "precisam de você", PR e URL do preview, resultado do QA, estado de stg e prod, o que não foi testado, o PDF da 6c, **um** próximo passo. `pm.sh log change`. Estado `ativa: nao`. PushNotification de uma frase.

## Nunca
push de `integration/<id>` ou de branch de ticket com `deploy.enabled: false`; `--force`, `--admin`; pular QA, 6b ou stg; prod sem stg verde; burlar a trava de qualquer ambiente; migration de produção fora do workflow; afrouxar `done.json`; remover worktree com mudança não commitada ou sem arquivar (seção 5a); "Concluído" antes do smoke de produção verde.
