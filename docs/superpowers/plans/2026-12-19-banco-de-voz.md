# Banco de voz do PC: plano

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** um banco SQLite do PC com todo áudio de voz já pago, cortado em unidades entre pausas reais, pesquisável por texto e por sentido, que o `voz.py` usa para montar narração Civitasly e gerar só as frases que faltam.

**Architecture:** quatro módulos novos em `video/voz/`. `corte.py` acha pausas, corta unidades e mede entonação (librosa, sem banco). `banco.py` guarda takes, unidades, frases e emendas no SQLite com FTS5, faz a carga inicial e é o CLI `voz-banco`. `sentido.py` calcula embeddings (fastembed, ONNX) e busca por cosseno. `monta.py` planeja a cobertura do roteiro, junta os pedaços e mede cada emenda. `voz.py` chama `monta` quando o perfil tem `"banco": true` e indexa todo take novo.

**Tech Stack:** Python 3.12, venv `~/WORK/_ferramentas/voz-venv` (librosa, numpy, soundfile, faster_whisper já instalados), `sqlite3` da stdlib (FTS5 disponível no WSL, sqlite 3.46.1), ffmpeg, `fastembed` (única dependência nova).

**Spec:** `docs/superpowers/specs/2026-12-19-banco-de-voz-design.md`

## Global Constraints

- Banco: `~/WORK/_ferramentas/voz-banco.sqlite`, sobreposto pela variável `VOZ_BANCO`. Fora do git.
- Cache de takes: `~/WORK/_ferramentas/voz-cache/<hash16>.mp3` + `<hash16>.palavras.json` (`[[palavra, inicio_s, fim_s], ...]`), sobreposto por `VOZ_CACHE_DIR`.
- Pausa real: RMS abaixo de -40 dB por pelo menos 70 ms (janela 10 ms, áudio 16 kHz mono). Corte sempre no meio da pausa.
- Junção: fade de 12 ms em cada ponta. Volume final: `loudnorm=I=-16:TP=-1.5:LRA=11` (o `voz.py` já faz).
- Entonação: F0 por `librosa.pyin` nos últimos 300 ms da unidade. Rótulos: `fecha-afirmação`, `pergunta`, `suspensão`, `chamada`.
- Dado que vence (automático, na forma falada): `reais`, `por cento`, nome de mês, `até`, `por mês`. Unidade que vence nunca entra na montagem.
- Montagem só usa unidade com `marca` igual ao nome do perfil, take que passou nos portões, sem `vence` e sem emenda marcada ruim.
- Só o perfil `civitasly.json` ganha `"banco": true`. Urbanify segue como hoje (os takes dela são indexados, mas nunca montados).
- Créditos por caractere: `eleven_flash_v2_5` 0.5, `eleven_turbo_v2_5` 0.5, `eleven_v3` 1, `eleven_v4` 1.
- Embedding: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` via `fastembed` (0,22 GB, fonte Hugging Face `Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q`). O download do pacote e do modelo só com OK do Gustavo (Task 3, Step 6).
- Chave: `ELEVENLABS_API_KEY` lida de `ELEVENLABS_ENV_FILE`. Nunca imprimir, logar nem gravar no banco.
- Testes: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz -q`, serial (sem `-n`). Nenhum teste chama a API nem baixa modelo.
- Commits em inglês dos EUA, por caminho (`git commit -- <paths>`): outras sessões têm arquivos soltos no checkout.

## Review Focus

- Roteiro com a marca escrita "Civitasly" e take antigo falado "Ciivitas-lí": a busca e a montagem têm de casar os dois. Teste em `test_banco.py::test_alias_casa_grafia_antiga`.
- Take sem nenhuma pausa interna (frase curta): vira uma unidade só, sem erro. Teste em `test_corte.py::test_take_sem_pausa_vira_uma_unidade`.
- Frase do roteiro que o banco cobre só em parte: gera a frase inteira, nunca meio a meio. Teste em `test_monta.py::test_cobertura_parcial_gera_frase_inteira`.
- Falha ao indexar (librosa, disco, banco travado) nunca derruba o `voz.py`: a narração sai e o relatório ganha `banco_erro`. Teste em `test_voz.py::test_erro_no_banco_nao_derruba`.
- `voz-banco monta` com banco vazio ou inexistente: relatório "0% do banco", conta completa, sem exceção. Teste em `test_banco.py::test_monta_banco_vazio`.

---

### Task 1: Pausas, unidades e entonação (`corte.py`)

