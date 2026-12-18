# Colagem: a lógica

Este arquivo fixa a lógica do layout, não a aparência. Cores, fontes, imagens, composição e ritmo mudam a cada vídeo. O que não muda são os elementos obrigatórios e as relações entre eles.

- O roteiro vem sempre da skill `gestao-de-conteudo`. A Colagem serve aos formatos **Motion de texto** (sem fala) e **Animação narrada** (com fala).
- Como a amostra resolveu cada escolha, com números: `MEDIDAS.md`. É um exemplo, não um molde.

## A ideia em uma frase

O vídeo parece montado à mão sobre uma mesa: cada ideia do roteiro vira uma **folha**, e as peças (texto, recorte, anotação) chegam e assentam na folha, uma de cada vez, até a ideia ficar completa.

## Elementos obrigatórios

Sem qualquer um destes, não é Colagem.

1. **Folha.** Uma superfície chapada que se lê como papel ou cartão. Cada ideia do roteiro tem a sua.
2. **Sinal de montagem.** Algo que mostra que a folha é uma peça feita à mão: marca de corte, fita, grampo, guia, borda rasgada, sombra de papel.
3. **Duas vozes de texto em contraste.** Uma voz pesada leva as palavras que carregam o sentido. Uma voz leve leva as ligações. O contraste precisa ser grande: peso, largura, estilo ou caixa.
4. **Recorte.** Uma imagem sem fundo, de outra natureza que a folha (foto, gravura, objeto, pessoa), colada sobre a folha ou sobre uma forma.
5. **Uma ênfase dominante por folha.** Uma peça manda na folha: uma palavra de outra cor, um bloco, uma anotação ou o próprio recorte. As outras peças ficam abaixo dela.
6. **Montagem peça a peça.** As peças chegam em ordem de leitura e assentam. Nada aparece pronto de uma vez.
7. **Folha parada para ler.** Depois que a última peça assenta, nada se mexe até a troca.
8. **Troca física de folha.** A folha é tirada e outra é posta: um movimento com direção e um corte. Nunca dissolve, gira ou dá zoom.

## Variáveis (escolha a cada vídeo, a partir do roteiro)

| Variável | Exemplos de escolha |
|---|---|
| Paleta | parte das cores da marca do projeto; se elas não bastam, some cores que combinem com elas (do tema, da época, do lugar); 2 a 4 cores no total |
| Superfície | papel liso, kraft, jornal, papelão, cartolina, tecido |
| Sinal de montagem | marca de corte, fita, grampo, clipe, guia, rasgo, sombra |
| Vozes de texto | qualquer par com contraste forte: condensada × itálica, serifa × mono, mão × máquina |
| Recorte | foto, gravura, objeto, pessoa, mapa, print, ícone; P&B ou cor |
| Forma atrás do recorte | círculo, retângulo, rasgo, nenhuma |
| Tipo de ênfase | troca de cor, bloco/tarja, carimbo, etiqueta, post-it, sublinhado, círculo à mão, seta |
| Composição da folha | imagem em cima e texto embaixo, texto que enche a folha, peça central, diagonal, grade |
| Como a peça chega | letra a letra, palavra a palavra, linha a linha, cai, desliza, é batida |
| Direção da troca | para a esquerda, para cima, a folha sai voando, outra cobre por cima |
| Ritmo | tempo da fala (narrado) ou tempo de leitura (sem fala) |
| Número de folhas e duração | o que o formato e o roteiro pedem |

## Regras de relação

1. **Tudo na tela vem do roteiro.** O texto da folha usa palavras da fala ou da frase aprovada. A anotação mostra coisas que o roteiro diz. Não se inventa texto, número nem item.
2. **Uma leitura primeiro.** Em cada folha, fica claro o que se lê primeiro, segundo e terceiro. A ênfase dominante é a primeira ou a última coisa a chegar, nunca o meio.
3. **Voz pesada = sentido.** Quem lê só a voz pesada entende a ideia da folha.
4. **Anotação concretiza.** Quando uma palavra é vaga, a anotação mostra o que ela é na prática, com itens que o roteiro nomeia. Sem palavra vaga, sem anotação.
5. **A cor vem da forma, não da imagem.** O recorte não disputa cor com a forma atrás dele. Se o recorte é colorido, a forma é neutra, e o contrário.
6. **Folhas seguidas contrastam.** Duas folhas em sequência não repetem fundo nem composição. Mude pelo menos dois de: cor do fundo, composição, tipo de ênfase, lugar do recorte.
7. **O peso cresce até o fecho.** Dentro de um bloco de ideia, a ênfase fica mais forte de folha em folha. O maior peso visual fica na folha que fecha a ideia.
8. **O produto aparece onde o objetivo do roteiro manda.** O layout não decide isso.
9. **Ritmo:** cada peça chega no tempo da palavra (narrado) ou da leitura (sem fala). A folha fica parada o bastante para ler duas vezes (sem fala) ou até o fim do trecho de fala (narrado).
10. **Área segura.** Nada importante no quarto de baixo da tela (interface do Reels).

## Formato

- Vertical 9:16, 1080 × 1920, 24 ou 30 qps.
- Sequência de folhas, uma ideia por folha.
- Motion de texto: 15 a 20 s, 5 a 7 folhas, sem fala.
- Animação narrada: 60 a 90 s, uma folha por trecho de fala.
- O vídeo pode fechar em laço: a última folha leva de volta à primeira.

## Como não repetir a amostra

Antes de produzir, escreva as escolhas de cada variável e o motivo, tirado do roteiro (assunto, lugar, público, marca).

- Pelo menos **4 variáveis** diferentes da amostra (`MEDIDAS.md`), além do texto e da imagem.
- Se só mudaram palavra e foto, refaça as escolhas.
- Composição, tipo de ênfase e chegada das peças mudam também entre as folhas do mesmo vídeo (regra 6).

## Variantes

- **Colagem animada** (antigo modelo 32): lógica em `video/colagem-animada/TEMPLATE.md` (branch `claude/video-tipografia-f8beeb`). Troca dois obrigatórios:
  - obrigatório 8: a moldura fica e só o conteúdo troca, com uma interferência curta no lugar da troca física;
  - obrigatório 7: um objeto continua se mexendo devagar enquanto se lê.
  Acrescenta moldura fixa de documento com contador de página e uma prova com número que conta até o valor.

## Como conferir um vídeo novo

1. Os 8 elementos obrigatórios estão lá?
2. Cada texto e cada item na tela existe no roteiro?
3. Lendo só a voz pesada, a ideia de cada folha passa?
4. Cada folha tem uma ênfase só, e ela manda?
5. Folhas seguidas contrastam em pelo menos dois pontos?
6. As escolhas de variáveis têm motivo no roteiro, e pelo menos 4 diferem da amostra?
