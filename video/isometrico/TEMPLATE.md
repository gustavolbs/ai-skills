# Isométrico: a lógica do modelo

O roteiro vem da skill de conteúdo. Este arquivo fixa só a lógica visual: o que tem que existir, o que pode variar e como as partes se ligam.
Os valores medidos na referência ficam em `MEDIDAS.md`. Eles são um exemplo, não regra.

## O que faz um vídeo ser "Isométrico"

Os números da fala viram um mundo que cresce. O mundo cresce em volta de um ponto fixo, e o vídeo termina nesse ponto.

Diferença para a Maquete: na Maquete, uma ação conta a história. No Isométrico, os números contam a história e o mundo mostra o tamanho deles.

## Elementos obrigatórios

| # | Elemento | Regra | Na referência |
|---|---|---|---|
| 1 | Tabuleiro | Uma base finita em grade, com espessura visível. Ela flutua sobre um fundo chapado, sem horizonte. | quadrado de 14 × 14 casas, lateral de terra |
| 2 | Vista isométrica | Câmera alta e lente muito longa, quase sem perspectiva. As linhas da grade ficam quase paralelas. | elevação de uns 35°, grade a 45° |
| 3 | Ponto focal | Uma casa da grade marcada com a cor de destaque. Ela é o "aqui" da ideia e fica visível o vídeo todo. | buraco vazio com pino |
| 4 | Crescimento | Objetos nascem e sobem no tabuleiro enquanto os números sobem. O mundo nunca encolhe. | prédios brancos que viram cidade |
| 5 | Cartão de dado | Cartão branco plantado no tabuleiro numa haste. Tem barra de destaque à esquerda, rótulo pequeno, número grande e um gráfico pequeno. | PEÇAS +2.600, SEGUIDORES 325 MIL |
| 6 | Plano único | Sem corte. A câmera gira devagar e chega mais perto. A cada cartão novo, ela dá um avanço rápido. | 3 avanços em 5 s |
| 7 | Legenda | Caixa-alta, letra grossa, abaixo do tabuleiro, palavra por palavra. Números e palavra-chave na cor de destaque. | DE **+2.600** PEÇAS |
| 8 | Cores da marca mais um destaque | O mundo tem cor: cada tipo de objeto tem a sua (telhado, prédio, árvore, rua), em tons suaves tirados da marca do projeto. Uma só cor de destaque, forte, usada apenas em dado e foco. | referência: bege e areia com vermelho-laranja; Urbanify: telhados e árvores coloridos com laranja no dado |

## O que é variável

| Variável | Exemplos |
|---|---|
| O que cresce | prédios, casas, árvores, caixas, gente, carros, moedas, plantação |
| Ponto focal | buraco vazio, terreno com placa, uma casa, um prédio, uma pessoa |
| Paleta do mundo | parte das cores da marca do projeto; se não bastam, some cores que combinem. Tons suaves, menos saturados que o destaque (fundo, tabuleiro e objetos) |
| Cor de destaque | a cor mais forte da marca, ou outra que salte da paleta do mundo |
| Cartões | quantos, rótulo, número, unidade, tipo de gráfico (barras, linha, pizza) |
| Forma do tabuleiro | quadrado, retângulo, em camadas; terra, grama, água na lateral |
| Vida | nuvens, pássaros, carros, gente (sempre pequenos) |
| Caminho da câmera | sentido do giro, quanto chega perto, onde termina |
| Duração | segue a voz |

## Regras que ligam as partes

1. **Número é tamanho.** Quando o número sobe, o mundo cresce no mesmo ritmo e com a mesma curva.
2. **O cartão chega no valor na hora da fala.** O número conta de um valor baixo até o valor final e desacelera no fim. Ele chega ao valor final quando a voz diz o número. Número pequeno (como 2 anos) não conta: aparece pronto na palavra.
3. **Um cartão por vez, num lugar próprio.** Cada cartão fica plantado num ponto do tabuleiro ligado ao dado. Cartão novo vai para um ponto novo, e a câmera avança até ele. O cartão velho sai pela borda do quadro com o avanço.
4. **O destaque só marca dado e foco.** Pino, número, unidade, barra, gráfico e palavra-chave usam a cor de destaque. Nada mais usa.
5. **O fim é o ponto focal.** O último quadro centra o ponto focal, sem cartão. A última palavra da fala diz o que é esse ponto ("agora", "você", "aqui").
6. **Nada cobre o foco nem o cartão.** Objetos não nascem no ponto focal, nem entre a câmera e o cartão.
7. **Legenda e cartão dizem o mesmo número.** Na legenda, o número aparece com o valor final e com a cor de destaque, no mesmo instante em que o cartão chega a ele.
8. **A vida é pequena e calma.** Nuvens e pássaros ficam nas bordas, em cor suave, e se movem devagar.

## Formato fixo

- Vertical 1080 × 1920, 30 fps.
- O tabuleiro ocupa a faixa de cima (cerca de 0% a 65% da altura) e pode cortar nas laterais e no alto.
- A legenda fica numa faixa livre abaixo do tabuleiro (cerca de 73% da altura), centrada, com 1 a 3 palavras por vez.
- A frase da legenda cresce no lugar. Uma frase nova limpa a linha.
- O cartão entra crescendo a partir da haste, com mola. O número conta em 0,6 a 0,8 s.
- O avanço da câmera entre cartões dura de 0,2 a 0,3 s. Fora dos avanços, a câmera gira e se aproxima sem parar.
- Luz difusa de estúdio, sombra de contato forte, material fosco. O tabuleiro tem sombra suave no fundo.

## Como montar um vídeo

1. Pegue o roteiro da skill de conteúdo. Marque cada número da fala e a última palavra.
2. Defina as variáveis: o que cresce, o ponto focal, a paleta do mundo e a cor de destaque.
3. Monte o tabuleiro e o ponto focal com as peças de `video/maquete/motor/maquete.js`.
4. Faça um cartão por número. Escolha um ponto do tabuleiro para cada cartão.
5. Ligue o crescimento à contagem: a altura e a quantidade de objetos seguem a mesma curva do número.
6. Ponha cada avanço de câmera na palavra que traz o cartão (tempos da voz por `video/transcricao`).
7. Termine centrado no ponto focal, sem cartão.
8. Confira as 8 regras acima quadro a quadro.

## Limites conhecidos

- A referência tem 5 s. Vídeo mais longo precisa de mais cartões ou de um segundo ponto focal; isso não foi testado.
- O motor usa câmera de perspectiva. A vista isométrica vem de lente longa e câmera longe.
