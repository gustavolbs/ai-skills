# Etapa de voz da fábrica de vídeos

Data: 18/12/2026. Status: aprovado pelo Gustavo em 18/12/2026.

## Por que

O Gustavo quer uma fábrica de vídeos que roda sozinha, como a skill `entrega`: gera, testa, verifica e só segue quando passa no portão. Cada produto tem seu nicho (Civitasly primeiro). Roteiros, formatos e o low-poly já estão bons. Agora a voz precisa ficar boa e confiável, sem o Gustavo ouvir cada versão. No começo vai errar; a etapa é calibrada até acertar, e depois gasta pouco.

## Objetivos

1. Um comando recebe um roteiro aprovado e devolve a narração final, o tempo de cada palavra e um relatório.
2. Portões automáticos decidem se a voz serve: texto certo, alinhamento e pico de áudio. Entonação e ritmo ficam com o ElevenLabs e o ouvido do Gustavo.
3. O ouvido do Gustavo julga a entonação na rodada de teste. Depois a etapa roda sozinha.
4. A transcrição vira uma peça própria, usada pela voz agora e pela legenda depois, em qualquer modelo de vídeo.

## Fora do escopo agora

- Legenda visual, efeitos sonoros, animação, orquestrador da fábrica inteira, publicação.

## O que seria fracasso, mesmo funcionando

- Voz que passa nos portões e soa errada para o Gustavo.
- Pagar de novo pelo mesmo texto com os mesmos ajustes.
- Tags, pausas ou `<break>` inventados. O texto do roteiro vai puro.
- Cortar no meio de uma frase e colar outra geração: estraga a entonação.

## Restrições

- Voz Will (`CstacWqMhJQlnfLPxRG4`), modelo `eleven_v4`, estabilidade 0.5, similaridade 0.75, estilo 0, velocidade 0.9 (decisões de 17 e 18/12).
- Chave em `ELEVENLABS_API_KEY`, lida de `ELEVENLABS_ENV_FILE`. Nunca no repo, log ou mensagem. A chave tem TTS, Forced Alignment e Speech to Text.
- Roda no WSL. Metade dos núcleos no máximo.
- Ferramentas já existentes: transcritor local Parakeet v3 (sherpa-onnx, `video/low-poly/scripts/voz.py: ouve`), `librosa` (venv do Earshot), `ffmpeg`.

## Abordagens consideradas

1. **Peça única de voz, compartilhada** (`video/voz/`), com a transcrição extraída do low-poly para `video/transcricao/`. **Escolhida pelo Gustavo:** calibra a voz sozinha agora e encaixa na fábrica depois sem refazer.
2. Ampliar `narra.py` do low-poly. Prende a voz a um modelo feito para a voz gratuita.
3. Montar a fábrica inteira de uma vez. Grande demais para calibrar etapa por etapa.

## Como funciona

### Peça 1: transcrição (`video/transcricao/`)

- Sai de `video/low-poly/scripts/voz.py` (`ouve`) e de `narra.py` (`tempos`, normalização de palavras). O low-poly passa a importar daqui, sem mudar o comportamento.
- Entrada: áudio e texto esperado. Saída: o que foi ouvido, o tempo de cada palavra do texto e a lista de palavras que não bateram.
- Usa o Parakeet local (gratuito). O Speech to Text do ElevenLabs fica como segunda opinião, só se o local errar português demais.

### Passo 0: a API soa como o site?

Antes de construir o resto: 3 versões pela API com os mesmos ajustes de `site-real-v4`, mais a do site, em ordem embaralhada. O Gustavo ouve sem saber qual é qual. Com o resultado decidimos o caminho (API só, ou site como plano B). Nada abaixo é construído antes disso.

### Peça 2: voz (`video/voz/`)

`python3 voz.py <roteiro.md> <pasta-saida> --perfil civitasly`

1. **Lê a fala do roteiro:** as linhas de citação (`>`) do formato da skill de gestão de conteúdo.
2. **Lê o perfil do produto** (`video/voz/perfis/civitasly.json`): voz, modelo, ajustes, velocidade e pronúncias (ex.: "Civitasly" escrito como se fala).
3. **Gera o roteiro inteiro de uma vez** em cada versão, como o site faz (`with-timestamps`). Nada de blocos colados: assim não há pausa inventada e a entonação corre natural.
4. **Teto de custo: 3 versões por roteiro** (3x o texto). Gera uma por vez e para na primeira rodada em que alguma passar; com as 3 geradas, escolhe a melhor. Nenhuma passou: para, sem gastar mais, e entrega o relatório com os áudios para o Gustavo ouvir.
5. **Cache:** cada versão é guardada pelo hash de texto + ajustes + semente. Rodar de novo não paga de novo.
6. **Escolha entre as que passam:** a mais próxima da voz aprovada de referência.
7. **Saída:** padroniza o volume (-16 LUFS) e grava `voz.mp3`, `palavras.json` e `relatorio.json`. O relatório traz o custo em caracteres.

### Portões

| Portão | Mede | Passa quando |
|---|---|---|
| Texto | transcrição contra o roteiro | nenhuma palavra trocada ou pulada (com o mapa de pronúncias) |
| Entonação e ritmo | nada | sem portão; o Gustavo ouve na rodada de teste; ajuste por projeto só via pronúncias no perfil (decisão de 18/12) |
| Áudio | pico e corte | pico até -1 dBFS e sem clipping, medido após loudnorm a -16 LUFS |
| Alinhamento | palavras do ElevenLabs | mesma contagem de palavras do texto enviado |

Regras padrão de texto para todo projeto ficam em `video/voz/perfis/padrao.json` e `video/voz/regras.py`; rodam antes das pronúncias do perfil, que vencem em conflito, e valem também para o portão de texto.

**Ponto cego conhecido:** timbre, entonação, ritmo e jeito artificial. Nenhum portão mede isso; fica com o ouvido do Gustavo.

### Rodada de teste

- Os 3 roteiros do Civitasly e o urbanify-uma-lampada. Para cada um, a fábrica entrega a versão escolhida e uma reprovada, com o relatório. O Gustavo diz certo ou errado; ajuste só via pronúncias no perfil.

## Pronto quando

- O Gustavo aprova as vozes escolhidas.
- O low-poly continua gerando igual, agora com a transcrição de fora.

## Decidido pelo construtor

- Onde ficam os perfis e os nomes dos arquivos.
- Como medir a subida ou descida do tom, desde que acerte os vereditos.