**Model:** Sonnet.

**Files:**
- Create: `video/voz/corte.py`
- Test: `video/voz/test_corte.py`

**Interfaces:**
- Consumes: nada.
- Produces:
  - `normaliza(texto: str, alias: dict[str, str] | None = None) -> list[str]`: minúsculas, sem acento, sem pontuação; cada palavra passa pelo `alias` (chave já normalizada, ex.: `{"ciivitasli": "civitasly"}`).
  - `pausas(audio: np.ndarray, sr: int, limiar_db: float = -40, min_ms: int = 70) -> list[tuple[float, float]]`: intervalos de silêncio em segundos.
  - `unidades(palavras: list[tuple[str, float, float]], silencios: list[tuple[float, float]], duracao: float) -> list[dict]`: cada dict tem `texto`, `palavras` (tempos relativos ao take), `ini`, `fim` (cortes no meio da pausa), `pausa_antes`, `pausa_depois`, `pontuacao` (último sinal do texto: `.`, `?`, `!`, `,` ou `""`).
  - `entonacao(audio: np.ndarray, sr: int, ini: float, fim: float, n_palavras: int) -> dict`: `contorno` (`sobe`, `desce`, `fica`, `sem medida`), `wps`, `energia_db`, `f0_ini`, `f0_fim` (Hz ou `None`).
  - `rotulo(pontuacao: str, contorno: str, ultima_do_take: bool, texto: str) -> str`.
  - `vence(texto_falado: str) -> bool`.

- [ ] **Step 1: Write the failing tests**

Áudio sintético a 16 kHz: tom de 200 Hz (0,5 de amplitude) como "fala", zeros como pausa.

```python
def test_pausas_acha_silencio_de_100ms():
    a = np.concatenate([tom(0.5), zeros(0.10), tom(0.5)])
    (ini, fim), = pausas(a, 16000)
    assert abs(ini - 0.5) < 0.015 and abs(fim - 0.6) < 0.015

def test_pausa_curta_nao_conta():
    a = np.concatenate([tom(0.5), zeros(0.05), tom(0.5)])
    assert pausas(a, 16000) == []

def test_unidades_cortam_no_meio_da_pausa():
    pal = [("Agora,", 0.0, 0.45), ("no", 0.62, 0.7), ("app.", 0.72, 1.1)]
    us = unidades(pal, [(0.5, 0.6)], 1.1)
    assert [u["texto"] for u in us] == ["Agora,", "no app."]
    assert abs(us[0]["fim"] - 0.55) < 1e-6 and us[1]["ini"] == us[0]["fim"]
    assert us[0]["pontuacao"] == "," and us[1]["pontuacao"] == "."

def test_take_sem_pausa_vira_uma_unidade():
    us = unidades([("Baixe", 0.0, 0.3), ("já.", 0.35, 0.7)], [], 0.7)
    assert len(us) == 1 and us[0]["ini"] == 0.0 and us[0]["fim"] == 0.7

def test_silencio_dentro_de_palavra_nao_corta():
    # pausa que cai no meio de uma palavra (oclusiva) não separa unidade
    us = unidades([("conferir", 0.0, 0.8)], [(0.3, 0.4)], 0.8)
    assert len(us) == 1

def test_entonacao_tom_que_sobe_e_que_desce():
    assert entonacao(chirp(150, 250, 1.0), 16000, 0, 1.0, 3)["contorno"] == "sobe"
    assert entonacao(chirp(250, 150, 1.0), 16000, 0, 1.0, 3)["contorno"] == "desce"
    assert entonacao(zeros(1.0), 16000, 0, 1.0, 3)["contorno"] == "sem medida"

def test_rotulos():
    assert rotulo(".", "desce", False, "é só conferir.") == "fecha-afirmação"
    assert rotulo("?", "sobe", False, "há quanto tempo?") == "pergunta"
    assert rotulo(",", "fica", False, "agora,") == "suspensão"
    assert rotulo(".", "desce", True, "baixe o civitasly.") == "chamada"

def test_normaliza_e_alias():
    assert normaliza("Baixe o Ciivitas-lí.", {"ciivitasli": "civitasly"}) == ["baixe", "o", "civitasly"]

def test_vence():
    assert vence("noventa e sete reais até trinta e um de dezembro")
    assert vence("dez por cento") and vence("cinquenta por mês")
    assert not vence("é só conferir e confirmar")
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_corte.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'corte'`.

- [ ] **Step 3: Implement `corte.py`**

