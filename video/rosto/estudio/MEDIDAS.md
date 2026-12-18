# Estúdio: medidas da amostra

Como a amostra resolveu cada variável de `TEMPLATE.md`. Isto é um exemplo, não um molde. Números medidos no template `template-estudio.mp4` (360 × 640, 24 qps, 192 quadros, 8 s).

Unidades: px do template de 360 × 640 (multiplique por 3 para 1080 × 1920); quadros a 24 qps.

## Mesmo roteiro, outro formato

A amostra conta a mesma história da Tela dividida (Liquid Death: valor da marca, fundador vindo da publicidade, "ninguém lembra de marca de água", vendeu a atitude). A Tela dividida mostra a coisa citada; o Estúdio só destaca a palavra. Isso mostra que o modelo é a forma, não o conteúdo.

## Camadas

1. Fundo liso `rgb(243,245,242)`.
2. Pessoa recortada, da cintura para cima, com a base esfumada no fundo. Cabeça entre y 165 e 200, conforme o corte.
3. Ponte: palavras pequenas cinza (`rgb(100,102,99)` a `rgb(147,149,146)`, mais clara ao entrar), cerca de 12 px de altura, centradas, perto de y 50 a 95.
4. Palavra-chave: sem serifa grossa, preta, x-height de cerca de 32 px e ascendente de 47 px (letra de ~64 px; ~190 px em 1080). Largura de 60% a 80% da tela. Linha de base de 16 a 20 px acima do topo da cabeça.
5. Destaque verde-limão `rgb(218,247,21)`: cantoneiras no canto de cima à direita e de baixo à esquerda; marca-texto atrás de "Liquid"; adesivo inclinado "Death".

## Linha do tempo

| Quadros | O que acontece |
|---|---|
| 0–49 | abertura sem pessoa: "US$ 0,0 bi" conta até "US$ 1,4 bi", rótulo "valor da marca" entra perto de 10; quadradinhos verde-limão se espalham de 2 a 40 |
| 50 | corte seco para a pessoa |
| 66–71 | "é a" + **Liquid**: entra pixelada em 67, nítida em 69; marca-texto varre por trás em 68–70; cantoneiras em 68 |
| 78 | adesivo "Death" sobre a palavra |
| 91–93 | "o" + **fundador** |
| 110–112 | "vinha da" + **publicidade** |
| 134–137 | a palavra sai em pixel; 137–143 aproximação na pessoa, sem texto |
| 144–151 | "percebeu (que)" + **ninguém** |
| 172–174 | "lembra de marca" + **água** |
| 182 | a ponte troca para "então ele vendeu"; a palavra-chave ainda é "água" |

- Entrada da palavra: 1 quadro pixelado forte, 2 a 3 quadros até nítida. As cantoneiras chegam 1 quadro depois.
- Intervalo entre palavras-chave: 13 a 34 quadros (0,5 a 1,4 s).
- Cortes de enquadramento: 50, 137 (aproximação), e trocas menores perto de 54, 65 e 130.

## Réplica

Não feita. A abertura repete o contador da Tela dividida (réplica lá: `../tela-dividida/replica/`). A camada de palavras divide a área com o cabelo da pessoa recortada, e uma réplica dela não mudaria a lógica. Decisão do Gustavo em 18/12: fixar a lógica, não clonar.

## O que não foi medido

- A fonte exata da palavra-chave e da ponte.
- A trajetória de cada quadradinho da abertura.
- O áudio.
