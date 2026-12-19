# Fila diária de posts: plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** uma rotina no WSL monta a pauta da semana, produz os posts de cada dia com a `fabrica`, pede pelo WhatsApp só as aprovações necessárias e agenda no Postiz.

**Architecture:** pacote Python `publicacao/fila/` com quatro comandos (`pauta`, `produzir`, `enviar`, `ouvir`) disparados por timers do systemd do usuário. O estado inteiro vive num registro append-only (`registro.jsonl`). Passos criativos (pauta, roteiro, render, ajuste) rodam em `claude -p` com prompts versionados; escuta, contador de autonomia, WhatsApp e agendamento são Python testado.

**Tech Stack:** Python 3.12, só biblioteca padrão (`urllib`, `sqlite3`, `subprocess`). Testes com `pytest` do venv `~/WORK/_ferramentas/voz-venv`. WhatsApp pelo bridge local (REST `http://localhost:8080/api/send` e SQLite `messages.db` só leitura). Postiz pela API pública via `publicacao/rascunho.py`.

**Spec:** `docs/superpowers/specs/2026-12-19-fila-diaria-design.md`

## Global Constraints

- Cadência: Civitasly 2 Reels por dia e 1 carrossel por semana; Urbanify 3 posts por semana.
- Todo Reel sai como teste (`is_trial_reel: true`), salvo pedido explícito do Gustavo (`publico: true` no horário).
- TikTok segue `SELF_ONLY`. O código não muda isso.
- Conteúdo: só `conteudo/fabrica` e os modelos do menu dela. Nunca `civitasly-reels` nem skills antigas da Civitasly.
- Aprovação do roteiro: só quando há geração paga nova (ElevenLabs sem frase suficiente no `video/voz/BANCO.md`, ou qualquer HeyGen). Aprovação do vídeo final: sempre, até o par ficar solto.
- Autonomia: por par `modelo + objetivo`; 5 posts seguidos agendados sem ajuste soltam o par; um ajuste prende de novo.
- Teto ElevenLabs: 30000 créditos no período da assinatura. Bateu o teto: não gera voz, avisa.
- Sem OK (ou par solto), nada é agendado. Agendar no Postiz é publicar.
- WhatsApp: o bridge é o número do próprio Gustavo. Pedidos vão para o chat dele consigo mesmo, sem push, nos horários fixos 09:00 (roteiros e resumo) e 14:00 (vídeos). Toda mensagem da rotina começa com `[fila]`.
- Resposta do Gustavo: `<código> ok` ou `<código> <ajuste>`. Código: `C<n>` para Civitasly, `U<n>` para Urbanify.
- Número do Gustavo e token do bridge ficam fora do repo (`~/.config/fila/whatsapp.json`, `~/assistente/whatsapp-mcp/whatsapp-bridge/store/.bridge-token`). Nunca imprimir nem registrar valores.
- Carga: antes de render, `os.getloadavg()[0] > 12` faz o item esperar a próxima rodada.
- Textos do repo em português; commits em inglês dos EUA, sem atribuição de IA.

## Review Focus

- Mensagem do Gustavo com código inexistente ou já agendado: responde `[fila] C99 não existe` (ou `já agendado`) e não muda nada. Teste em Task 3.
- A mesma mensagem lida duas vezes (timer roda de novo antes de gravar): processa uma vez só, pelo `msg` id no registro. Teste em Task 3.
- OK do vídeo depois que o horário passou: agenda no próximo horário livre da marca, nunca no passado. Teste em Task 4.
- Mensagem da própria rotina (`[fila] ...`) no mesmo chat: nunca vira resposta. Teste em Task 2.
- `claude -p` que termina sem gravar `fila.json` ou com JSON inválido: item vira `falhou` com o erro, aviso no WhatsApp, sem nova tentativa automática. Teste em Task 4.

---

## Arquivos

