# Colagem animada: a lógica

Este arquivo fixa a lógica, não a aparência. Cores, fontes, objetos, assunto e números mudam a cada vídeo. O que não muda são os papéis das folhas, os elementos obrigatórios e as relações entre eles.

- É uma variante da **Colagem** (`video/colagem/TEMPLATE.md`, branch `claude/video-colagem-fa5ab7`). Tudo o que lá é obrigatório vale aqui, salvo as duas trocas marcadas abaixo.
- O roteiro vem sempre da skill `gestao-de-conteudo`. Esta variante serve ao formato **Motion de texto** (sem fala).
- Como a amostra resolveu cada escolha, com números: `MEDIDAS.md`. É um exemplo, não um molde.

## A ideia em uma frase

Uma página de documento que vira sozinha até chegar a uma prova: a moldura da página fica, o conteúdo troca, e a última folha responde com um número que conta até o valor real.

## Como a amostra está montada

A ordem das folhas vem do roteiro (`gestao-de-conteudo`), não deste layout. A tabela mostra como a amostra montou um roteiro que traz uma afirmação e um número verdadeiro. A amostra tem 4 folhas em 5 s, em laço:

| Folha | Papel | Na amostra | Ênfase dominante |
|---|---|---|---|
| 1 | **Anúncio**: quem faz o quê | "A MARCA LANÇA um recurso" | o recorte (pessoa no disco) |
| 2 | **Afirmação**: a promessa, ainda sem prova | "NUNCA VISTO ANTES." | a palavra do meio, em outra cor |
| 3 | **Ponte**: recorta o tempo ou a condição e fica em aberto | "Em menos de 1 ANO, a marca soma:" | o prazo, sublinhado |
| 4 | **Prova**: o número que responde à ponte | "+120 MIL usuários" | o número que conta |

A ponte termina em aberto (dois-pontos) e corta. A resposta só aparece na folha seguinte. O argumento é "afirmo, depois provo".

## O que muda em relação à Colagem

1. **A folha não sai; o conteúdo troca.** Moldura, guias e marcas ficam. Só o fundo e as peças trocam. Isso substitui o obrigatório 8 da Colagem ("troca física de folha").
2. **Um objeto continua vivo na leitura.** Enquanto a folha segura, só o recorte se mexe, devagar e sem parar. Isso abre uma exceção no obrigatório 7 ("folha parada para ler").

## Elementos obrigatórios (além dos da Colagem)

1. **Moldura fixa de documento.** Uma camada que não muda entre folhas: legenda de série ou assunto e um contador de página. O contador sobe 1 a cada folha.
2. **Uma folha de prova para o número do roteiro.** Quando o roteiro traz uma afirmação e um número verdadeiro, o número ganha uma folha própria, depois da frase que ele confirma.
3. **A folha antes da prova fica em aberto.** Ela termina sem resposta (dois-pontos, "chega a", "soma"). A resposta é a primeira coisa da folha da prova.
4. **Número que conta.** Na folha da prova, o número sobe de zero até o valor e freia forte no fim. A unidade fica parada.
5. **Objeto vivo.** Em pelo menos uma folha, o recorte se move devagar durante a leitura.
6. **Troca por interferência, uma diferente por folha.** A troca é um tremor curto do conteúdo sobre a moldura parada, com corte seco. Nada desliza nem dissolve. Cada folha sai de um jeito; a mesma interferência nunca se repete no vídeo, se houver tipos para todas as saídas. Quando der, a saída faz o que o texto diz ("no fim do dia" apaga como TV desligando).

## Variáveis (escolha a cada vídeo, a partir do roteiro)

Todas as variáveis da Colagem, mais estas:

