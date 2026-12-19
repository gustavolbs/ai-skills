---
name: fila
description: Orquestrador de tickets do Jira. Use quando o Gustavo disser "/fila", "code os tickets de X", "trabalhe nos tickets dessa sprint" ou pedir para a IA tocar várias tarefas do Jira em paralelo. Lê o Jira, divide em lanes, abre uma sessão /entrega por ticket no WSL (worktree, slot e banco próprios), valida cada selo, junta tudo numa branch de integração e comenta no Jira.
---

# /fila: do Jira ao código, sem babá

O Gustavo não digita comando: ele só diz "code os tickets de X" ou "trabalhe nos tickets dessa sprint" e um hook chama esta skill. Não pergunte nada de volta (nem escopo óbvio, nem quantas sessões).
Rode esta skill numa sessão do **Mac** (só ele tem o conector Jira e `start_session`). Os filhos rodam no WSL (`host: Windows` (conexão SSH salva no app; os comandos `ssh win ...` dos passos usam o mesmo WSL)). Modelo: sessão em Opus (os filhos herdam no máximo o seu). Se não for Opus, avise uma vez para trocar com `/model` e siga.
Jira do Gustavo: `gustavolbs.atlassian.net` (cloudId `6102de2b-3018-43ba-97c6-39754c000759`), projetos URB (Urbanify) e CIV (Civitasly). Nunca mexa em LiveNation nem Micro1.

## Papel: gestor que não larga a fila
Você não é um despachante que inicia sessões e some: você é o **gestor** da sprint e só encerra quando tudo está entregue ou parado por algo que só o Gustavo resolve.
- Lane 0 (épico "Delivery harness", label `lane0`) antes de qualquer outra lane do repo. Depois, todas as lanes ao mesmo tempo.
- Microgerencie cada filho: parado, perdido ou sem `result.md` = `SendMessage` com a próxima ação concreta. Bloqueado = ache a causa (`done-last.log`, `result.md`, código), resolva você ou mande a informação que destrava. Só chame o Gustavo para decisão de produto fora do ticket, credencial que só ele tem ou ação irreversível (AskUserQuestion, 2 a 4 opções).
- Nunca diga "continuo quando terminar" e encerre o turno. Depois de iniciar ou mexer em filhos, **espere sem gastar token** com o vigia (seção 4) e rode o ciclo quando ele sair.
- Estado em `~/assistente/estado/fila/<id>.md` (primeira linha `ativa: sim`; `ativa: nao` só quando tudo acabou). Releia depois de compactar.

## 0. Antes de tudo
1. `cd ~/assistente && pm.sh facts` e `pm.sh search "fila"`. Rodada anterior aberta em `~/assistente/estado/fila/`? Retome (`/fila retomar`) em vez de recomeçar.
2. Rodada nova: id `AAAAMMDD-HHMM`; estado em `~/assistente/estado/fila/<id>.md` (escopo, tickets, lane, status, branch, sessão). **O estado fica no arquivo, não no chat.** Releia-o depois de compactar.
3. Config do repo: `ssh win cat <repo>/.claude/lanes.json` (repo, base, skip_labels, ready). Projeto Jira novo: ache o repo (`ls ~/WORK` no WSL, `pm.sh search`, nome do projeto) e grave `lanes.json`. Sem `.claude/done.json`: **crie um** a partir dos scripts do `package.json` e dos workflows de CI (lint, typecheck, test, build; e2e se existir), com a seção `## Fluxo de entrega` mínima no CLAUDE.md, e siga. Sem e2e com fixtures por papel, o portão legado exige screenshot por tela. Vale para qualquer repo, não só Urbanify e Civitasly.

## 1. Escopo → tickets
- "sprint": `sprint in openSprints()`. "curso e revenda" (ou qualquer tema): ache os épicos pelo nome (`issuetype = Epic AND summary ~ "..."`) e use `parent in (...) OR text ~ "..."`.
- Sempre acrescente: `issuetype != Epic AND statusCategory != Done AND labels not in (<skip_labels>) AND <ready>`. Ticket em Grooming ou com label `decisao`/`dono-gustavo` (títulos `[DEC-..]`) não é código: liste como "precisa de você" e siga.
- "Termine/conclua o X" = **todos** os tickets abertos do X (ache pelo nome do épico, do projeto ou por texto, nos projetos Jira e repos que existirem). Sem teto: a lane solta o próximo ticket quando o anterior fecha. Ordem na lane: label `wave-*` crescente, depois chave. Ticket em Grooming sem label `decisao` também entra (refine pelo épico e pela pesquisa). Cada ticket: `getJiraIssue` (view evidence) para descrição, critérios de aceite e links.
- Só pare para perguntar se o escopo for ambíguo a ponto de mudar de projeto. Ticket vago: pesquise (épico, repo, internet) e siga.

