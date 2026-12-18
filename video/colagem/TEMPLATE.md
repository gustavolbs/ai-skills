# Colagem (23): a montagem, tirada da réplica

Fonte dos números: a réplica em `replica/` (Raea). Ela bate com a referência a 29,8 dB PSNR e 0,964 SSIM na média dos 120 quadros (`replica/metricas.csv`). Não é igual pixel a pixel; o que falta está no fim.
Todo número aqui foi medido na referência quadro a quadro, não estimado.

## Unidades

- Posições e tamanhos em pixels da referência (288 × 512). No canvas 1080 × 1920, multiplique por 3,75.
- Tempo em quadros, a partir de 0, a 24 qps. Quadro 24 = 1 s.

## O que o vídeo diz (a estrutura)

Três cenas, uma frase cada. Juntas formam um argumento de venda completo em 5 s:

| Cena | Quadros | Frase | Papel no argumento |
|---|---|---|---|
| A | 0–7 | "parece com as outras, FALTA UMA IDENTIDADE" | a dor: o cliente se reconhece no problema |
| B | 8–101 | "SUA IMAGEM é INEGOCIÁVEL" + carimbo "LOGO · SITE · RÓTULO" | o princípio: por que o problema importa; o carimbo diz o que "imagem" quer dizer na prática |
| C | 102–119 | "conheça NORTE" + tarja + busto | a solução com nome: a marca aparece só aqui, dentro do único bloco de cor |

Arco: **dor → princípio → nome**. Cada cena fecha uma ideia antes da próxima começar.

## Camadas (de baixo para cima)

1. **Placa de papel.** Cor chapada com grão e um grid de terços bem apagado. Cena A e C: creme. Cena B: laranja. A placa troca por corte seco.
2. **Camada da cena.** Tudo o que pertence à frase se move junto: cantoneiras de corte nos 4 cantos, recortes, texto, carimbo, tarja.
   Correção da `REFERENCIA.md`: as cantoneiras NÃO ficam paradas. Elas entram e saem com a cena.
3. Dentro da camada da cena, por ordem: disco ou tarja de cor, recorte P&B, texto, carimbo.

## Paleta (medida)

| Papel | Cor |
|---|---|
| Placa creme | `#dfd6c9` (223, 214, 201) |
| Placa laranja | `#ef5d24` (239, 93, 36) |
| Destaque (palavra, tarja, disco) | `#fa581f` (250, 88, 31) |
| Tinta | `#0b0905` |
| Creme da palavra sobre laranja | `#ebe2d2` (235, 226, 210) |

A cor de destaque é um pouco mais viva que a placa laranja. Assim a tarja e a palavra se destacam até sobre o laranja.

## Fontes e tamanhos

| Voz | Fonte | Tamanho |
|---|---|---|
| Grito | Anton, caixa-alta | 68,2 px em 2 linhas (SUA / IMAGEM); 53,1–53,5 px na linha que ocupa a largura toda (FALTA UMA, IDENTIDADE, INEGOCIÁVEL); 99 px dentro da tarja (NORTE) |
| Sussurro | Instrument Serif Italic, minúscula | 27,5 px na frase (parece com as outras,); 38 px no "é"; 62 px no "conheça" |
| Carimbo | IBM Plex Mono Medium, caixa-alta | 10 px, espaço entre letras 0,6 px |

- Margem esquerda do texto: x 15 a 21.
- Entre linhas de 68,2 px, o topo da letra avança 63 px (0,92 do tamanho).
- O tamanho da linha de destaque é escolhido para a palavra encher a largura (x 16 a 272).

## Geometria por cena