| Variável | Exemplos de escolha |
|---|---|
| Legenda da moldura | marca e assunto, nome da série, data, local, número do episódio |
| Contador de página | "06 / 22", "3 de 5", "pág. 4" |
| Número de folhas | 3 a 6; pode ter mais de uma afirmação, sempre seguida de prova |
| Movimento vivo | boiar, crescer devagar, girar, rolar e parar, balançar, pulsar |
| Forma da prova | número que conta, porcentagem que enche, prazo que desce, antes × depois |
| Unidade | pessoas, reais, dias, km, vezes; palavra curta |
| Ênfase da ponte | sublinhado que se desenha, bloco, círculo à mão, cor |
| Interferência de cada saída | faixas que deslocam, fatias que borram, salto de quadro, sinal fora do ar (a imagem dobra numa linha), um quadro de cor chapada |
| Fundos | 2 a 4 tons da marca; um escuro ajuda a separar a afirmação |
| Aviso | rodapé quando o número é ilustrativo |

## Regras de relação

1. **O número é verdadeiro e vem do roteiro aprovado.** Sem número verdadeiro, não use esta variante. Número ilustrativo leva aviso visível.
2. **A contagem freia.** Sobe rápido no começo e gasta o fim em poucos passos pequenos. Depois segura parada.
3. **A prova tem a maior leitura.** A folha da prova fica parada mais tempo que as outras.
4. **Só um objeto vivo por folha.** O movimento é lento e contínuo, sem mola que passa do ponto. Ele nunca disputa a leitura com o texto.
5. **A moldura nunca participa da troca.** Ela fica nítida e parada o vídeo todo. É ela que diz "isto é um documento".
6. **O contador conta algo real.** Se não há série, ele conta as folhas do próprio vídeo.
7. **A ponte e a prova falam do mesmo número.** A condição da ponte é a condição da prova ("em menos de 1 ano" → número de 1 ano).
8. **Troca curta.** A interferência dura 2 a 3 quadros na saída e 2 a 3 na entrada. Mais que isso vira efeito e cansa.
9. **Ritmo apertado.** Folhas de 1 a 2 s. O vídeo fecha em laço: a prova leva de volta ao começo.
10. **Cores só da marca.** Fundo, tinta e destaque saem dos tokens da marca ou do app. Nenhuma cor de fora (o Civitasly não tem laranja nem terracota).
11. **Objeto que se reconhece em 1 s.** Recorte de um objeto comum, atual e de frente. Se quem vê não diz o nome do objeto na hora, troque o recorte.
12. **Todos os recortes com o mesmo tratamento.** Foto e ilustração misturadas parecem soltas. Na amostra: fotos de objeto em tons de cinza, sem retícula, como recorte de jornal (o Gustavo preferiu isso à retícula e à ilustração).
13. Valem também as regras de relação da Colagem (texto vem do roteiro, uma ênfase por folha, folhas seguidas contrastam, área segura).

## Formato

- Vertical 9:16, 1080 × 1920, 24 ou 30 qps.
- Motion de texto, sem fala: 5 a 12 s, 3 a 6 folhas, em laço.
- A sequência de folhas segue o roteiro. O layout só pede que a folha em aberto venha logo antes da prova.

## Como não repetir a amostra

Antes de produzir, escreva a escolha de cada variável e o motivo, tirado do roteiro.

- Pelo menos **4 variáveis** diferentes da amostra (`MEDIDAS.md`), além do texto, do número e da imagem.
- Se só mudaram palavras, número e objeto, refaça as escolhas.

## Como conferir um vídeo novo

1. Os obrigatórios da Colagem e os 6 desta variante estão lá?
2. O número tem folha própria, logo depois de uma folha em aberto?
3. O número é verdadeiro e está no roteiro? Se é exemplo, o aviso aparece?
4. A ponte termina em aberto e a prova responde a ela?
5. A moldura fica parada e nítida em todas as trocas?
6. Só um objeto se mexe na leitura, devagar?
7. Pelo menos 4 variáveis diferem da amostra, com motivo no roteiro?
8. Cada saída usa uma interferência diferente?
9. Todas as cores estão nos tokens da marca? Cada objeto se reconhece em 1 s?
