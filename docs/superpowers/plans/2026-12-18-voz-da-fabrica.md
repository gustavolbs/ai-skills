# Etapa de voz da fábrica: plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** um comando que recebe um roteiro aprovado e devolve a narração escolhida pelos portões (texto, alinhamento, pico), com os tempos por palavra e um relatório.

**Architecture:** duas peças. `video/transcricao/` (extraída do low-poly) ouve o áudio e alinha com o texto. `video/voz/` gera versões pela API do ElevenLabs, roda os portões (texto, tom, ritmo, áudio) e escolhe. Os limites dos portões vêm da calibração com os vereditos do Gustavo.

**Tech Stack:** Python 3.12 no WSL; venv `~/WORK/_ferramentas/voz-venv` (já criado) com `faster-whisper numpy librosa soundfile scipy pytest`; modelo Whisper `large-v3-turbo` no cache do Hugging Face; ElevenLabs API (`eleven_v4`, forced alignment).

**Spec:** `docs/superpowers/specs/2026-12-18-voz-da-fabrica-design.md`

## Global Constraints

- Voz `CstacWqMhJQlnfLPxRG4`, modelo `eleven_v4`, `stability` 0.5, `similarity_boost` 0.75, `style` 0, `use_speaker_boost` true, `language_code` "pt". Sem `speed` até o passo 0 dizer o contrário.
- Texto do roteiro vai puro: sem tags, pausas ou `<break>`. Roteiro inteiro por versão.
- Teto: 3 versões por roteiro. Para na primeira que passar. Nenhuma passou: para e entrega relatório.
- Cache por sha256 de texto + perfil + semente. Mesma entrada nunca paga duas vezes.
- Chave: `ELEVENLABS_API_KEY` lida de `ELEVENLABS_ENV_FILE`. Nunca imprimir, gravar em log ou no repo.
- Testes: `pytest` com no máximo metade dos núcleos (`-n` não usado; rodar serial).
- Volume final: -16 LUFS (`ffmpeg loudnorm`).

## Review Focus

- Roteiro com número, sigla ou nome de produto ("Civitasly", "R$ 97"): o portão de texto não pode reprovar a pronúncia certa. Teste em `confere` com o mapa de pronúncias e `NUM`.
- Pergunta aberta ("Há quanto tempo...?") classificada como sim ou não: reprovaria leitura certa. Teste em `tipo_frase`.
- Frase de uma palavra ou última palavra curta demais para medir tom: o portão de tom não pode quebrar; devolve "sem medida" e não reprova. Teste em `tom_fim`.
- Erro da API (401, 429, rede): não conta como versão gasta e não grava no cache. Teste em `gera`.
- Roteiro sem linhas `>`: erro claro, nada gerado. Teste em `le_fala`.

---

### Task 1: Passo 0, teste cego API x site (feito pela sessão principal, com o Gustavo)

**Files:**
- Create: `video/voz/paridade/` (A.mp3 a D.mp3 e `gabarito.json`, fora da conversa com o Gustavo)

- [ ] **Step 1:** gerar 3 versões de `will/P.txt` pela API com os Global Constraints (sem `speed`), com `voz_elevenlabs.py` (adicionar `--lang` ao `--site` e tirar `speed` do `--site`).
- [ ] **Step 2:** junto com `will/vozes/site-real-v4.mp3`, padronizar as 4 em mp3 44,1 kHz 128 kbps e -16 LUFS, embaralhar em A a D, gravar `gabarito.json`.
- [ ] **Step 3:** mandar A a D ao Gustavo. Pergunta: ordem do melhor ao pior e se alguma está abaixo do aceitável.
- [ ] **Step 4:** registrar o resultado (`pm.sh fact decision ai-skills-voz-paridade`). API empatou ou ganhou: seguir. API perdeu: parar o plano e decidir com o Gustavo (site como plano B).
- [ ] **Step 5:** commit de `voz_elevenlabs.py` (as mudanças no script; os mp3 ficam fora do git).

### Task 2: Transcrição como peça própria (Sonnet)

**Files:**
- Create: `video/transcricao/transcricao.py`, `video/transcricao/README.md`, `video/transcricao/test_transcricao.py`
- Modify: `video/low-poly/scripts/voz.py` (`ouve` passa a vir de `transcricao`), `video/low-poly/scripts/narra.py` (`n`, `NUM`, `tempos` passam a vir de `transcricao`)

