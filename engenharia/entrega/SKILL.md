---
name: entrega
description: Entrega de feature sem babá. Use quando o Gustavo disser "/entrega", "faça isso", "larga na mão da IA", pedir uma feature para rodar sozinha, ou quando o prompt trouxer um brief de ticket (modo ticket, vindo do /fila). Pergunta as dúvidas, aprova design e plano, depois executa o loop inteiro (TDD, portão de pronto, revisão, evidência por papel) sem parar, num worktree próprio.
---

# /entrega: feature sem babá

Fases 1 a 3 são com o Gustavo. A Fase 4 roda sozinha. O Stop hook impede "pronto" sem o selo do portão. `pm.sh` abaixo = `~/.claude_personal_home/hooks/pm.sh`.

## Antes de tudo
**Modo ticket** (o prompt traz um brief do /fila): use o worktree do brief e pule o passo 3. Sem a seção no worktree, leia-a no CLAUDE.md da checkout principal. Sem `done.json`: grave `result.md` com `status: blocked` e pare.
1. Leia a seção `## Fluxo de entrega` do CLAUDE.md do repo e confirme que existe `.claude/done.json` (aqui ou na checkout principal). Sem ele, pare e proponha criar.
2. `pm.sh facts` e `pm.sh search` sobre o tema (não repita pergunta já respondida).
3. Trabalhe num worktree próprio da tarefa (`superpowers:using-git-worktrees`; reaproveite se já existe). A checkout principal pode estar suja com outro trabalho: nunca rode o portão nela.

## Fases 1 a 3 (interativas, a última vez que o Gustavo precisa estar)
- Fase 1: `superpowers:brainstorming`. Toda dúvida lógica vira AskUserQuestion (2 a 4 opções, recomendada primeiro). Esgote as dúvidas.
- Fase 2 (só se mexe em UI): design vem do canvas/tema do repo. Divergência ou tela nova: proponha e espere o OK.
- Fase 3: `superpowers:writing-plans`. O plano lista, por tarefa, o modelo (Sonnet implementa, Haiku só coisa barata, Opus revisa) e, **obrigatório**, a tabela de papéis tocados: o que cada papel pode ver/fazer e o que NÃO pode (negação). Peça o OK. Esse OK é o último gate humano.

## Fase 4 (sem parar, sem pedir confirmação)
1. Grave `.claude/state/entrega.md` (objetivo, tarefas, status, rodada do portão). Atualize a cada tarefa. Após compactar, releia esse arquivo antes de agir.
2. Grave `.claude/feature.json` do plano: `{"screens":[{"role":"<papel>","path":"/rota"},{"role":"<papel>","path":"/rota","deny":true}]}`. Uma tela por papel tocado, mais `deny` para cada negação do plano. Papel sem fixture de e2e: crie a persona como parte da feature.
3. Para cada tarefa, um subagent Sonnet (modelo explícito) com TDD: teste vermelho, código, teste verde, só os testes do que mudou. Teste e build rodam no slice: `systemd-run --user --scope -q --slice=fila-heavy.slice -p MemoryMax=16G -p MemorySwapMax=0 -- bash -lc 'pnpm vitest run <arquivo>'` (um comando só dentro das aspas, sem `&&` nem `;`). Uma tarefa por vez. Falhou 2 vezes: suba o modelo.
4. Fim das tarefas: `python3 ~/.claude_personal_home/hooks/fluxo_done.py run` na raiz do worktree, **com `run_in_background: true`** (o portão passa de 10 min e pode esperar vaga na fila global de passos pesados); espere o aviso de fim e leia a saída. Falhou: leia o resumo e `.claude/state/done-last.log`, corrija a **causa** (nunca afrouxe teste, lint ou o `done.json`), rode de novo. Máximo 5 rodadas; depois disso é bloqueio.
5. Passou: revisão. **Modo ticket: não rode nem espere a revisão**; a fila revisa em paralelo (fila, seção 4a). Fora do modo ticket: subagent novo em Opus, sem o contexto do autor, recebe o plano e o diff e tenta quebrar a feature (permissão, isolamento, dinheiro, estados vazios). Corrija o que for real e rode o portão de novo (o selo vale só para a árvore exata).
6. UI: leia cada PNG de `.claude/evidence/` (Read) e compare com o design aprovado: papel, viewport, estados. Rode `impeccable` (crítica) e, se for página, `hallmark audit`. Problema visual real: corrija, rode o portão de novo.
7. Não faça push, merge nem deploy: isso é do Gustavo. Commit só no modo ticket. Deixe o worktree limpo de lixo e a branch pronta.
8. Registre `pm.sh log change "..."` e `pm.sh fact open <chave> "..."` para o que sobrar.

## Modo ticket (o prompt traz um brief de ticket, vindo do /fila)
Ninguém vai responder: pule as Fases 1 a 3 interativas e rode tudo sozinho. Sem PushNotification: o aviso é só `result.md` + `SendMessage` ao orquestrador.
1. Leia o brief (caminho no prompt): ticket, critérios de aceite, decisões do Gustavo, worktree, branch, predecessores. Trabalhe só nesse worktree.
2. Dúvida: ache a resposta, nesta ordem: o brief, o ticket e o épico; o código e docs do repo (`pm.sh search`); a internet (Context7 para bibliotecas, WebSearch para o resto). Escolha o caminho mais simples e correto e grave em `.claude/state/decisions.md` (pergunta, fonte, escolha). Não pergunte.
3. O plano vai direto para `.claude/state/entrega.md` (com modelo por tarefa e a tabela de papéis com negação) e a execução começa na hora.
4. Precisa do que outro ticket entrega: `SendMessage` ao orquestrador `<KEY> depende <KEY2>` e siga no resto. Quando ele mandar, dê `git merge <branch de KEY2>`. Acabou o resto sem o merge: grave `status: blocked` com `depende <KEY2>` e pare.
5. Bloqueio real: credencial ou ação irreversível; decisão de produto que o brief, o ticket e o épico não respondem; tela nova sem design no canvas/tema do repo (nunca invente visual). Grave `result.md` com `status: blocked` e a pergunta, e pare.
6. Commit: depois do selo `PRONTO`, commite **tudo** na branch local do ticket (mensagem clara em inglês dos EUA, sem linha de coautoria nem selo de IA). `git status --porcelain` fora de `.claude/` fica vazio. O selo vale para o conteúdo, então o commit não o invalida. Nunca faça push, merge nem deploy.
7. Ao terminar (ou travar), grave `.claude/state/result.md` no worktree com estas linhas e devolva só um resumo de até 8 linhas:
   `status: done|blocked`, `ticket`, `branch`, `commit`, `selo: PRONTO|NAO`, `revisao: pendente`, `arquivos:` (principais), `evidencias:` (PNGs), `decisoes:` (resumo de decisions.md), `risco:`, `nao testado:`, `pergunta:` (só se blocked).

## Bloqueio real
Decisão que o plano não cobre, credencial, ação irreversível, ou 5 rodadas do portão sem passar: escreva em `.claude/state/entrega.md` o que travou e o que já funciona, mande PushNotification de uma frase ("bloqueado: <motivo>"; modo ticket: só `result.md` + `SendMessage`) e pare. Não improvise nem afrouxe o portão.

## Entrega final (máx. 8 linhas)
Selo `PRONTO` (cole a saída do `run`), caminhos das evidências por papel e viewport, o que não foi testado, risco principal, próximo passo único (revisar a branch). Depois PushNotification: "feature pronta: <nome>" (fora do modo ticket).