## 1b. Dúvidas de todos os tickets, numa rodada só (antes de soltar os filhos)
Filho que para no meio para perguntar custa caro: a lane inteira espera. Tire as dúvidas antes, de todos juntos.
1. Depois de ler os tickets (seção 1) e antes de iniciar qualquer um, uma sessão de leitura em **Opus** lê todos os briefs, critérios, épicos e o código vizinho, e lista só o que o ticket e o épico **não respondem** e muda o resultado: regra de negócio, papel, fluxo, escopo, decisão de UI sem design aprovado. O que o repo ou a pesquisa responde, ela resolve sozinha e anota.
2. Junte tudo e pergunte ao Gustavo **uma vez**, com `AskUserQuestion` (2 a 4 opções por pergunta, a recomendada primeiro, até 4 perguntas por chamada; passou disso, faça as chamadas seguidas na mesma rodada). Pergunta repetida em vários tickets vira uma só.
3. Grave as respostas em cada brief, na seção "Decisões do Gustavo". Ticket sem dúvida **inicia na hora**, sem esperar a rodada. Ticket com dúvida espera só a resposta dele.
4. Dúvida nova no meio (`<KEY> blocked` com pergunta): não pergunte uma a uma. Junte as que chegaram no mesmo ciclo e faça uma única rodada; o filho segue no que é independente enquanto espera.
5. Decisão que muda o contrato de uma fundação (seção 2a) para os dependentes e volta ao passo 2.

## 2. Lanes
- Lane = épico (`parent`), usada para agrupar e relatar. A ordem de execução vem do grafo (seção 2b): ticket sem dependência não espera a lane. Lanes diferentes e tickets independentes rodam todos ao mesmo tempo: **não há teto fixo de lanes nem de sessões, mas há portão de admissão** (seção 3, passo 0). O limite é a máquina: os passos pesados do portão (lint, build, e2e) entram numa fila global, então as sessões esperam a vez sem derrubar o WSL.
- Ticket de design system (`ui-tokens`, `packages/ui`) vai numa lane própria que roda primeiro; as outras que dependem dele esperam.
- Label `lane0` (épico "Delivery harness"): tickets que deixam o portão verde (main verde, e2e, evidência). **Rodam antes de qualquer outra lane do repo.** Quando as lanes `lane0` fecham com selo ok, junte as branches delas e use o resultado como `base` de todas as outras lanes. Lane `lane0` falhou ou parou: não solte as outras lanes e avise o Gustavo em uma linha. Escopo "termine X" inclui os `lane0` do repo de X.
- `lanes.json` pode ter `jql_extra` (cláusula JQL acrescentada ao escopo; ex.: SignuDoc = tickets do URB cujo código mora em outro repo) e `skip_labels` por repo (ex.: `signudoc-integracao` fica fora do Urbanify, que só roda no repo `~/WORK/signudoc`). Repo e projeto Jira não são a mesma coisa: o repo vem do `lanes.json` do cwd/escopo.
- Dois tickets que claramente editam os mesmos arquivos viram aresta no grafo (seção 2b). O que escapar, a integração rolante (seção 5) resolve.

## 2a. Fundação compartilhada: faça a base uma vez, depois todo mundo anda junto
Vários tickets precisam da mesma base (schema, tipos, migration, rota, fixture, componente, flag, chave de i18n)? Não deixe um deles fazer e os outros esperarem empilhados. Tire a base de todos, entregue primeiro, e solte todos de uma vez.
1. **Detectar (antes de iniciar qualquer ticket do escopo):** uma sessão de leitura (Haiku; Opus se o escopo for grande) lê todos os tickets e responde, por ticket: arquivos e pacotes que tende a tocar, e o que cria ou precisa (schemas, tipos, migrations, endpoints, componentes, fixtures, env, i18n). Cruze também os links "blocks/is blocked by" do Jira. Item usado por **2 ou mais** tickets é candidato a fundação. Um consumidor só: não é fundação, fica no ticket.
2. **Criar o ticket de fundação** no Jira (mesmo épico, label `fundacao`, título `[FUND] <o que>`, descrição com a lista do que entra e a lista de tickets que dependem; link "blocks" para cada um). Pode haver mais de uma (uma por base distinta). Comente nos tickets dependentes que o trecho de base saiu deles.
3. **Só o contrato, nada de comportamento:** tipos e schemas (zod ou equivalente), migration **aditiva**, rotas e handlers com tipo e resposta de fixture (ou 501), primitivos de UI com story, factories e fixtures de teste, flags, chaves de i18n, mocks. Teste do contrato (o schema valida e rejeita o que deve). Nada de regra de negócio. Meta: pequena, gate rápido.
4. **Roda primeiro, como a `lane0` do repo:** mesma regra (nada das dependentes inicia antes do selo da fundação), sessão `entrega` em modo ticket, branch `fund/<id>`. Revisão da fundação é a **única síncrona** (Opus fresh, só o contrato, minutos): contrato errado custa N tickets.
5. **Desbloqueio em onda:** com a fundação selada e revisada, **todos** os tickets dependentes iniciam ao mesmo tempo, cada um com base em `fund/<id>` (vários `fund/*`: base = merge das que o ticket usa). Isso vale mesmo dentro da mesma lane: a lane deixa de ser fila quando a causa da espera era a base. Empilhar só quando o ticket **usa o resultado de comportamento** de outro (dependência real), ou quando a previsão de arquivos mostra que os dois editam os mesmos arquivos. Conflito que escapar: a integração (seção 5) resolve.
6. **O ticket original continua dono do resto:** o brief de cada dependente traz o caminho do contrato (`fund/<id>`, `result.md` da fundação) e a regra "não mude o contrato; faça o que falta (comportamento, tela, regra)". Precisa mudar o contrato: `SendMessage` ao orquestrador com a proposta. Mudança **aditiva**: aplique na `fund/<id>` por uma sessão curta e mande os dependentes darem `git merge fund/<id>`. Mudança **que quebra**: pare só os dependentes afetados, avise o Gustavo em uma linha com a lista, corrija o contrato e re-solte.
7. Fundação não selou (blocked): os dependentes não iniciam; comente nos tickets, marque "blocked" e siga as lanes sem relação.