**Interfaces:**
- Produces:
  - `normaliza(s: str) -> str` (o `n` de `narra.py`)
  - `ouve(a: np.ndarray, sr: int) -> tuple[str, list[tuple[str, float]]]` (texto ouvido, palavras com início em segundos)
  - `alinha(alvo: list[str], ouvidas: list[tuple[str, float]], fim: float) -> list[float]` (o `tempos` de `narra.py`)
  - `confere(alvo: list[str], ouvidas: list[tuple[str, float]], pronuncia: dict[str, str]) -> list[str]` (palavras do roteiro com mais de 2 letras que não foram ouvidas, aceitando `NUM` e pronúncias)

- [x] **Step 0:** venv criado e modelo Whisper `large-v3-turbo` baixado (Gustavo escolheu turbo no lugar do Parakeet em 18/12).
- [x] **Step 1: testes que falham:**
  - `test_alinhamento_errado`: contagem de palavras diferente do texto (com pronúncia) reprova com motivo "alinhamento".
  - `test_clipping`: áudio com pico em 0 dBFS reprova com motivo "pico".
  - `test_pico_normalizado_reportado`, `test_texto_errado_reprova` e `test_passa_sem_regra_de_entonacao_nem_ritmo`.
- [x] **Step 2:** rodar `pytest video/transcricao -q`; esperado FAIL (módulo não existe).
- [x] **Step 3:** mover `n`, `tempos` e a conferência para `transcricao.py`. `ouve` passa a usar faster-whisper: `WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=max(1, os.cpu_count()//2))`, carregado uma vez (cache no módulo); `transcribe(a, language="pt", word_timestamps=True, vad_filter=True)`; áudio reamostrado para 16 kHz mono float32. Palavras vêm de `segment.words` (`w.word.strip()`, `w.start`). No low-poly só `ouve` muda de fonte; o resto fica igual.
- [x] **Step 4:** rodar os testes; esperado PASS. `narra.py --audio` roda e grava fala.json; o início dos blocos pode deslocar até ~0,4 s em relação ao Parakeet (aceito).
- [x] **Step 5:** commit.

### Task 3: Perfil, leitura do roteiro e geração com cache (Sonnet)

**Files:**
- Create: `video/voz/perfis/civitasly.json`, `video/voz/perfis/urbanify.json`, `video/voz/gera.py`, `video/voz/test_gera.py`

**Interfaces:**
- Consumes: Global Constraints.
- Produces:
  - `le_fala(roteiro: Path) -> str` (junta as linhas `>` do roteiro, parágrafos separados por linha em branco)
  - `le_perfil(nome: str) -> dict` (`voz`, `modelo`, `ajustes`, `idioma`, `pronuncia`)
  - `gera(texto: str, perfil: dict, semente: int, cache: Path) -> Versao` com `Versao = {mp3: Path, palavras: list[tuple[str, float, float]], semente: int, de_cache: bool, caracteres: int}`

- [ ] **Step 1: testes que falham:**
  - `test_le_fala_civitasly`: em `conteudo/gestao-de-conteudo/exemplos/civitasly-cliente-sumiu.md`, começa com "O cliente adorou o apartamento" e não contém ">".
  - `test_le_fala_sem_citacao`: arquivo sem `>` levanta `ValueError`.
  - `test_cache`: com a chamada HTTP substituída por um falso, a segunda `gera` igual não chama a API e volta `de_cache=True`.
  - `test_erro_api_nao_grava`: falso que devolve 429 levanta erro e o cache fica vazio.
- [ ] **Step 2:** rodar; esperado FAIL.
- [x] **Step 3:** implementar. Corpo da chamada: `text`, `model_id`, `voice_settings` (ajustes do perfil), `language_code`, `seed`; endpoint `with-timestamps`, `output_format=mp3_44100_128`, cabeçalho `User-Agent`. Pronúncias aplicadas ao texto enviado, não ao roteiro.
- [x] **Step 4:** rodar; esperado PASS.
- [x] **Step 5:** commit.

### Task 4: Portões (Sonnet)

**Files:**
- Create: `video/voz/portoes.py`, `video/voz/limites.json`, `video/voz/test_portoes.py`