- `pausas`: reamostra para 16 kHz mono só se `sr != 16000`; RMS em janelas de 10 ms (`librosa.feature.rms`, `hop_length=160`).
- `unidades`: um silêncio só separa unidades quando fica entre o fim de uma palavra e o início da próxima (sobreposição com o vão entre palavras). Primeira unidade começa no meio do silêncio inicial, ou em 0. Última termina no meio do silêncio final, ou em `duracao`.
- `entonacao`: `pyin(fmin=65, fmax=400)` nos últimos 300 ms. Diferença entre a mediana do F0 no primeiro e no último terço desse trecho: acima de +1 semitom `sobe`, abaixo de -1 `desce`, senão `fica`; menos de 5 quadros com voz, `sem medida`.
- `rotulo`: `?` dá `pergunta`; `,` ou contorno `fica` dá `suspensão`; ponto na última unidade do take dá `chamada`; ponto com `desce` dá `fecha-afirmação`.
- `vence`: regex na forma falada normalizada com os termos dos Global Constraints.

- [ ] **Step 4: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_corte.py -q`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add -- video/voz/corte.py video/voz/test_corte.py
git commit -m "voice bank: pause cuts, units and intonation" -- video/voz/corte.py video/voz/test_corte.py
```

---

### Task 2: Banco SQLite, carga inicial, busca por texto e CLI (`banco.py`)

**Model:** Sonnet.

**Files:**
- Create: `video/voz/banco.py`, `video/voz/banco-carga.json`, `video/voz/voz-banco` (wrapper executável)
- Test: `video/voz/test_banco.py`

**Interfaces:**
- Consumes: Task 1 (`normaliza`, `pausas`, `unidades`, `entonacao`, `rotulo`, `vence`).
- Produces:
  - `abre(caminho: str | Path | None = None) -> sqlite3.Connection`: cria o esquema se faltar. Padrão: `VOZ_BANCO` ou `~/WORK/_ferramentas/voz-banco.sqlite`.
  - `indexa(con, mp3: Path, palavras: list, *, projeto: str, marca: str, modelo: str, voz: str, passou: bool, alias: dict | None = None) -> int`: id do take. Idempotente pelo hash do arquivo (sha256 dos bytes, 16 hex): o mesmo mp3 duas vezes não duplica.
  - `carrega(con, cache_dir: Path, mapa: dict) -> dict`: indexa cada hash do mapa; devolve `{"indexados": n, "pulados": n}`.
  - `busca(con, texto: str, marca: str | None = None, limite: int = 10) -> list[dict]`: FTS5 sobre o texto normalizado das unidades e das frases. Cada item: `tipo` (`unidade`/`frase`), `id`, `texto`, `take`, `ini`, `fim`, `rotulo`, `vence`, `aprovado`.
  - `aprova(con, hashes: list[str]) -> None`, `marca_vence(con, unidade_id: int) -> None`, `emenda_ruim(con, emenda_id: int) -> None`.
  - `main(argv=None) -> int`: subcomandos `carrega`, `busca`, `parecido`, `monta`, `embute`, `aprova`, `vence`, `emenda-ruim`. Nesta task, `parecido`, `monta` e `embute` só existem no parser e saem com código 2 e a mensagem "ainda não implementado".

Esquema (decisão do plano; o implementador pode acrescentar índices):

```sql
take(id, hash UNIQUE, mp3, projeto, marca, modelo, voz, passou, aprovado, criado)
unidade(id, take_id, ordem, texto, norm, palavras_json, ini, fim, pausa_antes, pausa_depois,
        pontuacao, posicao /* abre|meio|fecha */, frase_id, contorno, wps, energia_db, f0_ini, f0_fim,
        rotulo, vence, embedding BLOB)
frase(id, take_id, texto, norm, unidade_ini, unidade_fim, embedding BLOB)
emenda(id, narracao, tempo_s, unidade_a, unidade_b, salto_db, salto_st, pausa_s, modelo_a, modelo_b, ruim)
unidade_fts USING fts5(norm, content='unidade', content_rowid='id')
frase_fts USING fts5(norm, content='frase', content_rowid='id')
```

`banco-carga.json`:

```json
{"alias": {"ciivitasli": "civitasly"},
 "takes": {
  "ec780c01516862a0": {"projeto": "ai-skills", "marca": "civitasly", "modelo": "eleven_v4", "voz": "CstacWqMhJQlnfLPxRG4", "passou": true},
  "2998d06e7ba173fa": {"...": "igual ao acima"},
  "6c28c62e6210a49d": {"...": "igual ao acima"},
  "a4fa73ea6a73aba0": {"...": "igual ao acima"},
  "25be284aaa0ffd7d": {"...": "igual ao acima"}}}
```