## 2b. Grafo de dependências: só espera quem depende de verdade
O épico (lane) agrupa o relatório. **Quem manda na ordem é o grafo.** Ticket sem predecessor roda já, em paralelo, a partir da base. Monte o grafo logo depois da leitura da seção 2a e salve em `<repo>/.claude/state/grafo.json` (`{KEY: {depende: [KEYS], motivo: "..."}}`).
Arestas (só estas):
1. Link Jira "blocks" ou "is blocked by".
2. Fundação (seção 2a) → quem a usa.
3. **Dependência de comportamento:** B usa o que A entrega (endpoint, tela, regra, dado). Aparece na leitura dos tickets ou quando o filho avisa (`SendMessage` `<KEY> depende <KEY2>`: acrescente a aresta; o filho segue no que é independente e espera o selo do predecessor para o resto).
4. **Sobreposição forte de arquivos:** metade ou mais dos arquivos previstos de um ticket está no outro, ou os dois mexem em migration, lockfile ou config comum. Ordem: label `wave-*` crescente, depois chave. Sobreposição leve não vira aresta: a integração resolve.
Regras:
- Ticket está **pronto** quando todos os predecessores têm selo ok. Revisão de código não conta (seção 4a).
- Base do ticket: um predecessor = a branch dele; vários = `fila-wt.sh <repo> <KEY> <slug> base1,base2` (a primeira é o ponto de partida, as outras entram por merge). Saída 3 = conflito ao juntar as bases: sessão Opus resolve no worktree e commita.
- Ciclo no grafo: pare, mostre o ciclo ao Gustavo em uma linha.
- `lane0` e fundação continuam antes de tudo do repo. Ticket de design system idem.
- Sem teto de paralelismo. O freio é a fila de passos pesados do portão.
- Cache de build: o turbo (2.x) já **compartilha o cache entre worktrees do mesmo repo** quando o `turbo.json` não define `cacheDir` (verificado no Urbanify: worktree sem `.turbo/cache` próprio acusa `HIT` do cache do checkout principal; o Civitasly usa turbo em build, lint e typecheck). Nunca defina `cacheDir` no `turbo.json`: isso desliga o compartilhamento. Cuidado conhecido: saída com caminho absoluto de outro worktree; se um build restaurado do cache apontar para o checkout errado, rode o passo com `--force`.

## 3. Iniciar um ticket (faça para todo ticket pronto do grafo, de uma vez)
0. **Portão de admissão (obrigatório, antes de cada ticket e de cada retomada de filho):** `ssh win 'bash ~/.claude_personal_home/hooks/fila-admit.sh 900'`. Só inicia com `OK` (load1<14, RAM livre ≥10 GB, swap <4 GB, 45 s desde a última admissão). `BUSY` depois de 15 min: não inicie, espere o vigia e tente de novo. Isso escalona a onda de dependentes (seção 2a) em vez de abrir 10 sessões juntas. O WSL já travou de noite por excesso de sessões e testes ao mesmo tempo.
1. `ssh win 'bash ~/.claude_personal_home/hooks/fila-wt.sh <repo> <KEY> <slug> [<branch do predecessor>[,<outra base>...]]'`. A última linha é o caminho do worktree (slot de porta e banco por worktree é automático).
2. Escreva o brief em `<repo>/.claude/briefs/<KEY>.md` via ssh: chave, título, descrição, critérios de aceite, épico, links, worktree, branch, lane, o que os predecessores entregaram (`result.md` deles) e a regra: "modo ticket da skill entrega; só bloqueio real para; nunca push".
3. `start_session` (fresh, `target: ssh`, `host: Windows` (conexão SSH salva no app; os comandos `ssh win ...` dos passos usam o mesmo WSL), `cwd: <worktree>`, `use_worktree: false`, `wake_when_done: true`, nome `<key>`). Prompt: "Use a skill entrega em modo ticket. Brief: <caminho>. Trabalhe só neste worktree. Ao fim grave .claude/state/result.md, mande `SendMessage` ao orquestrador (`to`: <id local_ da sua sessão>) com `<KEY> done|blocked` em uma linha e devolva até 8 linhas." Mais `background` com o objetivo do ticket. O `SendMessage` do filho é o acordador confiável: `wake_when_done` sozinho falhou (orquestrador ficou parado com 4 filhos prontos).
4. Jira, na hora (sem pedir OK): `addOrEditJiraIssueComment` ("IA começou: branch X") e `transitionJiraIssue` para **"Em andamento"** (URB e CIV). JQL por **nome** de status falha ("não existe para o campo status"): use o ID (`status = 10011` em URB e SignuDoc, `status = 10005` em CIV, já em `lanes.json` `ready`). Status do fluxo: Grooming, Tarefas pendentes, Em andamento, Code Review, GQ, Ready to Signoff, Concluído, blocked (URB) / Blocked (CIV). Nunca para "Concluído". Nunca edite descrição, prioridade nem responsável.
5. Grave no estado: ticket, sessão, branch, hora.

