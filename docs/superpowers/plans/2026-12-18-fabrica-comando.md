# Comando "faz um vídeo pra <marca>": plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** o Gustavo diz "faz um vídeo pra <marca> [sobre X]" e recebe, depois de aprovar roteiro e vídeo, um rascunho no Postiz (Instagram e TikTok da marca).

**Architecture:** skill nova `conteudo/fabrica/` em prosa, que encadeia `gestao-de-conteudo` (roteiro), `video/voz`, a skill do modelo escolhido, `video/legenda`, `publicacao/PACOTE.md` e um script novo `publicacao/rascunho.py`. O script é o único código: lê um pacote e cria o rascunho pela API pública do Postiz.

**Tech Stack:** Python 3.12 só com biblioteca padrão (`urllib`, `json`, `uuid` para multipart). Testes com `pytest` do venv `~/WORK/_ferramentas/voz-venv`.

**Spec:** `docs/superpowers/specs/2026-12-18-fabrica-comando-design.md`

## Global Constraints

- Postiz: base `https://postiz.linearcraft.dev/api/public/v1` (sobrescrita por `POSTIZ_URL`). Header `Authorization: <chave>`, sem "Bearer".
- Endpoints: `GET /integrations`, `POST /upload` (multipart, campo `file`, devolve `id` e `path`), `POST /posts` com `"type": "draft"`.
- Chave: variável `POSTIZ_API_KEY` lida de `~/postiz/api.env` (chmod 600, fora do repo). Nunca imprimir, gravar em log nem no repo.
- Só `"type": "draft"`. O script não tem modo `schedule` nem `now`.
- Legenda: Instagram até 2.200 caracteres; TikTok até 150 (`legenda-tiktok.txt`).
- Instagram `settings.__type`: `instagram-standalone`; Reel de teste com `is_trial_reel: true` só com `--teste`.
- TikTok em sandbox: post sai `SELF_ONLY` até a auditoria. O script não tenta mudar isso.
- Menu de vídeo: só modelos com exemplo aprovado pelo Gustavo.
- Aprovações do Gustavo: roteiro e vídeo final. Nada de voz ou render antes do roteiro aprovado.
- Textos do repo em português; commit em inglês dos EUA, sem atribuição de IA.

## Review Focus

- Chave ausente ou arquivo `api.env` sem a variável: erro claro com o caminho, nada enviado. Teste em Task 1.
- Marca sem conta TikTok conectada (ou nome errado em `contas.json`): o script cria o rascunho só onde achou conta e avisa qual faltou. Teste em Task 1.
- `legenda-tiktok.txt` ausente ou com mais de 150 caracteres: para antes de enviar qualquer coisa. Teste em Task 1.
- Erro da API no upload (401, 413, rede): para, não cria post pela metade, mostra status e corpo sem a chave. Teste em Task 1.
- Pedido sem tema e sem dados ("faz um vídeo pra Civitasly"): a skill não pergunta o tema; segue `pauta.md`. Checado no ensaio da Task 3.

---

### Task 1: `publicacao/rascunho.py` (modelo: Sonnet)

**Files:**
- Create: `publicacao/rascunho.py`, `publicacao/contas.json`, `publicacao/test_rascunho.py`
- Modify: `publicacao/PACOTE.md` (passo 3 ganha `legenda-tiktok.txt`; novo passo 7 "rascunho no Postiz" com o comando)

**Interfaces:**
- Produces: CLI `python publicacao/rascunho.py <pasta-do-pacote> --marca <civitasly|urbanify> [--teste] [--quando AAAA-MM-DDTHH:MM-03:00]`. Sai 0 e imprime uma linha por rede: `instagram: rascunho <id>` ou `tiktok: sem conta`.
- Produces: `publicacao/contas.json` = `{"civitasly": {"instagram": "civitasly", "tiktok": "<nome no Postiz>"}, "urbanify": {...}}`. O valor casa com o campo `name` ou `profile` de `GET /integrations`. Preencha os nomes consultando a API uma vez (ou peça à sessão Postiz).
- Funções testáveis: `le_pacote(pasta: Path) -> dict` (acha `reel/*.mp4` ou `carrossel/s*.png`, legendas, alt); `monta_post(pacote: dict, contas: dict, media: list[dict], teste: bool, quando: str) -> dict`; `le_chave(env: Path) -> str`.

- [ ] **Step 1: testes que falham** em `publicacao/test_rascunho.py`, com HTTP falso (monkeypatch de `urllib.request.urlopen`):
  - `test_le_pacote_reel`: pacote de exemplo em `tmp_path` com `reel/x.mp4`, `legenda-reel.txt`, `legenda-tiktok.txt` devolve `tipo == "reel"` e as duas legendas.
  - `test_tiktok_legenda_longa_para`: `legenda-tiktok.txt` com 151 caracteres levanta `SystemExit` e nenhuma chamada HTTP acontece.
  - `test_monta_post_draft`: `monta_post(...)["type"] == "draft"`; post do Instagram tem `settings == {"__type": "instagram-standalone", "post_type": "post", "is_trial_reel": False}`.
  - `test_teste_liga_trial`: com `teste=True`, `is_trial_reel is True`.
  - `test_chave_ausente`: `le_chave` em arquivo sem `POSTIZ_API_KEY` levanta `SystemExit` com o caminho na mensagem.
  - `test_upload_401_nao_cria_post`: upload devolve 401; nenhum `POST /posts`; a saída não contém a chave.
  - `test_sem_tiktok`: `/integrations` sem a conta TikTok da marca cria só o do Instagram e imprime `tiktok: sem conta`.