O arquivo real repete os cinco campos em cada take (sem `"..."`). Hash fora do mapa é pulado: marca desconhecida não entra.

Wrapper `voz-banco`:

```bash
#!/usr/bin/env bash
exec "$HOME/WORK/_ferramentas/voz-venv/bin/python" "$(dirname "$(readlink -f "$0")")/banco.py" "$@"
```

- [ ] **Step 1: Write the failing tests**

Fixture: banco em `tmp_path`, mp3 sintético gerado com `soundfile` + ffmpeg (tom, pausa de 120 ms, tom), palavras inventadas que batem com os tons.

```python
def test_indexa_cria_unidades_e_frases(banco, take_sintetico):
    tid = indexa(banco, *take_sintetico, projeto="t", marca="civitasly", modelo="eleven_flash_v2_5", voz="v", passou=True)
    us = banco.execute("select texto, posicao, rotulo from unidade where take_id=? order by ordem", (tid,)).fetchall()
    assert [u[0] for u in us] == ["Agora,", "é só conferir."]
    assert us[-1][1] == "fecha"
    assert banco.execute("select count(*) from frase").fetchone()[0] == 1

def test_indexa_e_idempotente(banco, take_sintetico):
    a = indexa(banco, *take_sintetico, projeto="t", marca="civitasly", modelo="m", voz="v", passou=True)
    assert indexa(banco, *take_sintetico, projeto="t", marca="civitasly", modelo="m", voz="v", passou=True) == a
    assert banco.execute("select count(*) from take").fetchone()[0] == 1

def test_busca_por_texto_ignora_acento(banco, take_sintetico):
    indexa(banco, *take_sintetico, projeto="t", marca="civitasly", modelo="m", voz="v", passou=True)
    assert busca(banco, "e so conferir")[0]["texto"] == "é só conferir."

def test_alias_casa_grafia_antiga(banco, take_ciivitasli):
    indexa(banco, *take_ciivitasli, projeto="t", marca="civitasly", modelo="m", voz="v", passou=True,
           alias={"ciivitasli": "civitasly"})
    assert busca(banco, "Baixe o Civitasly")[0]["texto"] == "Baixe o Ciivitas-lí."

def test_preco_marcado_como_vence(banco, take_preco):
    indexa(banco, *take_preco, projeto="t", marca="civitasly", modelo="m", voz="v", passou=True)
    assert all(r["vence"] for r in busca(banco, "noventa e sete reais"))

def test_carga_pula_hash_fora_do_mapa(banco, cache_com_dois_takes):
    r = carrega(banco, cache_com_dois_takes, {"alias": {}, "takes": {"aaaa": {...}}})
    assert r == {"indexados": 1, "pulados": 1}

def test_monta_banco_vazio(tmp_path, roteiro_civitasly, capsys):
    monkeypatch.setenv("VOZ_BANCO", str(tmp_path / "nao-existe.sqlite"))
    assert main(["monta", str(roteiro_civitasly), "--perfil", "civitasly"]) == 0
    out = capsys.readouterr().out
    assert "0 de" in out and "créditos" in out
```

`test_monta_banco_vazio` é escrito aqui com `@pytest.mark.xfail(strict=True, reason="Task 4")` e destravado na Task 4.

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_banco.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'banco'`.

- [ ] **Step 3: Implement `banco.py`, `banco-carga.json` e o wrapper**

Frases: de uma unidade que abre (primeira do take ou depois de `.`/`?`/`!`) até a que fecha. `posicao` sai disso. `main carrega` sem argumento usa o cache padrão e `banco-carga.json` ao lado do script. `main busca` imprime uma linha por resultado: `tipo id [rotulo] texto (take ini-fim)`, com `VENCE` quando marcado.

- [ ] **Step 4: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_banco.py -q`
Expected: PASS (1 xfailed).

- [ ] **Step 5: Instalar o comando e fazer a carga real**

Run:
```bash
chmod +x video/voz/voz-banco && ln -sf "$PWD/video/voz/voz-banco" ~/.local/bin/voz-banco
voz-banco carrega && voz-banco busca "é só conferir"
```
Expected: `indexados 5, pulados N`; a busca acha "É só conferir" do take `ec780c01516862a0`. Conferir com `voz-banco busca "noventa e sete"`: todas as linhas com `VENCE`.

