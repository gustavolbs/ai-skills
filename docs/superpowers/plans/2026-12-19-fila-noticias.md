# Notícia do dia: plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Todo dia às 07:00 a fila procura notícias de hoje por marca no Google News e, se o Claude achar uma forte, cria um post extra às 21:00 que passa pelas aprovações da fila.

**Architecture:** Um módulo novo `noticias.py` (só biblioteca padrão) busca o RSS, filtra por data e tira repetidas. `rotina.py noticias` chama o Claude com a lista, cria o item extra no registro e deixa o roteiro esperando o OK. O fluxo existente (enviar, ouvir, continuar, refaz, agenda) ganha as regras de notícia: envio na hora depois de ajuste ou atraso, prazos com descarte e horário que nunca muda.

**Tech Stack:** Python 3.10+ (stdlib: urllib, xml.etree, email.utils, unicodedata), pytest, `claude -p`, systemd user timer.

**Spec:** `docs/superpowers/specs/2026-12-19-fila-noticias-design.md` (complementa `docs/superpowers/specs/2026-12-19-fila-diaria-design.md`)

## Global Constraints

- Busca às 07:00, todo dia, para as duas marcas. Não roda depois de 08:30.
- Só itens com `pubDate` nas últimas 24h. O código decide a data, nunca o Claude.
- No máximo 1 notícia por marca por dia. Uma busca por marca por dia, com ou sem notícia. Notícia usada nunca volta, mesmo descartada.
- Post extra às 21:00, Reel de teste (`publico: False`), objetivo "Notícia". Civitasly: "Tela dividida" ou "Colagem, narrada" (o Claude escolhe). Urbanify: "Colagem, narrada".
- Sempre OK do roteiro e OK do vídeo. Notícia nunca sai solta e fica fora da autonomia e do equilíbrio da pauta semanal.
- Primeira mensagem nos horários fixos (roteiro 09:00, vídeo 14:00). Depois de ajuste, ou render pronto depois das 14:00, a peça vai assim que fica pronta, desde que antes do prazo.
- Prazos: OK do roteiro até 12:00, OK do vídeo até 20:00. Passou: descarta com aviso. Nunca vai para outro dia nem para o próximo horário livre; 21:00 passado ao agendar também descarta.
- RSS fora do ar ou Claude sem resultado válido: um aviso `[fila]`, nenhum post no dia, sem nova tentativa.
- Dia sem notícia forte: nenhuma mensagem no WhatsApp.
- Valem todas as regras da fila: carga > 12 espera, teto ElevenLabs, prefixo `[fila]`, nunca imprimir token, número ou corpo do bridge.
- Textos do repo em português; commits em inglês dos EUA, sem atribuição de IA.

## Review Focus

- Item do RSS sem `pubDate`, com data inválida ou mais velho que 24h: some antes do Claude. Teste na Task 1.
- A mesma notícia em dois veículos, ou o mesmo link no dia seguinte: não volta (link e título normalizado), e o Claude recebe as usadas da marca. Teste na Task 1 e na Task 2.
- Timer rodando de novo no mesmo dia, ou atrasado depois das 08:30: nenhuma segunda chamada ao Claude. Teste na Task 2.
- O Claude devolve um link fora da lista ou um modelo não permitido para a marca: item não é criado, aviso. Teste na Task 2.
- Render que termina depois do prazo: o item continua descartado, nada é enviado nem agendado. Teste na Task 3.

---

### Task 1: Busca e filtro (`noticias.py`)

**Files:**
- Create: `publicacao/fila/noticias.py`, `publicacao/fila/test_noticias.py`

