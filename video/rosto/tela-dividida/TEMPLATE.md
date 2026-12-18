# Tela dividida: a lógica

Este arquivo fixa a lógica do modelo, não a aparência. Provas, cores, fontes, número de abertura, pedido final e ritmo mudam a cada vídeo. O que não muda são os elementos obrigatórios e as relações entre eles.

- O roteiro vem sempre da skill `gestao-de-conteudo`. A Tela dividida serve a vídeos **com rosto** que contam uma história real: marca, pessoa, lugar, número, caso.
- Como a amostra resolveu cada escolha, com números: `MEDIDAS.md`. É um exemplo, não um molde.

## A ideia em uma frase

Quem fala conta, a outra metade prova. Toda coisa citada aparece na hora em que é dita, então quem assiste nunca precisa imaginar.

## Elementos obrigatórios

Sem qualquer um destes, não é Tela dividida.

1. **Divisa fixa.** A tela fica dividida em duas metades do começo ao fim. A divisa não se move.
2. **Rosto contínuo.** Uma metade mostra a pessoa falando num take sem corte visível. Ela nunca sai.
3. **Prova concreta na outra metade.** Foto ou vídeo da coisa que a fala nomeia: o produto, o lugar, a pessoa, o documento, o número.
4. **Troca de prova por corte seco.** Uma prova sai e a próxima entra no mesmo quadro, sem transição.
5. **Abertura com o dado mais forte, em movimento.** O primeiro segundo mostra o número ou fato mais forte da história, animado (contagem, sublinhado).
6. **Âncora de contexto só no começo.** Um título curto diz o assunto nos primeiros segundos e sai.
7. **Legenda curta sobre o rosto.** Uma a três palavras por vez, com uma palavra destacada por frase.
8. **Fecho com um pedido só.** A última prova escurece ou para, e entra um painel com uma única ação.

## Variáveis (escolha a cada vídeo, a partir do roteiro)

| Variável | Exemplos de escolha |
|---|---|
| Lado da prova | em cima (amostra), em baixo, à esquerda num formato horizontal |
| Proporção das metades | metade e metade, 60/40 |
| Tipo de prova | foto de produto, vídeo do lugar, print, documento, gráfico real, mapa, foto de arquivo |
| Prova com movimento | vídeo, foto com zoom lento, foto parada |
| Dado da abertura | valor, quantidade, data, distância, porcentagem; como ele anima |
| Painel de número e de fecho | cor, cantos, moldura, textura |
| Título | texto e forma (pílula, tarja, faixa) |
| Destaque da legenda | itálico, cor, peso, sublinhado |
| Pedido do fecho | nome, palavra para comentar, salvar, seguir |
| Paleta e fontes | da marca ou do assunto |
| Ritmo | tempo da fala |

## Regras de relação

1. **Tudo na prova vem da fala.** Cada prova mostra uma coisa que a fala nomeia. Não se mostra o que não foi dito.
2. **A prova chega antes da palavra.** O corte vem até 4 quadros antes da palavra que nomeia a coisa. Nunca depois.
3. **Prova é a coisa, não a ilustração.** Em ideia abstrata, use a imagem mais concreta que a carrega ("atitude" vira caveiras), nunca desenho de conceito.
4. **Um canal por informação.** O número falado vai para a prova ou para a legenda, nunca para os dois ao mesmo tempo.
5. **Um destaque por vez.** Uma palavra destacada por frase, um sublinhado por número, um gesto de escala num quadro só.
6. **Ritmo regular.** Cada prova dura entre 0,9 e 1,5 s. A abertura pode durar mais (até ~2,5 s).
7. **O título sai cedo.** Ele some antes do primeiro terço do vídeo, e a prova fica limpa.
8. **A legenda não cobre o rosto.** Ela fica sobre o peito ou na divisa, nunca sobre olhos ou boca.
9. **Área segura.** Nada importante no quarto de baixo da tela (interface do Reels) nem encostado na direita.

## Formato

- Vertical 9:16, 1080 × 1920, 24 ou 30 qps.
- Duas metades fixas; prova numa, rosto na outra.
- Uma prova a cada 0,9 a 1,5 s de fala.
- Duração: o que o roteiro pede (a amostra tem 8 s de um vídeo maior).

## Quando não usar

Dica, opinião ou conceito sem coisa concreta para mostrar. Sem prova real, a metade vira desenho de ideia (foi o erro dos quadros recusados). Para esse caso, use o Explicador.

## Como não repetir a amostra

Antes de produzir, escreva a escolha de cada variável e o motivo, tirado do roteiro.

- Pelo menos **4 variáveis** diferentes da amostra (`MEDIDAS.md`), além do texto e das provas.
- Não use a marca, o produto, as imagens nem o painel escuro com cantos da amostra sem motivo do roteiro.

## Como conferir um vídeo novo

1. Os 8 elementos obrigatórios estão lá?
2. Cada prova mostra uma coisa nomeada na fala, e chega antes da palavra (regras 1 e 2)?
3. Alguma informação aparece em dois canais ao mesmo tempo (regra 4)?
4. Alguma prova dura mais de 1,5 s fora da abertura?
5. Algum texto no quarto de baixo ou encostado na direita?
6. O ritmo foi julgado com voz? Sem voz, corte de 1 s parece corrido. Sem fala gravada, use a Kokoro (`trecho-civitasly/voz.py`) só para conferir.

## Por que funciona

- **O rosto dá confiança e ritmo; a prova dá o "é verdade".**
- **Ninguém precisa imaginar.** A imagem chega com a palavra, então a atenção não se divide entre ouvir e visualizar.
- **O gancho é um fato, não uma promessa.** O número animado no primeiro segundo já entrega valor.
- **Corte seco e regular segura o olho** sem cansar: muda sempre, mas no mesmo passo.
