# Chapado: medidas da amostra

Números medidos na amostra (5 s, 288 x 512, 24 quadros por segundo, 120 quadros). Servem de **exemplo de proporção**, não de regra. A regra está em `TEMPLATE.md`.

Método: diferença média entre quadros seguidos, separada por região (cena inteira, tela-herói, legenda), mais a folha de quadros a cada 4.

Não fiz réplica pixel a pixel deste modelo. Decisão do Gustavo (18/12): entender a lógica, não clonar.

## Tempos (quadro a 24 por segundo)

| Evento | Quadros | Segundos |
|---|---|---|
| Cidade quase parada | 0 a 9 | 0 a 0,4 |
| Mergulho (cena inteira muda) | 10 a 26, pico em 18 a 22 | 0,4 a 1,1 |
| Interior parado | 27 a 72 | 1,1 a 3,0 |
| Peças entram na tela | 73 a 91 | 3,0 a 3,8 |
| Detalhes assentam | 92 a 105 | 3,8 a 4,4 |
| Anel de progresso fecha | 106 a 113 | 4,4 a 4,7 |
| Aviso pulsa e tela treme | 114 a 117 | 4,75 a 4,9 |
| Corte para escuro | 118 | 4,9 |

## Legenda

Trocas medidas nos quadros 3, 9, 34, 40, 45, 54, 60, 62, 66, 72, 78, 90, 96, 103 a 107, 110 e 117. Uma troca a cada 6 quadros, em média (0,25 s).

Frases da amostra, como foram cortadas: "seu bairro e pro…", "seu dia", "E a própria", "Toca", "cria o seu cardápio", "de forma", "personalizada". Até quatro palavras por frase. Palavra-chave em destaque: bairro, dia, cria, cardápio, personalizada.

A palavra nova entra pequena e cresce (pop de 2 a 3 quadros).

## Composição (y de 512)

| Item | Posição |
|---|---|
| Tela-herói (dentro) | x ≈ 80 a 208, y ≈ 55 a 252 (45% da largura, 38% da altura) |
| Pessoa | cabeça em y ≈ 265 a 305, notebook de 320 a 365 |
| Linha da mesa | y ≈ 365; abaixo, escuro até o fim |
| Pílula da legenda | centro em y ≈ 384, logo abaixo da mesa |

## Cores da amostra

Escuro quase preto, creme, laranja vivo e um cinza-creme para variar os prédios. O laranja toma a parede inteira do interior.

## Curva do mergulho

O código de base citado na `REFERENCIA.md` (`demos/01-flat-vector` do mg-styles-15) interpola a escala em logaritmo, com entrada `pow 2.2`. A diferença por quadro da amostra confirma: cresce devagar (quadros 10 a 13), pico em 18 a 22, cai até 26.