**Interfaces:**
- Produces:
  - `url(termo: str) -> str`: `https://news.google.com/rss/search?q=<termo codificado>+when:1d&hl=pt-BR&gl=BR&ceid=BR:pt-419`
  - `chave(titulo: str) -> str`: minúsculas, sem acento, sem o sufixo ` - <fonte>` que o Google põe no título, só letras e dígitos separados por um espaço.
  - `le_rss(xml: str, termo: str) -> list[dict]`: itens `{"titulo", "fonte", "link", "data"}` (`data` ISO com fuso), ignorando item sem `pubDate` válido.
  - `busca(termos: list[str], agora: datetime, baixa=None) -> list[dict]`: `baixa(url) -> str` (padrão: `urllib.request` com timeout 20 s e User-Agent genérico). Junta os termos, mantém só `agora - 24h <= data <= agora`, tira repetidas por `link` e por `chave`, ordena da mais nova para a mais velha. Um termo que falha não derruba os outros; todos falharem levanta `RuntimeError("busca de notícias falhou")`.
  - `novas(itens: list[dict], eventos: list[dict], marca: str, prioridade: list[str], limite: int) -> list[dict]`: tira as já usadas (eventos `{"tipo": "noticia", "marca", "link", "chave"}` da marca, por link ou chave); itens com alguma palavra de `prioridade` no título vêm primeiro; corta em `limite`.
  - `usadas(eventos: list[dict], marca: str, n: int = 20) -> list[dict]`: as últimas `n` notícias usadas da marca (`titulo`, `fonte`, `link`, `data`).

- [ ] **Step 1: Testes que falham** em `test_noticias.py`, com XML de exemplo no próprio teste (sem rede):
  - `test_le_rss_ignora_sem_data`: item sem `pubDate` e item com `pubDate` "xx" somem.
  - `test_busca_so_ultimas_24h`: com `agora = 19/12/2026 07:00 -03:00`, item de 18/12 08:00 -03:00 entra, item de 18/12 06:00 -03:00 sai.
  - `test_busca_tira_repetidas`: mesmo link em dois termos e mesma `chave` com fontes diferentes viram 1 item.
  - `test_busca_termo_falho_nao_derruba` e `test_busca_todos_falham_levanta`.
  - `test_chave_tira_sufixo_e_acento`: `chave("Juros do financiamento caem - InfoMoney") == chave("Juros do Financiamento CAEM")`.
  - `test_novas_tira_usadas_e_prioriza`: evento `noticia` com o mesmo link tira o item; item com "Aracaju" no título vem primeiro; `limite=2` corta em 2.
  - `test_usadas_por_marca`: só da marca pedida, as mais recentes no fim, no máximo `n`.
- [ ] **Step 2:** `~/WORK/_ferramentas/voz-venv/bin/pytest publicacao/fila/test_noticias.py -q -p no:cacheprovider` → FAIL.
- [ ] **Step 3:** Implementar em `noticias.py` (datas do RSS com `email.utils.parsedate_to_datetime`).
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5:** Commit.

### Task 2: Comando `noticias`, item extra e autonomia

**Files:**
- Modify: `publicacao/fila/config.json` (bloco `noticias`), `publicacao/fila/registro.py`, `publicacao/fila/rotina.py`
- Create: `publicacao/fila/prompts/noticias.md`, `publicacao/fila/systemd/fila-noticias.{service,timer}`
- Modify: `publicacao/fila/prompts/produzir.md`, `publicacao/fila/prompts/ajustar.md`, `publicacao/fila/prompts/pauta.md`
- Test: `publicacao/fila/test_registro.py`, `publicacao/fila/test_rotina.py`

