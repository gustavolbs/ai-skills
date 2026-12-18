# Viagem: medidas da amostra

Números medidos na réplica quadro a quadro (`replica/viagem.tsx`). Servem de **exemplo de proporção**, não de regra. A regra está em `TEMPLATE.md`.

Coordenadas num quadro de 288 x 512 (multiplique por 3,75 para 1080 x 1920). A amostra tem 5 s, gravada a 30 quadros por segundo (S = quadro de origem, 0 a 149).

## Réplica: o quanto chegou perto

| Versão | PSNR médio | SSIM médio | O que mudou |
|---|---|---|---|
| v1 | 15,71 dB | 0,762 | primeira montagem |
| v3 | 17,86 dB | 0,811 | título e camadas medidos |
| v8 | 19,03 dB | 0,848 | árvores, placa, freio, nuvens, cor do encoder |
| v13 | 19,54 dB | 0,859 | zoom final, cidade sem deslize |

Por quadro: `replica/metricas-v13.csv`. Parei em v13 por decisão do Gustavo (18/12): o objetivo é entender a lógica, não clonar.

O que ainda difere: a forma das letras (a fonte da amostra não é a Inter), a nitidez e o granulado do vídeo original, a fumaça e detalhes das janelas da cidade.

## Distância percorrida

`u` = distância do mundo, em px da cerca dividido por 18,75.

- Velocidade constante até S 106: `u = 0,9957 · S`.
- Depois freia: `u = 105,54 + 12 · outCubic((S − 106) / 36)`, para em u ≈ 117,5 (S 142).

## Velocidade de cada plano (px por unidade de u)

| Plano | Velocidade | Observação |
|---|---|---|
| Sol | 0 | parado |
| Nuvens | 0,137 | anda ~16 px no vídeo todo |
| Cidade | 0 | não desliza; só sobe do horizonte |
| Árvores | 6,227 | a fileira volta 318,9 px em S 52 e S 102 (loop) |
| Placa | 9,86 | `x = 1230,7 − 9,86 · u` |
| Faixa tracejada | 13,43 | período 69,3, traço de 37 |
| Cerca | 18,75 | período 64 |

Razão entre nuvens e cerca: ~137 vezes.

## Tempos

| Evento | Quadro de origem | Curva |
|---|---|---|
| Palavra k do título sobe | começa em 4 + 3,3 · k, dura 8 | outCubic, de trás de máscara |
| Linha 1 do título sai | 86, dura 4 | apaga, sobe 3 px, borrão horizontal |
| Linha 2 do título sai | 89, dura 4 | idem |
| Cidade sobe | 91 a 109 | outCubic, todos os prédios juntos |
| Freio do mundo | 106 a 142 | outCubic |
| Van inclina | 107 a 141 | ~3° para a frente; volta a −1° até 149 |
| Zoom da câmera | 137 a 145 | outCubic, 1 → 1,03, centro x 140, y 300 |
| Barra vira "SP" | 141 | troca seca, cor de destaque |
| Carimbo | 145, assenta em 4 | escala 1,23 → 1, girado −2,5° |

## Composição

| Faixa | y (de 512) |
|---|---|
| Rótulo e número da barra | base em 82 |
| Linha da barra | 93 |
| Título linha 1 | 128 a 152 (corpo 34,4) |
| Título linha 2 | 157 a 176 (corpo 27,5) |
| Sol | centro (210, 268), raio 55,5 |
| Faixa azul | 307 a 346 |
| Estrada | 346 a 426, linhas claras em 350 e 423 |
| Faixa de baixo | de 426 ao fim, cerca de 440 a 480 |
| Van | x 39 a 208, y 320 a 398; rodas em y 400 |
| Placa | 177 x 76, topo em 197 |

## Cores da amostra

| Papel | Cor |
|---|---|
| Fundo | #EDE4D5 |
| Destaque | #FC571C |
| Fria forte (faixa do meio e placa) | #1E3BD8 |
| Fria escura (faixa de baixo) | #132FA6 |
| Tinta | #10100D |
| Nuvem | #DACAAC e #C9BA9B |
| Contorno da van | vermelho muito escuro, ~#4A0E06 |

Correção da `REFERENCIA.md`: a van tem contorno escuro fino, há dois azuis (meio e baixo) e o vídeo tem granulado leve.

## Achados técnicos

- O encoder de MP4 do Raea escurece as cores em 3 a 4 níveis. Renderize PNG (`-o pasta`) e codifique com ffmpeg (`replica/roda.sh`).
- Fonte por caminho de arquivo quebra no caminho UNC do WSL. Use data URL (`replica/gera-fontes.py`).
