# Explicador: medidas da amostra

Como a amostra resolveu cada variável de `TEMPLATE.md`. Isto é um exemplo, não um molde. Os números foram medidos no template (360 × 640, 24 qps, 180 quadros, 7,5 s) e conferidos na réplica Raea (`replica/replica.tsx`).

Unidades: px do template de 360 × 640 (multiplique por 3 para 1080 × 1920); quadros a 24 qps.

## Camadas

1. Superfície: cor `rgb(251,253,250)` com grade de 1 px a cada 24 px, linha `rgba(0,0,0,0.036)`. Parada o vídeo todo.
2. Rosto: vídeo da pessoa da linha 430 até a base. A cabeça é recortada e sai da faixa até a linha 388, sobre a grade.
3. Painéis: cartões de x 24 a 336 (13 células da grade), cantos de 12 px, sombra `0 6px 20px rgba(0,0,0,0.075)` e borda `rgba(0,0,0,0.03)`.

## Painéis e linha do tempo

| Quadros | Painel | Tipo (regra 2) | Itens e tempos |
|---|---|---|---|
| 0–9 | "Você só faz isso" | lista numerada (passos) | 3 itens já na tela; sai por opacidade de 6 a 9 |
| 8–114 | janela "Claude" | chat (o que a ferramenta faz) | cada linha: faísca + "digitando" em 9, 26, 51; texto em 14, 41, 66 |
| 114–162 | "Na prática" | checklist (o que você faz) | item entra em 114, 127, 146 (3 quadros); visto em 122, 137, 155 (4 quadros) |
| 161–179 | fecho | caixa de comentário, depois mensagem direta | título letra a letra; palavra digitada na caixa; troca para a mensagem em 172–173 |

- Intervalo entre itens do chat: 27 e 25 quadros (cerca de 1,1 s).
- O visto vem 8 a 9 quadros depois de o item entrar. O próximo item vem 5 a 9 quadros depois do visto.
- Troca de painel: 2 a 3 quadros de opacidade, sem movimento.
- Título "Comente": 7 letras de 162 a 167, cerca de 1,2 letra por quadro, cada letra com 1 quadro de opacidade.
- Palavra na caixa: E 166, D 167, I 168, T e O 170, R 172 (ritmo de quem digita).
- "EDITOR" no título: 6 letras de 174 a 179, 1,2 letra por quadro.
- Mensagem direta: faísca e "digitando" em 174; bolha "comentou: EDITOR" em 175–177.

## Geometria

| Peça | Medida |
|---|---|
| Lista | cartão y 151–362; cabeçalho 13 px peso 700, linha base 173; divisor em 187; itens Inter 600 26,3 px, linhas base 226,5 + 55·i; círculo numerado 18 px preto |
| Chat | cartão y 59–333; barra com 3 bolas de 8 px e "Claude" 11 px cinza; divisor em 89; linhas a cada 47 px a partir de y 100; bolha de texto 39 px de altura, raio 12, Inter 600 17,5 px; bolha "digitando" 46 × 30 com 3 pontos de 6 px a cada 10,5 px; campo "Peça pro Claude..." y 296–322 |
| Checklist | cartão y 110–323; cabeçalho 13 px peso 700; divisor em 148; itens Inter 600 27,6 px, linhas base 187 + 55·i; anel e visto de 18 px |
| Fecho | título "Comente" Inter 800 34,5 px e "EDITOR" Permanent Marker 36,7 px, linha base 83; caixa em pílula y 181–229, raio 24, avatar cinza de 26 px, "Publicar" azul |
| Mensagem direta | cartão y 113–293; ícone do app 18 px; nome 12,5 px peso 700; divisor em 150; bolha da direita x 173–322 y 160–193; "digitando" à esquerda com faísca; campo "Mensagem..." e "Enviar" |

## Cores

- Texto: preto. Texto secundário: `rgb(130,132,129)`.
- Bolhas: `rgb(238,240,237)`. Fundo da janela de chat: `rgb(252,249,246)`.
- Acentos: faísca laranja `rgb(217,119,87)` (quem fala), visto verde `rgb(43,128,78)` (feito), azul nos botões (onde clicar), número em círculo preto.

## Fontes

- Interface: sem serifa (Inter casa com as larguras medidas; a amostra parece SF Pro, um pouco mais alta).
- Voz de contraste no fecho: letra de pincel (Permanent Marker casa com a forma).

## Réplica (estudo interno, nunca publicar)

`replica/replica.tsx` refaz a faixa de cima (y 0–379) e copia o rosto do próprio template. Comparação com `tela-dividida/replica/compara.py` (`CORTE=380 REFEITOS=0-179`).

| Versão | PSNR cima | SSIM cima | PSNR rosto |
|---|---|---|---|
| v1 | 21,07 | 0,911 | 41,58 |
| v2 | 23,47 | 0,929 | 41,58 |

O resto da diferença é borda de letra (a fonte da amostra não é Inter), a forma da faísca e a sombra. A réplica parou em v2: o objetivo é a lógica, não o clone (decisão do Gustavo, 18/12).