**Interfaces:**
- Consumes: Task 1 (`busca`, `novas`, `usadas`, `chave`); existentes `claude`, `_pacote`, `_le_fila`, `_falha`, `_aviso_geral`, `registro.novo_codigo`, `creditos_usados`.
- Produces:
  - `config.json` → `"noticias": {"busca": "07:00", "corte": "08:30", "hora_post": "21:00", "prazo_roteiro": "12:00", "prazo_video": "20:00", "limite": 30, "civitasly": {"modelos": ["Tela dividida", "Colagem, narrada"], "termos": [...], "prioridade": []}, "urbanify": {"modelos": ["Colagem, narrada"], "termos": [...], "prioridade": ["Aracaju", "Sergipe"]}}`. Os termos cobrem os temas da spec (seção "Temas por marca"), um tema por termo curto.
  - `claude(prompt, vars, timeout, ferramentas: str = FERRAMENTAS)`: novo parâmetro; `noticias` passa `FERRAMENTAS + " WebFetch"`.
  - `cmd_noticias(dia: date) -> None` e subcomando `rotina.py noticias [--dia AAAA-MM-DD]` (padrão: hoje).
  - Eventos novos: `{"tipo": "busca_noticias", "marca", "data", "resultado": "noticia"|"nenhuma"|"falha"}`; `{"tipo": "noticia", "marca", "codigo", "link", "chave", "titulo", "fonte", "data"}`; o `horario` do item extra leva `noticia: True`, `link`, `fonte`, `titulo`, `peca: "reel"`, `objetivo: "Notícia"`, `hora` = `hora_post`, `publico: False`.
  - Contrato do `fila.json` do prompt `noticias`: `{"etapa": "aguarda_roteiro", "modelo", "gasto", "resumo", "noticia": {"link", "titulo", "fonte"}}` ou `{"etapa": "sem_noticia"}` ou `{"etapa": "falha", "erro"}`.
  - `registro.par_solto`: itens com `noticia` ficam fora (nem contam para soltar, nem um ajuste neles zera o contador).

Regras de `cmd_noticias(dia)`, por marca:
1. `agora()` depois de `corte` no próprio `dia`: não faz nada (só retorna).
2. Já existe `busca_noticias` da marca para `dia`: não faz nada.
3. `busca` falhou: `busca_noticias` com `falha` e `_aviso_geral`. Lista `novas` vazia: `busca_noticias` com `nenhuma`, sem chamar o Claude e sem mensagem.
4. Senão: código novo, grava `candidatas.json` no pacote, chama `claude("noticias", {codigo, pacote, marca, data, candidatas, usadas, modelos, teto_ok}, 1800, ferramentas=...)` e lê `fila.json`.
5. `sem_noticia`: `busca_noticias` com `nenhuma`, nada mais. `aguarda_roteiro` com `noticia.link` presente em `candidatas` e `modelo` em `noticias.<marca>.modelos`: anota `horario` (item extra), `noticia`, `roteiro_pronto` (`precisa_ok: True`, `gasto`) e `busca_noticias` com `noticia`. Qualquer outra resposta ou erro: `busca_noticias` com `falha` e aviso. Nada levanta.

`prompts/noticias.md`: escolha uma notícia forte (muda dinheiro, regra, prazo ou risco do público da marca; fonte confiável; abrir o link e conferir) ou nenhuma; recuse assunto já coberto em `usadas`; siga a ficha da marca (`conteudo/gestao-de-conteudo/fichas/<marca>.md`, inclusive "Não dizer") e o objetivo "Notícia" de `objetivos.md`; escreva só `roteiro.md` no pacote pelo modo fila da `fabrica`, sem gerar voz, vídeo ou imagem; grave `fila.json`.

`produzir.md` e `ajustar.md`: uma linha cada — item com `noticia: true` usa o link, a fonte e o título dele e nunca é solto.

`pauta.md` (passo 3): uma linha — ignore os `horario` com `noticia: true` ao equilibrar modelos e objetivos.

`fila-noticias.service`/`.timer`: mesmo padrão de `fila-produzir`, `OnCalendar=*-*-* 07:00`, `Persistent=true`, `ExecStart=... rotina.py noticias`, `EnvironmentFile` obrigatório.

- [ ] **Step 1: Testes que falham** (claude, busca e whats sempre falsos):
  - `test_par_solto_ignora_noticia` (5 agendados de notícia não soltam o par; ajuste em notícia não zera o contador de 5 planejados).
  - `test_noticias_depois_do_corte_nao_roda` (agora 08:31 → nenhum evento, claude não chamado).
  - `test_noticias_segunda_rodada_nao_chama_claude`.
  - `test_noticias_sem_candidatas_nao_chama_claude_nem_avisa`.
  - `test_noticias_cria_item_extra` (eventos `horario` com `noticia: True`, 21:00, `publico: False`; `noticia`; `roteiro_pronto` com `precisa_ok`; `busca_noticias` com `noticia`).
  - `test_noticias_sem_noticia_so_registra_busca`.
  - `test_noticias_link_fora_da_lista_falha` e `test_noticias_modelo_proibido_falha` (Urbanify com "Tela dividida") → sem `horario`, com aviso.
  - `test_noticias_busca_falhou_avisa`.
  - `test_noticias_passa_webfetch`.