| Arquivo | Papel |
|---|---|
| `publicacao/fila/config.json` | cadência, horários de post por marca, horários de envio, teto, autonomia, menu de modelos e objetivos |
| `publicacao/fila/registro.py` | grava e lê `registro.jsonl`; deriva situação de cada item, código novo e par solto |
| `publicacao/fila/whats.py` | envia texto e arquivo pelo bridge; lê respostas do Gustavo |
| `publicacao/fila/pauta.py` | horários vazios da semana; valida a pauta preenchida; próximo horário livre |
| `publicacao/fila/rotina.py` | CLI `pauta`, `produzir`, `enviar`, `ouvir`; chama `claude -p`; agenda |
| `publicacao/fila/prompts/{pauta,produzir,ajustar}.md` | instruções para o `claude -p` |
| `publicacao/fila/systemd/fila-*.{service,timer}` | timers |
| `publicacao/fila/README.md` | como funciona, instalar, pausar |
| `publicacao/fila/test_*.py` | testes |
| `publicacao/rascunho.py` (+ teste) | Reel teste por padrão, `--publico`, `--agendar` |
| `conteudo/fabrica/SKILL.md`, `publicacao/PACOTE.md`, `publicacao/POSTIZ.md` | docs atualizadas |

`registro.jsonl` e `~/.config/fila/` ficam fora do git (`publicacao/fila/.gitignore` com `registro.jsonl`).

---

### Task 1: Prova do bridge e do `claude -p` sem tela (spike, sem código de produção)

**Files:**
- Create: `~/.config/fila/whatsapp.json` (chmod 600) com `{"destino": "<jid do device>"}`, lido de `whatsmeow_device.jid` sem imprimir
- Create: `publicacao/fila/README.md` (seção "Prova de 19/12" com o resultado)

- [ ] **Step 1:** Gravar `~/.config/fila/whatsapp.json` com o JID do device (parte antes de `:` + `@s.whatsapp.net`), sem imprimir.
- [ ] **Step 2:** Enviar `[fila] teste de envio` pelo REST `POST /api/send` com o token do bridge. Esperado: HTTP 200 e a mensagem aparece no chat "Você".
- [ ] **Step 3:** Pedir ao Gustavo para responder `C0 ok` no chat. Ler `messages.db` (somente leitura) filtrando `chat_jid = destino`. Anotar no README o formato real de `timestamp` e se o `chat_jid` do self-chat é o JID do telefone ou um `@lid`.
- [ ] **Step 4:** Rodar por `systemd-run --user --wait` o comando `CLAUDE_CONFIG_DIR=$HOME/.claude_personal_home $HOME/.local/bin/claude -p "escreva OK em /tmp/claude-1000/fila-prova.txt" --allowedTools "Write"`. Esperado: arquivo criado. Anotar no README a linha exata que funcionou.
- [ ] **Step 5:** Commit do README.

Se o Step 3 mostrar que o self-chat não aparece em `messages.db`, pare e avise: o desenho de escuta muda.

### Task 2: Registro e WhatsApp

**Files:**
- Create: `publicacao/fila/registro.py`, `publicacao/fila/whats.py`, `publicacao/fila/config.json`, `publicacao/fila/.gitignore`
- Test: `publicacao/fila/test_registro.py`, `publicacao/fila/test_whats.py`

**Interfaces:**
- Produces:
  - `registro.anota(evento: dict, arq: Path = REGISTRO) -> dict` (acrescenta `ts` ISO -03:00 e grava uma linha)
  - `registro.le(arq: Path = REGISTRO) -> list[dict]`
  - `registro.situacao(eventos: list[dict]) -> dict[str, dict]`: por código, os campos do evento `horario` mais `etapa` ∈ {`planejado`, `aguarda_roteiro`, `produzindo`, `aguarda_video`, `agendado`, `falhou`}, `ajustes: int`, `enviado: set[str]`, `pacote: str | None`
  - `registro.novo_codigo(eventos, marca: str) -> str` (`C`/`U` + próximo inteiro)
  - `registro.par_solto(eventos, modelo: str, objetivo: str, n: int = 5) -> bool`
  - `registro.ja_lida(eventos, msg_id: str) -> bool`
  - `whats.envia(texto: str, arquivo: Path | None = None) -> None` (prefixa `[fila] `; erro HTTP levanta `RuntimeError` sem token na mensagem)
  - `whats.respostas(eventos: list[dict]) -> list[dict]` com `{"msg","ts","codigo","texto"}`, só mensagens do destino, `is_from_me = 1`, sem prefixo `[fila]`, casando `^\s*([CU]\d+)\s+(.+)$` (código em maiúsculas), e não lidas segundo `ja_lida`
  - `whats.eh_ok(texto: str) -> bool`: verdadeiro só para `ok`, `aprovo`, `aprovado`, `pode`, `sim`, `👍` (sem caixa, sem pontuação final)