- [ ] **Step 6: Commit**

```bash
git add -- video/voz/banco.py video/voz/test_banco.py video/voz/banco-carga.json video/voz/voz-banco
git commit -m "voice bank: SQLite store, initial load, text search, CLI" -- video/voz/banco.py video/voz/test_banco.py video/voz/banco-carga.json video/voz/voz-banco
```

---

### Task 3: Busca por sentido (`sentido.py`)

**Model:** Sonnet.

**Files:**
- Create: `video/voz/sentido.py`
- Modify: `video/voz/banco.py` (subcomandos `embute` e `parecido`)
- Test: `video/voz/test_sentido.py`

**Interfaces:**
- Consumes: Task 2 (`abre`, tabelas `unidade` e `frase`, coluna `embedding`).
- Produces:
  - `MODELO = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"`.
  - `embutidor() -> Callable[[list[str]], np.ndarray]`: carrega o fastembed com `local_files_only=True` e `cache_dir=~/WORK/_ferramentas/fastembed`. Modelo ausente: `RuntimeError("modelo de sentido não baixado: rode voz-banco embute --baixar")`.
  - `embute(con, fn=None) -> int`: preenche `embedding` (float32, normalizado) das frases e unidades sem embedding; devolve quantas preencheu.
  - `parecido(con, ideia: str, marca: str | None = None, k: int = 5, fn=None) -> list[dict]`: cosseno em força bruta, mesmo formato de `busca`, mais `score`.

- [ ] **Step 1: Write the failing tests**

Usar um embutidor falso determinístico (saco de palavras com hash para 64 dimensões) para não baixar nada.

```python
def test_embute_preenche_so_o_que_falta(banco_com_takes):
    n = embute(banco_com_takes, fn=falso)
    assert n > 0 and embute(banco_com_takes, fn=falso) == 0

def test_parecido_ordena_por_cosseno(banco_com_takes):
    embute(banco_com_takes, fn=falso)
    r = parecido(banco_com_takes, "conferir e confirmar", fn=falso)
    assert "confirmar" in r[0]["texto"].lower() and r[0]["score"] >= r[-1]["score"]

def test_sem_modelo_erro_claro(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(RuntimeError, match="não baixado"):
        embutidor()
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_sentido.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'sentido'`.

- [ ] **Step 3: Implement `sentido.py` e os subcomandos**

`import fastembed` só dentro de `embutidor()`, para o resto do banco rodar sem o pacote. `voz-banco embute --baixar` é o único caminho que chama o fastembed sem `local_files_only`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_sentido.py video/voz/test_banco.py -q`
Expected: PASS. Os testes passam sem `fastembed` instalado.

- [ ] **Step 5: Commit**

```bash
git add -- video/voz/sentido.py video/voz/test_sentido.py video/voz/banco.py
git commit -m "voice bank: meaning search with local embeddings" -- video/voz/sentido.py video/voz/test_sentido.py video/voz/banco.py
```

- [ ] **Step 6: PARADA. Pedir OK do Gustavo para baixar** (o controlador pergunta; o implementador não baixa)

Pedido: pacote `fastembed` do PyPI no venv (traz `onnxruntime` e `tokenizers`, cerca de 60 MB) e o modelo `Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q` do Hugging Face (0,22 GB) em `~/WORK/_ferramentas/fastembed`. Com o OK:

```bash
~/WORK/_ferramentas/voz-venv/bin/pip install fastembed && voz-banco embute --baixar && voz-banco parecido "é fácil de usar"
```
Expected: lista com score, frases do anúncio da Patrícia no topo. Sem OK: a task fica completa sem esse passo; `parecido` responde com o erro claro.

---

### Task 4: Planejar, juntar e medir emendas (`monta.py`)

**Model:** Opus (decisões de pontuação e de áudio que os testes não fecham sozinhos).

**Files:**
- Create: `video/voz/monta.py`
- Modify: `video/voz/banco.py` (subcomando `monta`; tira o xfail de `test_monta_banco_vazio`)
- Test: `video/voz/test_monta.py`

**Interfaces:**
- Consumes: Task 1 (`normaliza`, `pausas`), Task 2 (`abre`, tabelas), `regras.fala(texto, pronuncia)` e `gera.le_fala(roteiro)` já existentes.
- Produces:
  - `CREDITO_POR_CHAR: dict[str, float]` com os valores dos Global Constraints.
  - `planeja(con, texto: str, perfil: dict, marca: str, alias: dict | None = None) -> dict`: `{"frases": [{"texto", "falado", "pedacos": [{"tipo": "banco", "unidades": [ids]}] | [{"tipo": "gerar", "texto"}]}], "caracteres_total", "caracteres_gerar", "creditos_gerar", "creditos_economizados", "cobertura" (0..1 por caractere)}`.
  - `junta(con, plano: dict, gerados: dict[str, dict], saida_mp3: Path, narracao: str) -> dict`: `gerados` mapeia o texto da frase ao retorno de `gera.gera`. Devolve `{"mp3", "palavras", "emendas": [{"id", "tempo_s", "salto_db", "salto_st", "pausa_s", "modelo_a", "modelo_b"}], "takes": [hash, ...]}`.
  - `relatorio_texto(plano: dict) -> str`: ex. `"6 de 9 frases do banco (68% do texto); gerar 3 frases, 142 caracteres = 71 créditos; economia 160 créditos"`.

- [ ] **Step 1: Write the failing tests**

Fixture: banco com dois takes sintéticos Civitasly ("Agora, no Civitasly, você manda um áudio." e "É só conferir e confirmar. Baixe o Civitasly.") e um take Urbanify igual ao primeiro.

```python
def test_frase_inteira_vem_do_banco(banco2):
    p = planeja(banco2, "É só conferir e confirmar.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"][0]["tipo"] == "banco" and p["creditos_gerar"] == 0