**Interfaces:**
- Consumes: `confere` (Task 2), `Versao` (Task 3).
- Produces:
  - `avalia(versao: Versao, texto: str, perfil: dict, limites: dict) -> Relatorio` com `Relatorio = {passou: bool, erros_texto: list[str], pico_db: float, pico_bruto_db: float, motivo: str}`. Portões: texto (`confere`), contagem de palavras do alinhamento, pico após loudnorm -16 LUFS. Entonação e ritmo: sem portão (decisão de 18/12).

- [x] **Step 1: testes que falham** em `test_transcricao.py`:
  - `test_alinha_igual`: `alinha(["tem","um"], [("tem",0.1),("um",0.4)], 1.0) == [0.1, 0.4]`
  - `test_alinha_troca`: palavra trocada recebe tempo entre as vizinhas.
  - `test_confere_numero`: `confere(["R$","97"], ouvidas de "noventa e sete reais", {"R$":"reais"})` volta `[]` (ajustar `NUM` se preciso).
  - `test_confere_pulada`: palavra do roteiro ausente aparece na lista.
  - `test_ouve_real` (pula se o modelo não existir): `site-real-v4.mp3` ouvido contém "buraco".
- [x] **Step 2:** rodar `pytest video/transcricao -q`; esperado FAIL (módulo não existe).
- [x] **Step 3:** mover `n`, `tempos` e a conferência para `transcricao.py`. `ouve` passa a usar faster-whisper: `WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=max(1, os.cpu_count()//2))`, carregado uma vez (cache no módulo); `transcribe(a, language="pt", word_timestamps=True, vad_filter=True)`; áudio reamostrado para 16 kHz mono float32. Palavras vêm de `segment.words` (`w.word.strip()`, `w.start`). No low-poly só `ouve` muda de fonte; o resto fica igual.
- [x] **Step 4:** rodar os testes; esperado PASS. `narra.py --audio` roda e grava fala.json; o início dos blocos pode deslocar até ~0,4 s em relação ao Parakeet (aceito).
- [x] **Step 5:** commit.

### Task 3: Perfil, leitura do roteiro e geração com cache (Sonnet)

**Files:**
- Create: `video/voz/perfis/civitasly.json`, `video/voz/perfis/urbanify.json`, `video/voz/gera.py`, `video/voz/test_gera.py`

**Interfaces:**
- Consumes: Global Constraints.
- Produces:
  - `le_fala(roteiro: Path) -> str` (junta as linhas `>` do roteiro, parágrafos separados por linha em branco)
  - `le_perfil(nome: str) -> dict` (`voz`, `modelo`, `ajustes`, `idioma`, `pronuncia`)
  - `gera(texto: str, perfil: dict, semente: int, cache: Path) -> Versao` com `Versao = {mp3: Path, palavras: list[tuple[str, float, float]], semente: int, de_cache: bool, caracteres: int}`

- [ ] **Step 1: testes que falham:**
  - `test_le_fala_civitasly`: em `conteudo/gestao-de-conteudo/exemplos/civitasly-cliente-sumiu.md`, começa com "O cliente adorou o apartamento" e não contém ">".
  - `test_le_fala_sem_citacao`: arquivo sem `>` levanta `ValueError`.
  - `test_cache`: com a chamada HTTP substituída por um falso, a segunda `gera` igual não chama a API e volta `de_cache=True`.
  - `test_erro_api_nao_grava`: falso que devolve 429 levanta erro e o cache fica vazio.
- [ ] **Step 2:** rodar; esperado FAIL.
- [x] **Step 3:** implementar. Corpo da chamada: `text`, `model_id`, `voice_settings` (ajustes do perfil), `language_code`, `seed`; endpoint `with-timestamps`, `output_format=mp3_44100_128`, cabeçalho `User-Agent`. Pronúncias aplicadas ao texto enviado, não ao roteiro.
- [x] **Step 4:** rodar; esperado PASS.
- [x] **Step 5:** commit.

### Task 4: Portões (Sonnet)

**Files:**
- Create: `video/voz/portoes.py`, `video/voz/limites.json`, `video/voz/test_portoes.py`