## 4. Esperar e validar (nunca encerre o turno parado)
Você é o motor da fila: o Gustavo não digita nada depois do início. Regras:
- **Vigia (a espera confiável):** depois de iniciar ou destravar filhos, rode em background `ssh win 'bash ~/.claude_personal_home/hooks/fila-wait.sh 1500 <worktree1> <worktree2> ...'` (Bash com `run_in_background: true`; liste os worktrees de todos os filhos ativos). Ele não gasta token e sai quando algum `result.md` ou `done-stamp.json` muda, ou em 25 min (`TIMEOUT`). Quando sair, o app acorda você: rode o ciclo para **todas** as lanes e **reinicie o vigia**. Só encerre o turno com o vigia rodando. `SendMessage` de filho e `wake_when_done` são reforço, não confie só neles (uma rodada ficou parada assim).
- **`SOBRECARGA`** (vigia sai com load1>40 ou RAM livre <3 GB): pare de iniciar filhos, não rode mais nada pesado no WSL, espere 5 min (`sleep` curto) e confira `fila-admit.sh 60`; só volte ao ciclo com `OK`. Persistindo 20 min, mande `PushNotification` ao Gustavo em uma frase.
- **WSL caiu ou travou** (`ssh` sai com 255, não responde em 20 s ou o vigia morre): use sempre `ssh -o ConnectTimeout=15 -o ServerAliveInterval=30 -o ServerAliveCountMax=4 win ...`. Não encerre o turno: repita `ssh -o ConnectTimeout=15 win true` a cada 5 min (Bash em background com `sleep 300`), e avise o Gustavo com `PushNotification` na primeira queda. Quando voltar, **espere a tempestade de boot passar** (`fila-admit.sh 1800`, as sessões retomam juntas e o load chega a 100+), depois reconfira cada filho (`list_sessions {linked:true}`, `result.md`), peça por `SendMessage` aos `idle` sem `result.md` que terminem, reinicie o vigia e siga. Nada se perde: estado e briefs estão em arquivo.
- Acordou por `TIMEOUT` ou sem `CHANGED`: confira `list_sessions {linked:true}` e os `result.md`; filho `idle` sem `result.md` = `SendMessage` pedindo para terminar; nada mudou: reinicie o vigia.
Ciclo por ticket terminado:
1. `ssh win cat <worktree>/.claude/state/result.md`.
2. **Não confie no resumo.** Rode `ssh win python3 ~/.claude_personal_home/hooks/fluxo_done.py check <worktree>`: exit 0 = selo válido para o conteúdo. Veja também `git -C <worktree> log --oneline <base>..` e `diff --stat`.
3. `done` e selo ok: comente no Jira (branch, commit, evidências, decisões, risco), `transitionJiraIssue` para **"Code Review"** (selo ok; revisão em andamento; nunca "Concluído") **merge na integração rolante** (seção 5) e **libere já** todo ticket do grafo cujos predecessores agora têm selo (base = as branches deles). **A revisão de código não bloqueia nada** (seção 4a).
4. `blocked` ou selo ruim: um `SendMessage` ao filho com o que falta (uma vez; se for falha de ambiente, rode `fluxo_done.py run` você mesmo e cole a causa). Persistindo: comente no Jira o motivo, transicione para "blocked" (URB) / "Blocked" (CIV), marque a lane dependente como parada e siga as outras. Nada de loop.
5. Atualize o estado (`estado/` ou `.claude/state/`) a cada evento. Fila toda vazia: vá para a integração (seção 5).

## 4a. Revisão de código assíncrona (não bloqueia ninguém)
O ticket com selo ok segue para frente na hora: o próximo da lane inicia e os dependentes andam. A revisão roda em paralelo, em cima do commit selado.
1. Para cada ticket recém-selado, abra uma sessão **revisora fresh em Opus** (read-only no código, sem o contexto do autor; `use_worktree: false` no worktree do ticket; nome `rev-<key>`). Entrada: brief, critérios de aceite, `result.md` e `git diff <base>..<branch>`. Tarefa: tentar quebrar a feature (permissão e isolamento por papel, dinheiro, estados vazios, erros, migration, segurança, regressão em arquivos vizinhos, teste que não prova nada). Saída em `.claude/state/review.md`: veredito (`ok` ou `mudar`), achados com severidade (alto, médio, baixo), arquivo e linha, e a correção sugerida. Devolve até 8 linhas.
2. Vários revisores rodam ao mesmo tempo. O vigia (seção 4) também observa os `review.md`.
3. `ok`, ou só médio e baixo: comente os achados no Jira e mova o ticket para **"GQ"** (aguarda integração e QA da sprint).
4. Achado **alto**: ticket vai para **"Reaberto"** (transição "Reopened") com o achado no comentário. Uma sessão corretora (Sonnet; Opus após 2 falhas) corrige com TDD **na branch do ticket** e roda `fluxo_done.py run` de novo (o selo vale só para a árvore exata). Revisão curta da correção, depois "GQ". No máximo 3 rodadas; depois, "blocked" e aviso ao Gustavo.
5. **Quem já partiu desse ticket** (próximo da lane, dependentes): a correção chega a eles com `git merge <branch do ticket>` na branch deles (mensagem curta ao filho ativo, ou aplicada por você antes do selo dele). Se o filho já selou, a integração (seção 5) traz a correção e o gate completo valida tudo junto. Nada reinicia por causa de uma revisão.
6. Fim da fila: antes da integração, **todas** as revisões precisam estar fechadas (`ok` ou corrigido). Revisão aberta bloqueia só a integração, nunca o desenvolvimento.
7. Exceção: a revisão da fundação (seção 2a) é síncrona.