- [ ] **Step 2:** `~/WORK/_ferramentas/voz-venv/bin/pytest publicacao/test_rascunho.py -q` falha (módulo não existe).
- [ ] **Step 3:** implemente `rascunho.py`. Carrossel: um item `image` por slide, com `alt` de `alt-carrossel.txt`. TikTok de carrossel fica fora nesta versão: imprima `tiktok: carrossel não suportado`. Confira os campos de `settings` do TikTok na doc do Postiz (Context7 `/gitroomhq/postiz-docs`, `public-api/providers/tiktok`) e use `privacy_level: "SELF_ONLY"`.
- [ ] **Step 4:** testes passam.
- [ ] **Step 5:** atualize `PACOTE.md`.
- [ ] **Step 6:** commit `Add Postiz draft script for factory packages`.

### Task 2: `conteudo/fabrica/SKILL.md` (modelo: Sonnet, revisão de texto pelo Opus da sessão)

**Files:**
- Create: `conteudo/fabrica/SKILL.md`
- Modify: `README.md` (linha na tabela de skills e `ln -s` no bloco de instalação)

**Interfaces:**
- Consumes: CLI da Task 1; `conteudo/gestao-de-conteudo/` (`SKILL.md`, `pauta.md`, `objetivos.md`, `revisor.md`, `fichas/`); `video/voz/voz.py`; skills de modelo em `video/*/SKILL.md`; `video/legenda/SKILL.md`; skill `ig-caption`; `publicacao/PACOTE.md`.

- [ ] **Step 1:** levante o menu. Para cada `video/*/SKILL.md`, registre o modelo só se o arquivo citar exemplo aprovado pelo Gustavo (ex.: Tipográfico/Colagem, Colagem animada, Viagem, Chapado, Tela dividida, Low-poly). Para cada um: nome, skill, duração, bom para, marca do exemplo.
- [ ] **Step 2:** escreva a SKILL.md, com frontmatter que dispara em "faz um vídeo pra", "cria um reel pra", "vídeo para o Civitasly/Urbanify". Seções, nesta ordem:
  1. **Entender o pedido:** marca, tema, dados dados pelo Gustavo, tipo, objetivo, público.
  2. **Perguntar só o que falta,** com AskUserQuestion, numa rodada: tipo (menu do Step 1, recomendado primeiro), objetivo (`objetivos.md`), público só na Urbanify (morador, prefeitura, revendedor). Nunca pergunte o tema.
  3. **Base:** com dados no pedido, eles são a fonte; complete com busca só para checar fatos. Sem dados, siga `pauta.md` (nicho e notícias da data atual).
  4. **Roteiro:** `gestao-de-conteudo` + `revisor.md`. Depois a **checagem de claims**: cada frase contra o "Não dizer" da ficha; liste as dúvidas.
  5. **Aprovação 1:** mostre roteiro, notas do revisor e dúvidas de claims. Pare até o sim.
  6. **Produção:** `voz.py` com o perfil da marca, depois a skill do modelo, depois `video/legenda`.
  7. **Aprovação 2:** mande o vídeo (SendUserFile). Pare até o sim. Ajuste pedido volta ao passo que muda.
  8. **Pacote e rascunho:** `PACOTE.md` (legendas IG e TikTok pela `ig-caption`), depois `rascunho.py`. Civitasly usa `--teste` quando o pedido for Reel de teste.
  9. **Entrega:** uma linha por rede com o id do rascunho e o horário sugerido. Nada é agendado.
- [ ] **Step 3:** confira cada caminho citado com `ls`. Todos existem.
- [ ] **Step 4:** README atualizado.
- [ ] **Step 5:** commit `Add fabrica skill: one request to a Postiz draft`.

### Task 3: ensaio de ponta a ponta (modelo: Opus, sessão principal, com o Gustavo)

- [ ] **Step 1:** chave do Postiz em `~/postiz/api.env`. Se faltar, peça ao Gustavo (Settings > Developers > Public API) e registre `pm.sh fact open rotate-postiz-api "aguardando em ~/postiz/api.env"`.
- [ ] **Step 2:** rode a skill com "faz um vídeo pra Urbanify sobre revendedor tirar renda extra com o Urbanify". Passa se perguntar tipo e objetivo, e não perguntar o público (o pedido já diz revendedor) nem o tema.
- [ ] **Step 3:** aprovação 1 e 2 com o Gustavo. A voz gasta créditos da ElevenLabs: só depois do roteiro aprovado.
- [ ] **Step 4:** rascunho criado. Confira no Postiz (`GET /posts` ou a tela) que existe no Instagram e no TikTok da Urbanify, como rascunho.
- [ ] **Step 5:** rode também "faz um vídeo pra Civitasly" sem tema até o roteiro (sem produzir). Passa se a skill seguir o `pauta.md` sem perguntar o tema.
- [ ] **Step 6:** anote na SKILL.md o que o ensaio mostrou. Commit `fabrica: lessons from first end-to-end run`.

### Revisão final (modelo: Opus, subagent novo)

Recebe este plano, o design e o diff das Tasks 1 e 2. Tenta quebrar: chave vazando, rascunho virando agendado, pergunta de tema, pedido com dados ignorados.