- Eventos (campo `tipo`): `horario`, `roteiro_pronto`, `video_pronto`, `enviado`, `ok`, `ajuste`, `produzindo`, `agendado`, `falha`, `aviso`. Todo evento de resposta leva `msg`.

- [ ] **Step 1: Testes que falham**

```python
def test_par_solto_cinco_limpos(): ...      # 5 agendados sem ajuste -> True
def test_par_solto_quatro(): ...            # 4 -> False
def test_ajuste_prende_de_novo(): ...       # 5 limpos, depois 1 com ajuste agendado -> False
def test_ajuste_antigo_nao_conta(): ...     # 1 com ajuste, depois 5 limpos -> True
def test_outro_par_nao_conta(): ...         # 5 limpos de (Viagem, venda) -> (Chapado, venda) False
def test_situacao_segue_eventos(): ...      # horario -> roteiro_pronto(precisa_ok) -> etapa aguarda_roteiro; ok roteiro -> produzindo; video_pronto -> aguarda_video; agendado -> agendado
def test_novo_codigo_por_marca(): ...       # C1,C2,U1 -> C3 e U2
def test_respostas_ignora_prefixo_fila(tmp_path): ...  # sqlite fake com "[fila] C1 ok" e "C1 ok" -> só a segunda
def test_respostas_ignora_lida(tmp_path): ...          # msg id já em evento ok -> fora
def test_eh_ok(): assert eh_ok("OK!") and eh_ok("👍") and not eh_ok("ok mas troca o gancho")
def test_envia_sem_token_na_excecao(monkeypatch): ...  # HTTP 500 -> RuntimeError sem o token
```

- [ ] **Step 2:** `~/WORK/_ferramentas/voz-venv/bin/pytest publicacao/fila -q` → FAIL (módulos não existem).
- [ ] **Step 3:** Implementar `registro.py`, `whats.py` e `config.json` com: `"posts": {"civitasly": {"reel": ["12:00", "19:00"], "carrossel": {"dia": "qua", "hora": "18:00"}}, "urbanify": {"dias": ["seg", "qua", "sex"], "hora": "18:00"}}`, `"envio": ["09:00", "14:00"]`, `"teto_elevenlabs": 30000`, `"autonomia": 5`, `"modelos"` (nomes da tabela "Menu de modelos aprovados" da `fabrica`), `"objetivos"` (de `conteudo/gestao-de-conteudo/objetivos.md`). Caminhos do bridge pelas mesmas variáveis do MCP (`WHATSAPP_DB_PATH`, `WHATSAPP_API_URL`).
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5:** Commit.

### Task 3: Pauta e escuta

**Files:**
- Create: `publicacao/fila/pauta.py`, `publicacao/fila/rotina.py` (comandos `pauta` e `ouvir`), `publicacao/fila/prompts/pauta.md`, `publicacao/fila/prompts/ajustar.md`
- Test: `publicacao/fila/test_pauta.py`, `publicacao/fila/test_rotina.py`