- **A.** Disco de cor com recorte P&B em cima, no alto à esquerda (x 18–180, y 86–236). Texto embaixo: sussurro em y 252, grito em y 280 e y 333.
- **B.** Grito em y 87 e y 150. "é" em y 224, à esquerda. Carimbo à direita do "é", no vão: 152 × 25 px, centro (164,5; 239,5), girado −4,9°, contorno de 2 px. Linha de destaque em y 266.
- **C.** "conheça" em y 146, cortado por uma linha invisível em y 206: as letras sobem de trás dela. Tarja de x 15 a 272, y 228 a 342 (114 px). NORTE dentro da tarja, em y 237, x 33. Busto P&B no alto à direita (x 176–276, y 66–190).
- **Em todas:** nada abaixo de y ≈ 390. O quarto de baixo fica limpo (área da interface do Reels).

## Curvas

- **Saída de cena (ease-in, para a esquerda).** Deslocamento por quadro: 0,5 → 2,2 → 8 → 20 → 125 → 300 px (cena A, quadros 2–7). Cena B igual: 0,7 → 2,6 → 20 → 49 → 122 → 300 (quadros 96–101).
- **Entrada de cena (ease-out, da direita).** Logo depois do corte: 191 → 108 → 35 → 20 → 11 → 6 → 1 px (cena B, quadros 8–14). Cena C: 110 → 63 → 36 → 20 → 6 → 3 → 1 (quadros 102–108).
  Saída e entrada juntas leem como um único empurrão para a esquerda, com corte no meio.
- **Letra de grito.** Cada letra sobe 15–20 px e assenta em 4–5 quadros. Opacidade por quadro ≈ 0,4 → 0,72 → 0,87 → 0,95 → 1. Borrão vertical leve só nos 2 primeiros quadros. Nova letra a cada 1 a 2 quadros.
- **"é".** Sobe ~26 px e assenta em 4 quadros: opacidade 0,18 → 0,65 → 0,93 → 1.
- **"conheça".** Sem fade: sobe de trás da linha y 206. "c" e "o" sobem 50 px; o resto, 78 px, uns 4 quadros depois. Assenta em ~8 quadros.
- **Carimbo (batida).** Escala por quadro: 1,5 → 1,15 → 0,95 → 0,95 → 1. Opacidade 0,2 → 0,7 → 0,83 → 0,9 → 1. Passa do tamanho final para baixo e volta: parece que bateu na mesa.
- **Tarja.** Nasce como um fio de 2 px e cresce para a direita, devagar e depois rápido: borda direita por quadro 17, 19, 35, 51, 81, 137, 231, 249, 260, 267, 272.
- **Busto.** Aparece em 7 quadros subindo 12 px: opacidade 0,14 → 0,25 → 0,55 → 0,68 → 0,82 → 0,88 → 0,98.
- **NORTE.** Mesma entrada do grito, mas com subida maior (até 50–70 px) e letras desencontradas: N, O, R, T, E firmam em 114, 115, 117, 118, 119.

## Linha do tempo (quadros)

| Quadro | Evento |
|---|---|
| 0–1 | cena A parada (fim da cena anterior) |
| 2–7 | cena A sai para a esquerda |
| 8 | corte seco para a placa laranja; cena B entra da direita até 14 |
| 13–15 | SUA (S, U, A) |
| 19–26 | IMAGEM |
| 27–42 | pausa (0,7 s) |
| 43 | "é" |
| 49–61 | INEGOCIÁVEL |
| 62–71 | pausa |
| 72–76 | carimbo bate |
| 77–95 | tudo parado (0,8 s) |
| 96–101 | cena B sai para a esquerda |
| 102 | corte seco para o creme; cena C entra da direita até 108 |
| 104–112 | "conheça" sobe |
| 108–118 | tarja cresce |
| 112–118 | busto aparece |
| 112–119 | NORTE |

## Conceito (o que levar para outros vídeos)

**A ideia:** uma frase de venda por cena, dita em duas vozes. O grito carrega a palavra que importa; o sussurro só liga. A colagem (papel, recorte, carimbo) dá cara de peça feita à mão, não de slide.