**Interfaces:**
- Consumes: `confere` (Task 2), `Versao` (Task 3).
- Produces:
  - `frases(texto: str) -> list[str]` (corta em `. ? !`)
  - `tipo_frase(frase: str) -> Literal["afirma","sim_nao","aberta"]` (aberta: começa ou tem, antes do verbo, quanto, quando, como, onde, por que, qual, quem, o que, há quanto)
  - `tom_fim(a: np.ndarray, sr: int, ini: float, fim: float) -> float | None` (inclinação do F0 em semitons por segundo na última palavra, via `librosa.pyin`; `None` se houver menos de 5 quadros com voz)
  - `avalia(versao: Versao, texto: str, perfil: dict, limites: dict) -> Relatorio` com `Relatorio = {passou: bool, frases: list[{frase, tipo, tom, ritmo, ok, motivo}], erros_texto: list[str], pico_db: float}`

- [x] **Step 1: testes que falham:**
  - `test_tipo_frase`: "Há quanto tempo você desvia do mesmo buraco?" é `aberta`; "Você já usou?" é `sim_nao`; "Na sua rua foi igual." é `afirma`.
  - `test_tom_sobe` e `test_tom_desce`: senoide sintética de 150 a 220 Hz em 0,5 s dá `tom_fim > 0`; de 220 a 150 Hz dá `< 0`.
  - `test_tom_curto`: 0,05 s de áudio dá `None`, e `avalia` não reprova por isso.
  - `test_ritmo`: palavras a 2,5 por segundo passam; pausa de 1,2 s dentro de uma frase reprova com motivo "pausa".
  - `test_clipping`: áudio com pico em 0 dBFS reprova.
- [x] **Step 2:** rodar; esperado FAIL.
- [x] **Step 3:** implementar. `limites.json` só tem `pico_db_max` -1.
- [x] **Step 4:** rodar; esperado PASS.
- [x] **Step 5:** commit.

**Regras padrão de texto (decisão de 18/12):** `video/voz/regras.py` + `video/voz/perfis/padrao.json` (dinheiro, %, horas, datas, abreviaturas, símbolos, domínios) valem para todo projeto, rodam em `gera` e no portão de texto; `pronuncia` do perfil vence em conflito.

### Task 5: Calibração (REMOVIDA em 18/12)

Removida: o Gustavo decidiu não ter regras de entonação nem de ritmo ("deixa a criatividade do ElevenLabs agir"); ajuste por projeto só via pronúncias no perfil.

### Task 6: Comando `voz.py` (Sonnet)

**Files:**
- Create: `video/voz/voz.py`, `video/voz/README.md`, `video/voz/test_voz.py`

**Interfaces:**
- Consumes: `le_fala`, `le_perfil`, `gera`, `avalia`.
- Produces: `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <nome>` grava `voz.mp3` (-16 LUFS), `palavras.json` (`[[palavra, ini, fim]]`) e `relatorio.json` (versões tentadas, motivos, caracteres gastos). Sai com código 0 se passou, 2 se nenhuma passou.

- [x] **Step 1: testes que falham** (com `gera` falso):
  - `test_para_na_primeira`: a 1ª versão passa; `gera` chamada 1 vez.
  - `test_teto`: nenhuma passa; `gera` chamada 3 vezes, código 2, relatório com as 3.
  - `test_saida`: `palavras.json` tem uma entrada por palavra do roteiro.
- [x] **Step 2:** rodar; FAIL.
- [x] **Step 3:** implementar; o README explica o uso e onde ficam perfil e limites.
- [x] **Step 4:** rodar; PASS.
- [x] **Step 5:** commit.

### Task 7: Rodada de teste com o Gustavo (sessão principal)

- [x] **Step 1:** (trocado em 18/12 por um trecho de 138 caracteres, a pedido do Gustavo, para gastar pouco) rodar `voz.py` nos 3 roteiros do Civitasly e no `urbanify-uma-lampada.md`.
- [x] **Step 2:** mandar ao Gustavo, por roteiro, a versão escolhida e uma reprovada (se houver), com 1 linha do relatório. Nunca dizer que soa bem. Entonação e ritmo: só o ouvido dele; ajuste por projeto via pronúncias no perfil.
- [x] **Step 4:** (Gustavo aprovou a v1 em 18/12) pronto quando o Gustavo aprovar as vozes. Atualizar `video/som/README.md` (seção Voz) para apontar para `video/voz/`. Commit e push.