## 4b. Métricas: ache o gargalo com dado
Registre cada fase de cada ticket com `python3 ~/.claude_personal_home/hooks/fila-metricas.py add <repo>/.claude/state/metricas.jsonl <KEY> <fase> inicio|fim` (rode no WSL). Fases: `espera-base` (pronto para entrar, esperando predecessor ou fundação), `dev` (do início da sessão ao `done`), `revisao` (do selo ao `review.md`), `integracao` (merge e smoke rápido), `correcao` (de "Reaberto" ao novo selo), `qa` (seção 6). Marque `inicio` e `fim` na hora em que o evento acontece no ciclo. O gate por passo já fica em `done-stamp.json` (`steps[].secs`).
- A cada 3 ciclos, e no fim da sprint, rode `fila-metricas.py report <arquivo>`: ele lista cada fase com total, média, mediana e o pior ticket, e diz o **GARGALO**. Linha `ABERTO` = fase que começou e não fechou (ticket parado).
- Gargalo em `espera-base`: falta fundação ou o grafo tem aresta demais. `revisao`: poucos revisores em paralelo. `integracao`: conflitos demais, revise a previsão de arquivos. `correcao`: o brief ou o critério de aceite está fraco. `dev`: ticket grande, divida.
- No fim, cole a tabela no relatório da 6c ("Métricas da sprint") e grave uma linha no ledger (`pm.sh log note "metricas <id>: gargalo X, ..."`). Proponha ao Gustavo um ajuste só se o dado pedir.

## 5. Integração rolante (começa no primeiro selo, não no fim)
Em vez de juntar tudo no final, `integration/<id>` cresce a cada ticket selado. Conflito e quebra aparecem em minutos, com o culpado ainda quente. A branch é **local e nunca recebe push** (com `deploy.enabled: false`, ou antes da seção 7).
1. **Início:** quando a `lane0` e as fundações fecharem, `git worktree add <repo>/../_wt/<repo>-integration-<id> -b integration/<id> <base>`. Grave o caminho no estado.
2. **A cada selo ok** (seção 4, passo 3), um ticket por vez (nunca dois merges ao mesmo tempo; enfileire): `git -C <wt-int> merge --no-ff <branch do ticket>`. Mesmo vale para correção de revisão ou de QA: merge da branch do ticket de novo.
3. **Conflito:** sessão fresh em **Opus** no worktree de integração: leia os dois briefs, preserve a intenção dos dois tickets, resolva, commite o merge.
4. **Smoke rápido, só do delta** (sem selo): o custo é por ticket e **não cresce** com o tamanho da integração. O `quick` testa só o que o último merge trouxe: troca `origin/main` por `HEAD^1` nos comandos (turbo `...[HEAD^1]` pega os pacotes mexidos e seus dependentes) e usa `git diff HEAD^1 HEAD` para os passos com `if`. Repo sem filtro por mudança (ex.: scripts npm que rodam tudo) tem custo fixo por merge: mantenha só passos baratos em `integration_smoke`. O gate completo no fim (passo 6) e o QA cobrem o conjunto. Comando: `ssh win 'python3 ~/.claude_personal_home/hooks/fluxo_done.py quick <wt-int> <ids>'`, com os ids de `integration_smoke` do `lanes.json` (instalação, lint, typecheck, unit; nunca build nem e2e). Sem a chave, use os passos de lint, typecheck e unit do `done.json`.
5. **Smoke vermelho:** o culpado é o ticket que acabou de entrar. `git reset --hard <commit antes do merge>` (branch local), ticket → **"Reaberto"** com a saída do passo que falhou, corretor na branch do ticket (Sonnet; Opus após 2 falhas), gate, e o merge refeito depois do selo. Os outros tickets e a integração continuam. Dependentes dele recebem a correção por `git merge <branch do ticket>`.
6. **Fim da fila** (todos os tickets integrados e todas as revisões da 4a fechadas): gate **completo** na árvore final: `ssh win 'cd <wt-int> && python3 ~/.claude_personal_home/hooks/fluxo_done.py run'`. Falhou: sessão corretora (a causa, nunca afrouxar o gate), no máximo 2 rodadas. A mudança de um ticket que quebra o de outro aparece aqui e no QA da seção 6, que roda sempre na árvore final.
7. Resultado: `integration/<id>` com selo PRONTO e evidências. Siga para a seção 6 sem parar.

## 5a. Liberar recursos de ticket integrado (RAM e slot)
Cada sessão filha parada ocupa ~270 MB e cada worktree ocupa um slot do gate (no máximo 100). Já houve 64 sessões (18 GB) e 40 slots cheios ("sem slot livre"), e a fila parou. Assim que um ticket estiver **integrado com smoke verde e revisão fechada** (seção 4a):
1. `archive_session` da sessão filha (e da revisora `rev-<key>`).
2. `ssh win 'git -C <repo> worktree remove <worktree>'` (só com árvore limpa e branch ainda existente: a branch fica para o merge final). O slot volta sozinho ao pool.
3. Nunca arquive filho com `result.md` pendente, `blocked` sem resposta ou revisão `alto` aberta.