def test_cobertura_parcial_gera_frase_inteira(banco2):
    p = planeja(banco2, "Agora, no Civitasly, você fecha o aluguel.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"] == [{"tipo": "gerar", "texto": "Agora, no Civitasly, você fecha o aluguel."}]

def test_junta_unidades_de_takes_diferentes_so_em_pausa(banco2):
    p = planeja(banco2, "Agora, é só conferir e confirmar.", PERFIL, "civitasly")
    ids = p["frases"][0]["pedacos"][0]["unidades"]
    assert len(ids) == 2  # "Agora," do take 1 + "é só conferir e confirmar." do take 2

def test_unidade_que_fecha_nao_vai_no_meio(banco2):
    # "Baixe o Civitasly." fecha frase; não pode cobrir o começo de "Baixe o Civitasly hoje."
    p = planeja(banco2, "Baixe o Civitasly hoje.", PERFIL, "civitasly")
    assert p["frases"][0]["pedacos"][0]["tipo"] == "gerar"

def test_ignora_outra_marca_vence_reprovado_e_emenda_ruim(banco2):
    ...  # quatro asserts: urbanify, vence=1, take passou=0, par com emenda.ruim=1 -> todos viram "gerar"

def test_prefere_take_aprovado(banco2_com_copia_aprovada):
    p = planeja(banco2_com_copia_aprovada, "É só conferir e confirmar.", PERFIL, "civitasly")
    assert take_de(p) == HASH_APROVADO

def test_conta_de_creditos_flash():
    # 100 caracteres a gerar em eleven_flash_v2_5 = 50 créditos
    ...

