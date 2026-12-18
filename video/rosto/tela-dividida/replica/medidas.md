# Medidas do template Tela dividida

Fonte: `ed-dividida.mp4` (540x960, 24 fps, 192 quadros, 8 s, h264 yuv420p). Estudo interno.
Medido com `le.py` + numpy, quadro a quadro. Coordenadas em px do vídeo, quadro 0 = início.

## Estrutura

- Divisa fixa em y = 480. Cima (0–479) = prova. Baixo (480–959) = rosto, um take só, legenda amarela queimada.
- Trechos de cima:
  - 0–57: painel escuro com número que conta (refeito na réplica).
  - 58, 82, 117, 138, 159: cortes secos para fotos (camada do template na réplica).
  - 160–184: imagem de cima em movimento contínuo.
  - 185–191: painel escuro com pílula "NOME" (refeito na réplica).
- Legenda de baixo troca nos quadros 62, 83, 162, 187.

## Painel de abertura (0–57)

- Fundo: rgb(13,14,17). Tem uma foto muito escura por baixo (variação de 2–4 níveis). A réplica v1 usa cor lisa.
- Cantos: 4 "L" de 22x22 px, traço 2 px, cor rgb(100,98,80).
  - Posições: TL (28,103), TR (490,103), BL (28,394), BR (490,394).
  - Entram nos quadros 0–1 (fracos e borrados), assentam no quadro 2.
- Número "US$ X,X bi": branco quente rgb(234,231,229), sans bold (hipótese: Inter 700).
  - Caixa assentada: x 66–477, y 212–301 (topo da maiúscula 212; vírgula desce até 301).
  - Entrada: quadro 0 opacidade ~0,36 com blur e 8+ px abaixo; quadro 1 ~0,68 e 8 px abaixo; quadro 2 assentado.
  - Contagem por quadro: 0–3 "0,0"; 4–5 "0,1"; 6 "0,4"; 7 "0,7"; 8 "1,2"; 9 "1,3"; 10+ "1,4". Curva de entrada e saída lenta, ~7 quadros.
  - Zoom lento: largura 409 → 424 px do quadro 2 ao 57 (cerca de +0,068 % por quadro).
  - Soco no quadro 13: largura +4,2 % num quadro só.
- Sublinhado amarelo rgb(248,214,95), y 305–309 (5 px), sob "1,4", centro x ≈ 269.
  - Cresce do centro: quadro 15 = 24 px, 16 = 69, 17 = 130, 18 = 204, 19 = 208, depois acompanha o zoom (212 no 57).
- Pílula de título, fixa do quadro 0 ao 119 (sobre o painel e as duas primeiras fotos); sai seca no quadro 120: duas caixas brancas (uma por linha), raio ~8 px.
  - Linha 1 "A água em lata": x 155–383, y 349–390.
  - Linha 2 "que vendeu atitude": x 124–414, y 390–429.
  - Texto preto, sans semibold.

## Painel final (185–191)

- Mesmo fundo e mesmos cantos.
- Pílula "NOME": cor rgb(26,30,36), forma de cápsula, aprox. x 197–345, y 125–210.
- Texto monoespaçado branco, maiúscula de 23 px (y 155–178), x 234–305. Hipótese: JetBrains Mono ~30 px.
- Entrada: quadro 185 escala ~1,12; 186 ~1,015; 187 assentado.

## Calibrado na réplica (v3)

- Número: Inter 800, 90,25 px, algarismos tabulares (o "1" com pé), letter-spacing -4 px, topo da caixa 184.
  - Alternativas testadas e piores: Inter 700 condensado, Inter 750/850, 89–91 px, letter-spacing -3,8 a -4,2.
- Pílula: duas caixas brancas sobrepostas, raio 12.
  - Linha 1: x 153,5, y 347,5, 230,5 x 44. Linha 2: x 122,7, y 388,5, 292 x 42,3.
  - Texto Inter 700, 28,5 px, centro x 269,5; topo das linhas de texto em 350 e 391 (altura de linha 40).
- Suavização: blur 0,4 px em texto e formas imita o vídeo macio do template.

## Números (compara.py, template x réplica, mesma resolução e fps)

| versão | PSNR cima | SSIM cima | PSNR refeitos (cima) | PSNR copiados (cima) | PSNR baixo |
|---|---|---|---|---|---|
| v1 | 32,17 | 0,937 | 14,68 | 41,12 | 41,82 |
| v2 | 35,09 | 0,973 | 23,31 | 41,13 | 41,83 |
| v3 | 35,20 | 0,973 | 23,61 | 41,13 | 41,81 |

- "Copiados" = camada do próprio template. O teto de ~41 dB é a perda de decodificar e recodificar.
- "Refeitos" = painéis de abertura e NOME. Erro restante: borda dos glifos (rasterização diferente) e a foto escura de fundo que a réplica não tem.