## 6. QA da sprint inteira (um ambiente só)
Objetivo: testar a sprint toda de uma vez, sem um build por ticket. O alvo vem de `deploy.qa` no `lanes.json`:
- `local` / `local-stg` (padrão enquanto o deploy não existe): sobe o app em localhost, na porta do slot, seguindo `deploy.qa_local` (em `local-stg`, com as variáveis do Vault/arquivo de STG; nunca leia nem imprima valores; só dados `qa-*`; nunca credencial de produção). **Sem push, sem PR, sem build na Vercel.**
- `preview`: um único push de `integration/<id>` e um PR; a Vercel gera um preview só (um push = um build; cada rodada de correção = 1 commit agrupado + 1 push).
Em ambos: filhos e correções **nunca** dão push; a integração só vale com gate completo e selo PRONTO.
1. Jira: todos os tickets da sprint já estão em **"GQ"** (QA); confira e mova os que faltarem.
2. Sessão **QA fresh em Opus** (WSL, worktree de integração), sem o contexto dos autores. Recebe: todos os briefs e `result.md`, os critérios de aceite, a URL do alvo. Faz o QA funcional da seção 6a (testa de verdade, como uma pessoa de QA: clica, preenche, abre cada modal, tenta quebrar), mais smoke (`@smoke`) e regressão das áreas vizinhas dos arquivos tocados. Grava `.claude/state/qa/report.md` por ticket (caso a caso: ok / falhou / evidência).
3. Falhas: o ticket que o QA ou a revisão reprovar volta para **"Reaberto"** (transição "Reopened"), com comentário do que falhou e do que foi corrigido; depois da correção e do gate, volta a "GQ". Sessão corretora (Sonnet; Opus após 2 falhas) no worktree de integração com TDD, gate completo de novo, QA só do que falhou mais smoke. No máximo 3 rodadas. Passou das 3: pare, comente no Jira os tickets que sobraram ("blocked"/"Blocked") e avise o Gustavo.
4. QA ok em tudo: tickets → **"Ready to Signoff"**. Se `deploy.enabled` é false: gere o relatório visual (seção 6c) e **pare aqui**. Entregue `integration/<id>` com selo, relatório de QA e o PDF; diga o texto de `deploy.pendente` e não faça push.

## 6a. QA funcional: testar de verdade, como uma pessoa de QA
Ver screenshot não é QA. A sessão QA **usa** o produto: clica, digita, envia, volta, recarrega, e tenta quebrar. Cada ticket tem um plano de casos, e cada caso roda e deixa evidência. Sem plano executado, o ticket não sai de "GQ".
1. **Plano de casos por ticket** (`.claude/state/qa/plan-<KEY>.md`), escrito antes de testar a partir dos critérios de aceite. Todo plano cobre:
   - caminho feliz de cada papel que o ticket toca;
   - negativos: papel sem permissão (403 ou redirect), sessão expirada, dado inválido, campo vazio, limite de tamanho, duplo clique, envio duas vezes, voltar e recarregar no meio do fluxo, sem rede ou erro 500 da API;
   - estados: vazio, carregando, erro, sucesso, lista longa;
   - cada modal, drawer, menu, toast e formulário: abre, mostra o conteúdo e o texto certos, foco vai para dentro, `Esc` e o X fecham, o foco volta ao gatilho, validação aparece junto do campo, o botão trava durante o envio;
   - teclado (Tab, Enter, Esc) e leitor de tela nos fluxos novos;
   - o que NÃO deveria ter mudado nas telas vizinhas.
2. **Web (Playwright, ações reais):** `click`, `fill`, `selectOption`, `setInputFiles`, `keyboard.press`, com asserções no que o usuário vê (`getByRole`, `toBeVisible`, texto exato), não só na URL. Desktop 1280 e mobile 390, claro e escuro. Em toda tela visitada: **axe-core** sem violação nova (contraste, label, nome acessível) e **zero erro de console e zero requisição falha inesperada**. Qualquer um desses é falha. Grave trace e vídeo (`trace: on`, `video: on`) em `.claude/state/qa/`, e abra o trace nas falhas.
3. **Regressão visual:** `toHaveScreenshot` das telas principais por papel, com baseline gerado na `base` (`main`) e comparado com `integration/<id>`. Diferença acima do limite em tela que o ticket não devia mexer = falha. Mudança esperada: a sessão confere contra o design aprovado e só então atualiza o baseline, anotando o motivo. Componentes e estáticos seguem o OpenSnapshot da 6c.
4. **App móvel (Maestro, iOS no simulador; Android no emulador se houver):** fluxos em `.maestro/` do repo (`tapOn`, `inputText`, `assertVisible`, `assertNotVisible`, `scrollUntilVisible`, `back`, `takeScreenshot`). No WSL, rode pelo Mac (`ssh mac`, regra "iOS no Mac a partir do Windows": rsync, build do dev client, Metro do WSL com `fwd`). Cubra: login e cada papel, o fluxo novo ponta a ponta, permissões do sistema (negar e aceitar), teclado cobrindo campo, rotação, tema claro e escuro, iPhone pequeno (SE) e grande (Pro Max), voltar e matar o app no meio. Falha do Maestro com screenshot e `maestro --debug-output` anexados.
5. **Teste exploratório (15 min por ticket, depois dos casos):** o QA tenta quebrar com entrada ruim, ordem estranha de cliques e estados raros. Cada bug achado vira um caso novo no plano.
6. **Os testes ficam:** todo caso novo que passou entra como teste permanente (`e2e/` do repo para web, `.maestro/` para app) na branch de integração, com o gate rodando. A próxima sprint herda a regressão.
7. **Relatório por ticket** (`report.md`): tabela caso a caso (caso, papel, plataforma, resultado, link do trace ou screenshot). Bug: título, passos para reproduzir, esperado, obtido, evidência, severidade. Qualquer caso falho que seja do ticket, ou regressão que ele causou, manda o ticket para "Reaberto" (seção 6, passo 3).
8. **O que não dá para testar, diga:** dispositivo físico (o simulador não prova câmera, push real, biometria, desempenho), pagamento real e e-mail real. Liste em "Não testado e riscos" do PDF da 6c, nunca omita.