**Interfaces:**
- Consumes: Task 2.
- Produces:
  - `pauta.horarios(config: dict, segunda: date) -> list[dict]` com `{"marca","peca","data","hora"}` para seg–dom
  - `pauta.valida(itens: list[dict], config: dict) -> list[str]` (erros; vazio = ok): cada item com `modelo` do menu, `objetivo` da lista, `tema` não vazio; mesma quantidade e mesmos horários de `horarios()`
  - `pauta.proximo_livre(config, eventos, marca: str, peca: str, agora: datetime) -> tuple[str, str]` (data, hora) depois de `agora`, sem item agendado nesse horário
  - `rotina.claude(prompt: str, vars: dict, timeout: int) -> None`: lê `prompts/<prompt>.md`, troca `{chave}` por valores, roda `claude -p` com a linha provada na Task 1
  - `rotina.cmd_pauta(segunda: date) -> None`: horários vazios em `publicacao/fila/semanas/<segunda>.json`, `claude("pauta", ...)` preenche, `valida`, anota um `horario` por item com `novo_codigo`, envia resumo da semana
  - `rotina.cmd_ouvir() -> None`: para cada resposta: código desconhecido ou `agendado` → aviso e evento com `msg`; `ok` na etapa `aguarda_roteiro` → `ok` e `continuar(codigo)`; `ok` em `aguarda_video` → `agenda(codigo)` (Task 4); outro texto → `ajuste` e `claude("ajustar", ...)`
- `prompts/pauta.md`: usar `gestao-de-conteudo` (pauta, fichas, objetivos) e o menu da `fabrica`; equilibrar modelos e objetivos pelos `horario` das 4 semanas anteriores; não usar `civitasly-reels`.
- `prompts/ajustar.md`: refazer a etapa com o ajuste; gravar o ajuste como regra na ficha da marca (`conteudo/gestao-de-conteudo/fichas/<marca>.md`); gravar `fila.json` como em Task 4.

- [ ] **Step 1: Testes que falham**

```python
def test_horarios_semana(): ...   # 14 Reels Civitasly + 1 carrossel qua 18:00 + Urbanify seg/qua/sex 18:00 = 18 itens
def test_valida_modelo_fora_do_menu(): ...  # "civitasly-reels" -> erro
def test_valida_horario_faltando(): ...
def test_proximo_livre_pula_ocupado_e_passado(): ...
def test_ouvir_codigo_inexistente_avisa_sem_mudar(tmp_path, fake_whats): ...
def test_ouvir_mesma_msg_uma_vez(tmp_path, fake_whats): ...  # cmd_ouvir duas vezes -> um evento ok
def test_ouvir_ajuste_chama_claude(tmp_path, fake_whats, fake_claude): ...
```

- [ ] **Step 2:** pytest → FAIL.
- [ ] **Step 3:** Implementar. `fake_whats` e `fake_claude` são fixtures que trocam `whats.envia`, `whats.respostas` e `rotina.claude`.
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5:** Commit.

### Task 4: Produção, envio e agendamento

**Files:**
- Modify: `publicacao/rascunho.py`, `publicacao/test_rascunho.py`
- Modify: `publicacao/fila/rotina.py` (comandos `produzir`, `enviar`; funções `continuar`, `agenda`)
- Create: `publicacao/fila/prompts/produzir.md`
- Modify: `conteudo/fabrica/SKILL.md` (seção "Modo fila"), `publicacao/PACOTE.md`, `publicacao/POSTIZ.md`
- Test: `publicacao/fila/test_rotina.py`

**Interfaces:**
- `rascunho.py`: Reel sai teste por padrão; `--publico` desliga; `--teste` some. `--agendar` troca `"type": "draft"` por `"schedule"`. `monta_post(..., teste: bool, quando: str, ia: bool = True, tipo: str = "draft")`.
- Contrato `fila.json` (o `claude -p` grava na pasta do pacote): `{"etapa": "aguarda_roteiro" | "aguarda_video" | "falha", "gasto": str, "resumo": str, "erro": str | null}`. Em `aguarda_roteiro`, o roteiro está em `roteiro.md`; em `aguarda_video`, o pacote segue `publicacao/PACOTE.md`.
- `rotina.creditos_usados() -> int`: `GET https://api.elevenlabs.io/v1/user/subscription`, campo `character_count`, chave por `voz_elevenlabs.chave()`.
- `rotina.cmd_produzir(dia: date) -> None`: para cada item `planejado` do dia: carga alta → para a rodada; anota `produzindo`; `claude("produzir", {codigo, pacote, etapa: "roteiro", solto, teto_ok})`; lê `fila.json` e anota `roteiro_pronto` (com `precisa_ok`), `video_pronto` ou `falha`. Item solto em `aguarda_video` → `agenda`.
- `rotina.continuar(codigo) -> None`: mesmo fluxo com `etapa: "render"`.
- `rotina.cmd_enviar(hora: str) -> None`: 09:00 → roteiros pendentes não enviados e resumo dos agendados de hoje e amanhã; 14:00 → vídeos pendentes (arquivo + legenda). Formato da linha: `C12 · Civitasly · Reel teste · sex 20/12 12:00 · Viagem/venda`, depois `Responda: C12 ok | C12 <ajuste>`.
- `rotina.agenda(codigo) -> None`: horário do item, ou `proximo_livre` se já passou; chama `rascunho.main([pacote, "--marca", m, "--peca", p, "--agendar", "--quando", iso] + (["--publico"] if publico else []))`; anota `agendado` com os ids de `postiz.json`.
- `prompts/produzir.md`: rodar a `fabrica` em modo fila na etapa pedida; sem perguntas no chat; banco de voz antes de gerar; geração paga e item não solto → parar em `aguarda_roteiro` com o gasto previsto; `teto_ok` falso e voz nova necessária → `falha` com erro `teto`; nunca chamar `rascunho.py`.

