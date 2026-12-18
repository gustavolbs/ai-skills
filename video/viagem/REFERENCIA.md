# Viagem (modelo 24): referência desmontada

Fonte: `viagem.mp4` da página combo.brandsdecoded.com.br (pasta `assets/combo/motion2/`), 5 s, 288 x 512, 24 quadros por segundo. Visto quadro a quadro em 18/12/2026, sem som. O arquivo ficou fora do repositório. **Nada dela é copiado:** veículo, marca, texto e cidade são nossos.

## O que define o modelo

**Uma jornada com um marcador de progresso.** O veículo fica parado no mesmo ponto da tela; o mundo passa por trás. Uma barra no topo diz quanto do caminho já foi feito. O vídeo termina na chegada.

## Composição (1080 x 1920, medida na referência e escalada)

| Faixa | Altura | O que tem |
|---|---|---|
| Barra de progresso | y 290 a 350 | rótulo pequeno em caixa alta e monoespaçado ("NA ESTRADA") à esquerda, porcentagem à direita; linha cheia até o veículo, tracejada depois; ícone do veículo marca o ponto |
| Título | y 480 a 650 | duas linhas, letra grotesca pesada em caixa alta; 1ª linha escura, 2ª na cor de destaque |
| Céu | até y 1080 | fundo claro chapado, sol grande na cor de destaque, nuvens como fileira de bolhas no horizonte |
| Faixa 1 | y 1120 a 1280 | cor forte chapada, árvores redondas em silhueta |
| Estrada | y 1290 a 1580 | quase preta, faixa central tracejada clara |
| Faixa 2 | y 1590 até o fim | mesma cor forte, cerca de postes verticais |

O veículo ocupa uns 60% da largura, à esquerda do centro, sobre a estrada. Ele **não sai do lugar**.

## Ritmo e movimento (quadros a 24 por segundo)

1. **Título:** palavra por palavra, cada uma sobe de trás de uma linha invisível (máscara). Uma palavra a cada 3 a 4 quadros. A 2ª linha começa quando a 1ª termina. Pronto em uns 20 quadros (0,8 s) e **fica parado** até sair.
2. **Saída do título:** perde a cor e some em uns 4 quadros (q72 a q76). Sem deslizar.
3. **Mundo:** passa da direita para a esquerda o tempo todo, em camadas com velocidades diferentes (paralaxe): cerca e faixa da estrada mais rápidas, árvores no meio, sol e nuvens quase parados.
4. **Veículo:** balança de leve (1 a 2 px), rodas giram, fumacinha atrás. Nenhum outro movimento.
5. **Barra:** sobe sem parar de 0% a 99% em 5 s, com o ícone do veículo andando junto.
6. **Chegada:** a cidade entra pela direita (q76), a placa de boas-vindas desliza e assenta (q80 a q92). No último quadro, a porcentagem vira a sigla do destino e uma palavra curta ("CHEGAMOS.") entra inclinada, como carimbo.

## Traço e cor

- Vetor chapado, sem contorno, sem degradê, sem sombra projetada. Formas geométricas simples (círculo, retângulo de canto redondo).
- Quatro cores: fundo creme (#EEE5D2), destaque laranja, azul forte (#142FA6) e quase preto. O destaque aparece no sol, no veículo e na 2ª linha do título.
- Leve granulado sobre tudo (textura de impressão).

## Transição

Não há corte. A cena é uma só, e o cenário muda **por dentro** (sol dá lugar à cidade). Para vídeo longo, a troca de trecho deve ser o mundo que muda atrás do veículo, não um corte.

## Para o Civitasly

- Cores da marca (brand v2, `~/WORK/deedscope/packages/design-tokens/src/index.ts`): papel, verde-floresta, ardósia, sálvia, dourado e tinta. Sem vermelho, rosa ou terracota.
- Letra: DM Serif Display no título, DM Sans no resto.
- Diferença das regras do Tipográfico: o título palavra por palavra cabe aqui porque é curto (até 6 palavras) e fica parado depois. Frase longa entra inteira.
