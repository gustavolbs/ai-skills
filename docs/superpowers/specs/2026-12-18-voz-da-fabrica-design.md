# Etapa de voz da fábrica de vídeos

Data: 18/12/2026. Status: aprovado pelo Gustavo em 18/12/2026.

## Por que

O Gustavo quer uma fábrica de vídeos que roda sozinha, como a skill `entrega`: gera, testa, verifica e só segue quando passa no portão. Cada produto tem seu nicho (Civitasly primeiro). Roteiros, formatos e o low-poly já estão bons. Agora a voz precisa ficar boa e confiável, sem o Gustavo ouvir cada versão. No começo vai errar; a etapa é calibrada até acertar, e depois gasta pouco.

## Objetivos

1. Um comando recebe um roteiro aprovado e devolve a narração final, o tempo de cada palavra e um relatório.
2. Portões automáticos decidem se a voz serve: texto certo, entonação certa, ritmo legível.
3. O ouvido do Gustavo só calibra os portões no começo. Depois a etapa roda sozinha.
4. A transcrição vira uma peça própria, usada pela voz agora e pela legenda depois, em qualquer modelo de vídeo.

## Fora do escopo agora

- Legenda visual, efeitos sonoros, animação, orquestrador da fábrica inteira, publicação.

## O que seria fracasso, mesmo funcionando

- Voz que passa nos portões e soa errada para o Gustavo (portão mal calibrado).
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
6. **Escolha entre as que passam:** a mais próxima da voz aprovada de referência (ritmo e curva de tom).
7. **Saída:** padroniza o volume (-16 LUFS) e grava `voz.mp3`, `palavras.json` e `relatorio.json`. O relatório traz o custo em caracteres.

### Portões

| Portão | Mede | Passa quando |
|---|---|---|
| Texto | transcrição contra o roteiro | nenhuma palavra trocada ou pulada (com o mapa de pronúncias) |
| Entonação | curva de tom (F0) no fim de cada frase | pergunta de sim ou não sobe; pergunta com "quanto", "por que", "como" etc. e afirmação descem no fim (a pergunta aberta sobe no começo) |
| Ritmo | palavras por segundo e pausas | ritmo dentro da faixa; nenhuma pausa longa no meio da frase |
| Áudio | pico e corte | sem clipping; volume padronizado |

Os números de cada faixa saem da calibração, não de chute. **Ponto cego conhecido:** timbre ou jeito artificial. Nenhum portão mede isso; fica com o ouvido do Gustavo na calibração.

### Calibração

- `video/voz/calibracao.json` guarda áudios já julgados pelo Gustavo, com veredito **por frase** e o texto de cada um (todos do roteiro `will/P.txt`):
  - `puro-v2`: frases certas, pergunta final errada.
  - `v2-pausas-expressivo`: pergunta final certa.
  - `site-real-v4`: aprovado inteiro (é a referência).
  - `final.mp3` (v2, estabilidade 0.3): reprovado sem motivo medível; entra como exemplo do ponto cego, não como teste dos portões.
- `calibra.py` roda os portões nesses áudios. Os portões só valem quando acertam todos os vereditos por frase.
- Rodada de teste: os 3 roteiros do Civitasly e o "buraco na frase". Para cada um, a fábrica entrega a versão escolhida e uma reprovada, com o relatório. O Gustavo diz certo ou errado por frase; cada resposta entra na calibração.

## Pronto quando

- Nos 4 roteiros de teste, a escolha dos portões bate com o ouvido do Gustavo.
- O Gustavo aprova as vozes escolhidas.
- O low-poly continua gerando igual, agora com a transcrição de fora.

## Decidido pelo construtor

- Onde ficam os perfis e os nomes dos arquivos.
- Os números das faixas, desde que saiam da calibração.
- Como medir a subida ou descida do tom, desde que acerte os vereditos.