- [ ] **Step 2:** pytest (`publicacao/fila`) → FAIL nos novos.
- [ ] **Step 3:** Implementar; `systemd-analyze --user verify publicacao/fila/systemd/*` → rc 0.
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5:** Commit.

### Task 3: Envio na hora, prazos e descarte

**Files:**
- Modify: `publicacao/fila/registro.py`, `publicacao/fila/rotina.py`, `publicacao/fila/README.md`
- Test: `publicacao/fila/test_registro.py`, `publicacao/fila/test_rotina.py`

**Interfaces:**
- Consumes: Task 2 (item extra com `noticia: True`, bloco `noticias` do config).
- Produces:
  - Evento `{"tipo": "descartado", "codigo", "motivo"}`; em `registro.situacao`, etapa `descartado` é final: eventos posteriores do código não mudam a etapa. `descartado` entra em `MUDA_ESTADO`.
  - `_envia_item(cod: str, it: dict, etapa: str, eventos: list[dict]) -> None`: o corpo por item de `cmd_enviar`, extraído sem mudar o comportamento dos posts planejados.
  - `_noticias_prontas() -> None`: item de notícia em `aguarda_roteiro` (ou `aguarda_video`) ainda não enviado nessa etapa, com `agora()` entre 09:00 (14:00 para vídeo) e o prazo do dia: envia já.
  - `_descarta_vencidas() -> None`: item de notícia sem OK do roteiro depois de `prazo_roteiro`, ou não agendado depois de `prazo_video`, ou de um dia anterior e não agendado: anota `descartado` e manda `[fila] C12 notícia descartada: <motivo>`.
  - `cmd_ouvir` começa com `_descarta_vencidas()`, `_retoma_esperas()` e `_noticias_prontas()`, nessa ordem. Resposta a item descartado: `_avisa(cod, msg, "descartada")`.
  - `agenda`: item de notícia nunca vai para `proximo_livre`; se 21:00 do dia já passou, anota `descartado` em vez de agendar.
  - `_executa`: se o item virou `descartado` enquanto o Claude rodava, não anota nada e não agenda.

- [ ] **Step 1: Testes que falham:**
  - `test_situacao_descartado_e_final` (um `video_pronto` depois de `descartado` não muda a etapa).
  - `test_noticia_ajuste_reenvia_na_hora` (roteiro refeito às 10:30, `cmd_ouvir` envia sem esperar o dia seguinte).
  - `test_noticia_video_atrasado_vai_na_hora` (vídeo pronto às 15:10 é enviado no `ouvir` das 15:10).
  - `test_noticia_nao_envia_antes_da_janela` (vídeo pronto às 11:00 só sai às 14:00).
  - `test_noticia_sem_ok_roteiro_ate_12_descarta` e `test_noticia_sem_agendar_ate_20_descarta` (evento `descartado` e aviso).
  - `test_render_depois_do_prazo_fica_descartado` (o `_executa` termina depois do descarte: nada enviado, nada agendado).
  - `test_agenda_noticia_depois_das_21_descarta` (sem `proximo_livre`, sem `rascunho.main`).
  - `test_resposta_a_descartada`.
  - `test_planejado_continua_igual` (post planejado: roteiro pronto às 10:30 espera o envio das 09:00 do dia seguinte, como antes).
- [ ] **Step 2:** pytest → FAIL nos novos.
- [ ] **Step 3:** Implementar; README ganha a seção "Notícia do dia" (o que acontece a cada horário, como editar os termos no `config.json`, prazos e descarte, como pausar só `fila-noticias.timer`).
- [ ] **Step 4:** pytest (`publicacao/fila publicacao/test_rascunho.py`) → PASS.
- [ ] **Step 5:** Commit.