- [ ] **Step 1: Testes que falham**

```python
def test_reel_teste_por_padrao(tmp_path): ...        # rascunho sem flag -> is_trial_reel True
def test_publico_desliga_trial(tmp_path): ...
def test_agendar_usa_schedule(tmp_path): ...         # payload "type" == "schedule"
def test_produzir_sem_fila_json_vira_falha(tmp_path, fake_whats, fake_claude): ...
def test_produzir_json_invalido_vira_falha(tmp_path, fake_whats, fake_claude): ...
def test_produzir_carga_alta_nao_roda(tmp_path, monkeypatch, fake_claude): ...
def test_solto_agenda_sem_pedir(tmp_path, fake_whats, fake_claude, fake_rascunho): ...
def test_agenda_horario_passado_vai_para_proximo_livre(tmp_path, fake_rascunho): ...
def test_enviar_nao_reenvia(tmp_path, fake_whats): ...
```

- [ ] **Step 2:** pytest (fila e `publicacao/test_rascunho.py`) → FAIL nos novos; os antigos de `--teste` ajustados para o novo padrão.
- [ ] **Step 3:** Implementar; atualizar a doc: `fabrica` ganha "Modo fila" (aprovações pela fila, sem perguntas, nunca agenda); `PACOTE.md` e `POSTIZ.md` trocam `--teste` por `--publico` e citam `--agendar`.
- [ ] **Step 4:** pytest → PASS.
- [ ] **Step 5:** Commit.

### Task 5: Timers, instalação e primeiro dia real

**Files:**
- Create: `publicacao/fila/systemd/fila-pauta.{service,timer}` (domingo 20:00), `fila-produzir.{service,timer}` (todo dia 05:00, produz o dia seguinte), `fila-enviar.{service,timer}` (09:00 e 14:00), `fila-ouvir.{service,timer}` (a cada 5 min). Serviços `Type=oneshot`, `Environment=CLAUDE_CONFIG_DIR=%h/.claude_personal_home`, `WorkingDirectory=%h/WORK/ai-skills`.
- Modify: `publicacao/fila/README.md` (instalar, pausar com `systemctl --user stop fila-*.timer`, ler o registro)

- [ ] **Step 1:** `systemd-analyze --user verify publicacao/fila/systemd/*` → sem erros.
- [ ] **Step 2:** Pedir o OK do Gustavo para instalar os timers (configuração persistente e `claude -p` com ferramentas liberadas). Com o OK: copiar para `~/.config/systemd/user/`, `systemctl --user daemon-reload`, `enable --now` dos 4 timers.
- [ ] **Step 3:** Rodar à mão `rotina.py pauta` para a semana de 21/12 e `rotina.py produzir` para o primeiro dia. Esperado: resumo e pedidos no chat "Você"; eventos no registro.
- [ ] **Step 4:** Gustavo aprova 1 item ponta a ponta. Esperado: post agendado no Postiz como Reel de teste, visível no calendário.
- [ ] **Step 5:** Commit, log no ledger, handoff.