**Quando usar:** mensagem curta de posicionamento ou de valor, com uma tese clara e um nome no fim. Cabe em 3 a 5 frases.
Não serve para tutorial, lista longa ou história com personagem: não há espaço para passo a passo nem para rosto falando.

**Princípios que valem fora deste template:**

1. **Uma frase por cena, e a cena acaba quando a frase acaba.** Depois que a última palavra assenta, nada se mexe por ~1 s. Só então a cena sai.
2. **Duas vozes tipográficas.** Palavra forte em grotesca condensada pesada, caixa-alta. Palavra de ligação em serifa itálica fina, minúscula, menor. O olho lê só o grito e já entende.
3. **Um destaque de cor por frase.** Uma palavra troca de cor (destaque no creme, creme no laranja). Nunca duas.
4. **O texto entra no ritmo da fala.** Palavra por palavra, letra por letra (1 a 2 quadros entre letras), com pausas entre as palavras. Sem fala, o ritmo das pausas faz o papel da voz.
5. **O abstrato ganha um carimbo concreto.** Quando a palavra é vaga ("imagem"), um carimbo pequeno diz o que ela é na prática ("logo · site · rótulo"). O carimbo bate com passagem de escala, como papel na mesa.
6. **A cor vem do bloco, nunca da foto.** Recorte sempre P&B, em cima de disco ou tarja chapada da cor da marca.
7. **O nome ganha o único bloco de cor.** A marca entra por último, dentro da tarja que abre da esquerda. É a recompensa do argumento.
8. **Transição é um empurrão, não um fade.** Sai para a esquerda acelerando, corte seco, entra da direita freando. As cantoneiras vão junto: a "folha" inteira é trocada.
9. **Quarto de baixo limpo.** Nada abaixo de ~76 % da altura.

**O que pode variar sem quebrar o modelo:** cores (placa clara + cor da marca), fontes (desde que grito condensado + sussurro itálico), textos, número de cenas (3 a 5), duração de cada pausa, recorte usado, texto do carimbo.
**O que não pode variar:** duas vozes, um destaque por frase, recorte P&B sobre cor chapada, entrada letra a letra, quadro parado depois da frase, empurrão lateral com corte seco, nome da marca na tarja no fim.

## Parâmetros para trocar o conteúdo

Em `replica/rep.html` (a réplica já é o template base):

- `LINES`: id, cena, fonte (`g` grito, `s` sussurro), tamanho, x, y, cor, texto.
- Texto do carimbo (`#stamp`) e sua posição.
- Placas e recortes (`assets/`): troque pelas nossas imagens P&B e pela cor da marca.
- Início de cada letra: em `letras.json` / `cena_c.json` (hoje medidos da referência). Para conteúdo novo, gere os inícios a partir do tempo das palavras na fala (`video/transcricao`), 1 a 2 quadros entre letras.
- `ENTRY_*`, `EXIT_*`, `TARJA`, `BUSTO`, `CARIMBO`: curvas; mantenha a forma e mude só o quadro de início.

Para o Civitasly: ver a seção "Para o Civitasly" em `REFERENCIA.md` (verde `#007a52`, mesmas fontes OFL, gravuras de domínio público).

## O que não foi medido ou não ficou igual

- A réplica está a 29,8 dB, não igual. O piso do codec é ~41 dB.
- Posição horizontal sub-pixel por letra: resíduo de 0,25 a 1,75 px (mais no itálico, em FALTA e em IDENT).
- Busto e "conheça" na cena C, entrada do carimbo (quadro 73), cantoneiras um pouco claras no creme.
- O grão do papel e o grid vêm copiados da placa da referência; não foram desenhados nem medidos como regra (só existem na réplica interna).
- Não há som na amostra. O ritmo da fala foi deduzido das pausas.
- A Colagem simples (31), estudada em outra sessão, traz as mesmas cenas e números muito próximos (`video/colagem-simples/TEMPLATE.md` na branch `claude/video-tipografia-f8beeb`). Vale juntar as duas num modelo só.
