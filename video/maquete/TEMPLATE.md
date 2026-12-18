# Maquete: a lógica do modelo

O roteiro vem da skill de conteúdo. Este arquivo fixa só a lógica visual: o que tem que existir, o que pode variar e como as partes se ligam.
Os valores medidos na referência ficam em `replica/NOTAS.md`. Eles são um exemplo, não regra.

## O que faz um vídeo ser "Maquete"

A ideia vira um mundo em miniatura. A câmera passeia por ele num plano só, do contexto até a consequência.

## Elementos obrigatórios

| # | Elemento | Regra | Na referência |
|---|---|---|---|
| 1 | Base | O mundo cabe numa base finita, com espessura visível. Ela flutua sobre um fundo chapado, sem horizonte. | tabuleiro em camadas sobre ciano |
| 2 | Acabamento de brinquedo | Formas simples, quinas redondas, uma cor chapada por objeto, sem textura realista. A lente longa reforça a miniatura. | plástico fosco, campo de 22° |
| 3 | Peça-herói | O objeto que carrega a ideia. É o maior, tem cor exclusiva e fica no centro do interesse. | tubo rosa em anel |
| 4 | Protagonista | Um boneco que vive a consequência. Cabeça grande, legível de longe. | menino de boné |
| 5 | Ação | Algo muda ou se move dentro do mundo. A câmera mostra a ação; o texto não a explica. | bala dá a volta no tubo |
| 6 | Plano único | Sem corte. A câmera nunca para: gira e aproxima. | órbita mais aproximação, 7 s |
| 7 | Fala | Legenda que entra palavra por palavra, sincronizada com a voz. | branca, traço escuro |
| 8 | Selos | Nomes de 1 ou 2 palavras sobre a cena, um por vez. O último fecha a ideia. | CANO CURVO, 180°, ACERTA? |

## O que é variável

| Variável | Exemplos |
|---|---|
| Lugar | cidade, bairro, rua, campo, praia, interior de uma casa |
| Hora e clima | manhã, noite, chuva, neblina (mudam a luz e a cor do fundo) |
| Entorno | prédios, casas, árvores, carros, caminhões, pessoas, animais |
| Peça-herói | qualquer objeto da ideia: buraco, poste, faixa, ônibus, cano |
| Protagonista | quem é, roupa, pose, expressão |
| Paleta | livre, desde que siga as regras de contraste abaixo |
| Forma da base | quadrada, redonda, recortada; camadas de terra, água ou asfalto |
| Caminho da câmera | sentido do giro, altura, onde termina |
| Selos | quantos, quais palavras, qual cor para cada função |
| Duração | segue a voz |

## Regras que ligam as partes

1. **A câmera segue a fala.** Em cada frase, a câmera vai para o que a frase cita.
2. **Do contexto à consequência.** O vídeo começa com o mundo inteiro e termina perto do protagonista ou do resultado.
3. **A ação cai na palavra.** A mudança no mundo acontece no quadro em que a voz a nomeia.
4. **O selo nomeia o que está na tela.** Ele aparece junto com a coisa que nomeia e some quando a câmera sai dela.
5. **Cor tem função.** Cada função de selo tem uma cor (por exemplo: nome, número, pergunta) e a cor se repete no vídeo todo.
6. **Contraste em dois níveis.** Peça-herói e selos destacam; fundo e entorno ficam mais calmos.
7. **Nada cobre o essencial.** Selo e legenda nunca cobrem o protagonista nem a peça-herói. Só a própria ação pode cobrir a peça-herói, por um instante (um carro que passa por cima). Prédio e árvore no caminho da câmera saem da cena.
8. **O entorno só dá contexto.** Ele diz onde a cena está e não disputa atenção com a peça-herói.

## Formato fixo

- Vertical 1080 × 1920, 30 fps.
- A maquete ocupa a faixa de cima (cerca de 20% a 67% da altura) e pode cortar nas laterais.
- A legenda fica numa faixa livre abaixo da maquete (cerca de 64% da altura), centrada, com 1 a 3 palavras por vez.
- A frase da legenda é montada inteira e centrada. As palavras aparecem no lugar delas, e a nova entra com um pulo curto.
- Os selos ficam no alto e entram com mola: crescem, passam um pouco do tamanho e voltam. Saem num corte seco.
- Os selos ficam no máximo 2 s e nunca aparecem dois ao mesmo tempo.
- Movimento contínuo: em nenhum quadro a cena fica parada.

## Como montar um vídeo

1. Pegue o roteiro da skill de conteúdo. Marque as falas, a ação e as 2 ou 3 palavras-chave.
2. Defina as variáveis: lugar, hora, entorno, peça-herói, protagonista.
3. Monte a base e o entorno com as peças de `motor/maquete.js`. Ponha a peça-herói no centro e o protagonista junto dela.
4. Para cada fala, escolha o ponto da cena que a câmera visita. O último ponto é o protagonista ou a consequência.
5. Ponha a ação no quadro da palavra que a descreve (tempos da voz por `video/transcricao`).
6. Converta as palavras-chave em selos e dê uma cor para cada função.
7. Confira as 8 regras acima quadro a quadro.

## Limites conhecidos

- A réplica da referência parou em SSIM 0,744 no quadro 1. O objetivo mudou de clonar para entender.
- A curva da câmera não foi medida. O ajuste automático (`replica/ajusta.py`) não mudou o azimute.