def test_junta_grava_mp3_palavras_e_emendas(banco2, tmp_path):
    p = planeja(banco2, "Agora, é só conferir e confirmar.", PERFIL, "civitasly")
    r = junta(banco2, p, {}, tmp_path / "n.mp3", "teste")
    assert (tmp_path / "n.mp3").stat().st_size > 0
    assert [w for w, *_ in r["palavras"]] == ["Agora,", "é", "só", "conferir", "e", "confirmar."]
    assert all(a <= b for (_, a, _), (_, b, _) in zip(r["palavras"], r["palavras"][1:]))
    assert len(r["emendas"]) == 1 and banco2.execute("select count(*) from emenda").fetchone()[0] == 1
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_monta.py -q`
Expected: FAIL with `ModuleNotFoundError: No module named 'monta'`.

- [ ] **Step 3: Implement `planeja`**

Comparação sempre na forma falada normalizada: o roteiro passa por `regras.fala(texto, perfil["pronuncia"])` e por `normaliza(..., alias)`. Por frase, programação dinâmica sobre as posições das palavras:

- aresta = unidade elegível cujo `norm` é igual a uma fatia contígua da frase;
- custo: 0 entre unidades seguidas do mesmo take, 1 entre takes diferentes, -0,05 por unidade de take aprovado;
- encaixe: a última aresta da frase tem de ter rótulo compatível com a pontuação final (`.`/`!` aceita `fecha-afirmação` ou `chamada`; `?` aceita `pergunta`); unidade `fecha-afirmação`, `pergunta` ou `chamada` nunca no meio; `suspensão` nunca no fim;
- par proibido: `(unidade_a, unidade_b)` com `emenda.ruim = 1`.

Sem caminho completo: a frase inteira vira `gerar`. Créditos por `CREDITO_POR_CHAR[perfil["modelo"]]` sobre `len(falado)`. `creditos_economizados` = créditos que as frases do banco custariam no modelo do perfil.

- [ ] **Step 4: Implement `junta`**

Cada pedaço do banco sai do mp3 do take entre `ini` e `fim` da unidade; frase gerada vira um pedaço inteiro, aparado no meio dos silêncios das pontas (`pausas`). Ganho de cada pedaço: iguala a energia média da fala à do primeiro pedaço. Fade de 12 ms nas duas pontas, concatena (numpy + soundfile, mp3 final pelo ffmpeg a 44,1 kHz/128k). Palavras: tempos de cada pedaço somados ao deslocamento. Cada junção grava uma linha em `emenda` (`salto_db` = energia dos últimos 200 ms de A menos a dos primeiros 200 ms de B; `salto_st` = F0 de `entonacao` em semitons; `pausa_s` = soma das meias-pausas das duas pontas).

- [ ] **Step 5: Implement `voz-banco monta <roteiro.md> --perfil civitasly`**

Só leitura: imprime `relatorio_texto` e uma linha por frase (`banco` com os takes, ou `gerar` com os caracteres). Nunca chama a API. Banco vazio ou inexistente: cobertura 0 e conta completa.

- [ ] **Step 6: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_monta.py video/voz/test_banco.py -q`
Expected: PASS, sem xfail.

- [ ] **Step 7: Prova com o banco real, sem gasto**

Run: `voz-banco monta <roteiro Civitasly da pauta da Patrícia> --perfil civitasly`
Expected: frases do anúncio da Patrícia saem `banco`; a frase de preço sai `gerar` (vence).

- [ ] **Step 8: Commit**

```bash
git add -- video/voz/monta.py video/voz/test_monta.py video/voz/banco.py video/voz/test_banco.py
git commit -m "voice bank: plan coverage, splice at pauses, record splice metrics" -- video/voz/monta.py video/voz/test_monta.py video/voz/banco.py video/voz/test_banco.py
```

---

### Task 5: Integração no `voz.py`

**Model:** Sonnet.

**Files:**
- Modify: `video/voz/voz.py`, `video/voz/perfis/civitasly.json` (`"banco": true`), `video/voz/test_voz.py`

**Interfaces:**
- Consumes: Task 2 (`abre`, `indexa`, `aprova`), Task 4 (`planeja`, `junta`), `gera.gera`, `portoes.avalia` (sem mudança).
- Produces: `relatorio.json` com os campos atuais mais `trechos_do_banco` (lista de textos), `creditos_economizados`, `takes` (hashes usados), `emendas` (lista do `junta`) e `banco_erro` (string ou `null`). Saídas e códigos 0/1/2 iguais.

- [ ] **Step 1: Write the failing tests**

`gera` e `avalia` trocados por falsos via `monkeypatch`, banco em `tmp_path` via `VOZ_BANCO`.

```python
def test_perfil_com_banco_gera_so_o_que_falta(...):
    # banco cobre 1 de 2 frases; gera é chamado 1 vez, com a frase que falta e semente 1
    assert chamadas_gera == [("Frase nova.", 1)]
    rel = json.loads((saida / "relatorio.json").read_text())
    assert rel["trechos_do_banco"] == ["É só conferir e confirmar."] and rel["creditos_economizados"] > 0

def test_reprovou_tenta_outra_semente_so_nas_geradas(...):
    # avalia reprova a 1a montagem: gera chamado com semente 2 só para a frase nova
    ...

def test_take_novo_entra_no_banco(...):
    # perfil sem banco (urbanify): take indexado com marca "urbanify", passou=avalia["passou"]
    ...

def test_erro_no_banco_nao_derruba(...):
    # indexa levanta OSError: voz.mp3 sai, código 0, relatorio["banco_erro"] contém "OSError"
    ...
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_voz.py -q`
Expected: os 4 testes novos FAIL; os antigos PASS.

- [ ] **Step 3: Implement**