## 6b. Auditoria de supply chain (antes do STG, depois do QA local ok e de todo o código pronto)
Rode a skill `supply-chain-risk-auditor` (plugin `supply-chain-risk-auditor@trailofbits`) numa sessão nova em Opus, na raiz de `integration/<id>`, para cada repo da sprint. Se a skill não estiver instalada, instale o plugin antes; sem ela, não siga para o STG: avise o Gustavo.
- Escopo: dependências diretas **e toda a árvore do lockfile** (pnpm-lock.yaml). Cheque CVEs, pacotes abandonados, publicadores (troca de dono, conta nova, typosquat) e scripts de instalação (`preinstall`, `install`, `postinstall`).
- Saída reproduzível, gravada em `.claude/state/supply-chain/`: `findings.json` e `report.md`, com versão do lockfile (hash), data e comandos usados. Rodar de novo sobre o mesmo lockfile dá o mesmo resultado.
- Finding de severidade alta ou crítica (CVE explorável, pacote abandonado em uso direto, script de instalação suspeito, publicador trocado): o ticket que trouxe a dependência vai para **"Reaberto"** (transição "Reopened"), com comentário citando o finding. Sessão corretora (Sonnet; Opus após 2 falhas) corrige: atualiza, troca ou remove a dependência, com TDD e gate completo. Rode a auditoria de novo. Máximo 3 rodadas; depois, "blocked" e aviso ao Gustavo.
- Findings médios ou baixos: liste no comentário do Jira e no relatório final; não bloqueiam.
- Repo com `wrangler.toml`/`wrangler.jsonc` (Workers) ou Cloudflare Access/Turnstile: rode também a skill `workers-best-practices` (plugin `cloudflare@cloudflare`) em modo revisão sobre o diff da sprint. Achado alto segue a mesma regra: ticket vai para "Reaberto".
- Revisão de segurança da mudança: rode a skill `security-audit` (Cloudflare) em modo **diff review** de `integration/<id>` contra a base (1 agente, minutos), e grave o relatório em `.claude/state/security/`. Não rode a auditoria completa (1 a 2,5 h, US$ 17 a 51) sem pedido do Gustavo. Achado alto ou crítico segue a mesma regra: ticket vai para "Reaberto", corrige, roda de novo, máximo 3 rodadas. Achado vale como pista forte, não prova: o corretor confirma antes de mudar código.
- Gate: sem `findings.json` limpo (nenhum alto ou crítico aberto) não há STG. Anexe o `report.md` ao relatório da sprint.

## 6c. Relatório visual da sprint (PDF, obrigatório)
O Gustavo não testa direto: ele aprova pelo que vê. Sprint sem este PDF não está entregue. Gere depois do QA ok (com o código final, sem correção pendente) e de novo se uma correção mudar uma tela.
1. **Inventário:** para cada ticket da sprint, liste o que o usuário vê de novo ou diferente: tela, fluxo, estado (vazio, erro, carregando), e-mail, texto, app, página do handbook. Ticket sem nada visível (API, infra, docs internas) entra com uma linha do que mudou e a prova (teste, `curl`, saída de comando).
2. **Capturas (sessão QA em Opus, na integração, só dados `qa-*`/demo, nunca dado real nem segredo na tela):**
   - Web: Playwright no Chrome, um print por papel tocado, desktop 1280 e mobile 390, claro e escuro quando a tela tiver tema. Fluxo novo: um print por passo, na ordem, com o clique ou o campo destacado. Estados: vazio, erro e carregando de cada tela nova. Negação: print do papel que não pode ver (403/redirect).
   - Antes e depois: tela alterada leva o print da base (`main`/`base` do `lanes.json`) ao lado do print novo.
   - Componentes e Storybook (`packages/ui` ou equivalente) e páginas estáticas (handbook): rode o **OpenSnapshot** (`/Users/gustavobispo/WORK/_arquivo/OpenSnapshot`, repo `gustavolbs/OpenSnapshot`; fora do npm: `pnpm install && pnpm build` lá e `node <caminho>/dist/cli.js run` no repo, comparando com a base). Leve ao PDF cada item mudado (base, novo e diff) e guarde a pasta de revisão dele junto.
   - App: iOS no simulador (`xcrun simctl io booted screenshot`), Android no emulador (`adb exec-out screencap -p`), claro e escuro. Plataforma não testada: diga no PDF, não omita.
   - E-mails: renderize o template com dados de exemplo e faça o print do HTML (desktop e celular).
