# Réplica da Maquete: medidas da referência

Estudo interno. Nunca publique a réplica. A referência fica fora do git.

Referência: `bf-isometrico.mp4`, 7 s, 540×960, 30 fps, 210 quadros.
Quadros em `<scratchpad>/ref/maq/0001.png` a `0210.png`.

## Ferramentas

| Arquivo | Para quê |
|---|---|
| `../scripts/render.py` | Renderiza quadros da réplica num só Chromium. |
| `../scripts/compara.py` | PSNR e SSIM por quadro, folha referência / réplica / diferença. |
| `ajusta.py` | Ajusta a câmera: `--cor` usa a diferença de cor, sem flag usa o contorno. |
| `chaves.sh` | Ajusta a câmera quadro-chave a quadro-chave, cada um parte do anterior. |
| `pos.py` | Projeta um ponto da tela da referência no chão do mundo (x, z). |
| `silhueta.py` | Contorno do que não é fundo, por linha. |

## Fundo

Ciano em elipse alta. Medido nos pixels:

| Ponto (540×960) | RGB |
|---|---|
| centro alto (270, 60) | 42, 251, 253 |
| borda esquerda (20, 700) | 51, 224, 221 |
| base centro (270, 950) | 47, 232, 231 |
| canto sup. esq. (20, 20) | 55, 217, 212 |
| canto inf. dir. (520, 940) | 59, 201, 192 |

## Legenda (Poppins Bold, branca, traço escuro)

- A frase é montada inteira e centrada. As palavras aparecem no lugar delas.
- A palavra nova entra 13% maior por 1 quadro.
- Centro da frase em x 271, linha em y 618 (escala 540).

| Frase | Quadro de cada palavra |
|---|---|
| Se você disparar | 3, 8, 16 |
| uma bala dentro | 32, 37, 48 |
| de um cano | 60, 63, 66 |
| curvado apontado de | 75, 92, 110 |
| volta pra você | 114, 127, 133 |
| quase todo mundo | 153, 164, 174 |
| acha que ela | 185, 195, 199 |
| te | 206 |

## Selos (itálico, traço escuro, sombra para baixo)

| Texto | Quadros | Cor | Centro (540) | Largura | Entrada (escala por quadro) |
|---|---|---|---|---|---|
| CANO CURVO | 66–100 | amarelo | 332, 229 | 360 | .45 .72 .9 1 1.08 … 1 |
| 180° | 111–138 | rosa | 440, 184 | 130 | .54 .77 … .98 … 1 |
| ACERTA? | 156–210 | branco | 390, sobe 1,08 px/quadro | 254 | .5 .75 .95 1.02 1.06 … 1 |

Os selos somem de uma vez, sem animação de saída.

## Cena e câmera

- Câmera do quadro 1 (ajuste por cor): az 22, el 37, d 52,1, alvo (0,08, −2,27, 0), fov 22.
- A câmera gira cerca de 60° e aproxima até o boneco no fim. Curva por quadro-chave em `camera.jsonl`.
- No fim há desfoque de profundidade (o fundo da cena fica borrado).
- História: o boneco aponta uma arma para a ponta do tubo; a bala dá a volta e acerta a cabeça dele (brilho laranja nos quadros 140–150).

## Histórico de métricas (quadro 1)

| Versão | PSNR | SSIM | O que mudou |
|---|---|---|---|
| v1 | 11,45 | 0,652 | primeira montagem |
| v2 | 14,40 | 0,730 | câmera ajustada pelo contorno |
| v3 | 15,39 | 0,742 | objetos reposicionados pela projeção, fundo em elipse |
| v4 | 16,13 | 0,744 | câmera ajustada por cor, praça e boneco |