Com `perfil.get("banco")`: `planeja` uma vez; por versão `n`, `gera(frase, perfil, n, cache)` para cada pedaço `gerar`, `junta` em `saida/versoes/v{n}.mp3`, monta o dict de versão no formato que `avalia` espera (`mp3`, `palavras`, `semente`, `de_cache` = todas de cache, `caracteres` = soma das não cacheadas). Sem `"banco"`: fluxo atual. Nos dois modos, cada take gerado é indexado com `marca` = nome do perfil, `projeto="ai-skills"`, `modelo=perfil["modelo"]`, `passou` = resultado de `avalia`. Toda chamada ao banco fica em `try/except Exception`, que grava `banco_erro` e segue.

- [ ] **Step 4: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz -q`
Expected: PASS (suíte toda de `video/voz`).

- [ ] **Step 5: Commit**

```bash
git add -- video/voz/voz.py video/voz/test_voz.py video/voz/perfis/civitasly.json
git commit -m "voice: assemble Civitasly narration from the voice bank" -- video/voz/voz.py video/voz/test_voz.py video/voz/perfis/civitasly.json
```

---

### Task 6: Aprovação, emenda ruim e documentação

**Model:** Sonnet.

**Files:**
- Modify: `video/voz/banco.py` (subcomandos `aprova` e `emenda-ruim` lendo a pasta de saída), `video/voz/test_banco.py`, `video/voz/BANCO.md` (reescrito), `video/voz/README.md`, `conteudo/fabrica/SKILL.md`

**Interfaces:**
- Consumes: `relatorio.json` da Task 5 (`takes`, `emendas`).
- Produces: `voz-banco aprova <pasta-de-saida>` marca `aprovado=1` nos takes do relatório. `voz-banco emenda-ruim <pasta-de-saida> <segundo>` marca `ruim=1` na emenda mais próxima desse tempo (erro se nenhuma está a menos de 1 s).

- [ ] **Step 1: Write the failing tests**

```python
def test_aprova_marca_takes_do_relatorio(banco_com_takes, pasta_com_relatorio):
    main(["aprova", str(pasta_com_relatorio)])
    assert aprovados(banco_com_takes) == set(json.loads((pasta_com_relatorio / "relatorio.json").read_text())["takes"])

def test_emenda_ruim_pega_a_mais_proxima(banco_com_emendas, pasta_com_relatorio):
    main(["emenda-ruim", str(pasta_com_relatorio), "3.1"])  # emendas em 2.9 s e 7.0 s
    assert ruins(banco_com_emendas) == [id_em_2_9]

def test_emenda_ruim_longe_de_tudo_erro(banco_com_emendas, pasta_com_relatorio):
    assert main(["emenda-ruim", str(pasta_com_relatorio), "20"]) == 2
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz/test_banco.py -q`
Expected: os 3 testes novos FAIL.

- [ ] **Step 3: Implement os dois subcomandos**

- [ ] **Step 4: Run tests to verify they pass**

Run: `~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/voz -q`
Expected: PASS.

- [ ] **Step 5: Reescrever a documentação**

- `video/voz/BANCO.md`: o que é o banco, onde fica, os oito subcomandos com um exemplo cada, regra de dado que vence, como aprovar e marcar emenda ruim. O inventário manual sai.
- `video/voz/README.md`: um parágrafo dizendo que perfil com `"banco": true` monta a narração pelo banco.
- `conteudo/fabrica/SKILL.md`: antes da Aprovação 1, rodar `voz-banco monta <roteiro> --perfil civitasly` e pôr a linha de créditos na lista de gasto; depois da Aprovação 2, `voz-banco aprova <saida>`, ou `voz-banco emenda-ruim <saida> <segundo>` quando o Gustavo apontar uma emenda.

- [ ] **Step 6: Commit**

```bash
git add -- video/voz/banco.py video/voz/test_banco.py video/voz/BANCO.md video/voz/README.md conteudo/fabrica/SKILL.md
git commit -m "voice bank: approve takes, flag bad splices, document usage" -- video/voz/banco.py video/voz/test_banco.py video/voz/BANCO.md video/voz/README.md conteudo/fabrica/SKILL.md
```

---

## Fora deste plano

- Gerar só o pedaço que falta com `previous_text`/`next_text` (spec: "segunda opção, a testar"). Entra depois que a montagem por frase inteira rodar em peças reais.
- Limiar automático de emenda ruim: este plano só grava as medidas e as marcações. A regra aprendida vem quando houver marcações suficientes.
- Indexar takes da Urbanify fora do cache (ex.: `video/tipografico/buraco-na-frase/will/vozes/final.mp3`).