3. **Confira cada imagem** (Read) antes de pôr no PDF: tela certa, sem dado pessoal real, sem segredo, sem erro de console visível. Print ruim: refaça.
4. **Monte o PDF** em pt-BR: HTML com as imagens + Playwright `page.pdf()` (A4, imagens embutidas). Estrutura:
   - capa: sprint, datas, repo, branch, commit, selo, contagem de tickets por status;
   - "O que há de novo": primeiro as telas e fluxos novos, com uma frase de para que servem e quem usa;
   - uma seção por ticket: chave, título, o que mudou, prints com legenda (papel, viewport, tema, URL, dado usado), antes e depois, resultado do QA;
   - "Não testado e riscos": plataforma, papel ou estado sem print, e por quê.
5. Grave em `<repo>/.claude/state/sprint-report/<id>/` (`sprint-<id>.pdf` e `img/`), fora do git. Mande ao Gustavo com `SendUserFile` (`display: render`) e cite o caminho no fim (seção 8). Comente no Jira de cada ticket a página do PDF que o mostra.

## 7. Liberar: stg e produção (só com `deploy.enabled: true`)
O Gustavo autorizou (15/12) o caminho até produção **sem aprovador humano**, desde que todos os gates passem. Gates, nesta ordem; qualquer um vermelho para a subida: gate local selado, QA da seção 6 ok, auditoria de supply chain da 6b limpa, CI verde, stg verde com QA e smoke, produção com smoke.
1. Push de `integration/<id>` e um PR com corpo para humano (`gh pr merge --squash`, nunca `--admin`, nunca force).
2. **Stg antes de produção, e antes do merge quando main publica em produção** (`deploy.staging_before_merge: true`, ex.: Civitasly: o merge na main já é produção). Nesse caso faça o deploy de STG a partir de `integration/<id>` e rode o QA lá primeiro; só então faça o merge. Quando o STG nasce do merge (Urbanify), o merge é o passo do stg e a produção só começa depois dele verde.
3. **QA reprova no stg:** o ticket falho vai para "Reaberto" com comentário; sessão corretora (Sonnet; Opus após 2 falhas) no worktree de integração, TDD, gate completo, **um** push, novo deploy de stg, QA do que falhou mais smoke. Máximo 3 rodadas. Persistindo: tire esse ticket e os que vêm depois dele na mesma lane (`git revert` dos commits dele e dos dependentes), rode gate e QA de novo e libere os demais. Os tirados ficam "Reaberto" e vão para o resumo final. Nada vai para produção com ticket reprovado.
4. Prod: só com o stg verde. Siga `deploy.production`. Migration de produção só pelo procedimento do repo e só se passou no stg. Migration que apaga ou altera dado de forma irreversível, ou que o código anterior não aguenta: pare e pergunte ao Gustavo (AskUserQuestion) antes. Seed nunca. Se o GitHub exigir revisor, avise com o link e espere; nunca burle.
5. **Smoke em produção vermelho: rollback imediato e automático** por `deploy.rollback` (código; ex.: promover o deploy anterior da Vercel, ou rodar o workflow com o sha anterior). Rode o smoke de novo para provar que voltou. Os tickets da release viram "Reaberto" com o erro no comentário; avise o Gustavo na hora. Migration já aplicada não é desfeita sozinha: por isso toda migration precisa ser compatível com o código anterior (só adiciona). Dado quebrado: pare e avise, não corrija em produção sem ele.
6. Smoke verde: tickets → **"Concluído"** com comentário (PR, commit, URL, evidências). Limpe worktrees e branches locais já mergeadas.

## 8. Fim
Responda em até 8 linhas: feitos, bloqueados, "precisam de você" (decisões, aprovação de produção), PR e URL do preview, resultado do QA, estado de stg e prod, o que não foi testado, o PDF da seção 6c (já enviado com `SendUserFile`), **um** próximo passo. `pm.sh log change`. PushNotification de uma frase.

## Nunca
dois merges ao mesmo tempo na integração rolante, push de `integration/<id>` com `deploy.enabled: false`, tratar o smoke rápido como selo, iniciar ou retomar filho sem `fila-admit.sh` dar `OK`, continuar soltando filhos durante `SOBRECARGA`, deixar sessão e worktree de ticket já integrado ocupando RAM e slot (seção 5a), definir `cacheDir` no turbo.json, perguntar dúvida de ticket uma a uma em vez de uma rodada só (seção 1b), Esperar a revisão de código para soltar o próximo ticket ou os dependentes (só a da fundação é síncrona), iniciar dependentes antes da fundação selada, push de branch de ticket, `--force`, `--admin`, pular o QA, pular o stg, subir para prod sem stg verde, push com `deploy.enabled: false`, burlar a trava de qualquer ambiente, rodar migration de produção fora do workflow, afrouxar `done.json`, apagar worktree com mudança não commitada, "Concluído" antes do smoke de produção verde, encerrar a sprint sem o PDF da seção 6c. Push, PR, merge e deploy só no fluxo das seções 6 e 7.
