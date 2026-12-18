# Tela dividida: a montagem, tirada da réplica

Fonte dos números: a réplica em `replica/` (Raea, `replica.tsx`). A v3 bate com o template assim:

- Metade de cima: 35,2 dB PSNR e 0,973 SSIM, na média dos 192 quadros.
- Painéis refeitos: 23,6 dB.
- Trechos copiados do template: 41,1 dB.

Detalhe em `replica/metricas/` e `replica/medidas.md`. Todo número aqui foi medido no template. Onde diz "a olho", não foi.

## Unidades

- Posições e tamanhos em px do template (540 x 960). No canvas 1080 x 1920, multiplique por 2.
- Tempo em quadros a 24 qps; quadro 0 = início. 24 quadros = 1 s.

## Estrutura

- A tela fica dividida em y = 480, sem linha nem margem.
- Metade de cima (0–479): a prova. Ela troca por corte seco.
- Metade de baixo (480–959): o rosto, num take contínuo, com a legenda queimada por cima.
- O rosto nunca corta. Só a metade de cima muda.

## Camadas

Metade de cima, de baixo para cima:

1. Prova: foto ou vídeo de produto/marca, preenchendo 540 x 480 (corte central).
2. Painel escuro, só nos trechos de número e de final:
   - fundo rgb(13,14,17);
   - quatro cantos em L;
   - número com sublinhado, ou a pílula final.
3. Pílula de título: duas caixas brancas, fixas sobre o painel e as primeiras provas.

Metade de baixo:

1. Take do rosto. O cabelo encosta na divisa, os olhos ficam perto de y 580 e o queixo perto de y 700 (a olho).
2. Legenda: 1 a 3 palavras, centrada, faixa y 756–778, sobre o peito.

## Paleta

| Papel | Cor |
|---|---|
| Fundo do painel | rgb(13,14,17) |
| Cantos em L | rgb(100,98,80) |
| Número | rgb(234,231,229) |
| Sublinhado do número | rgb(248,214,95) |
| Legenda | rgb(241,233,62) com sombra escura logo abaixo |
| Pílula de título | caixa branca #fff, texto #0b0b0c |
| Pílula final | rgb(26,30,36), texto rgb(232,232,232) |

São duas cores de destaque amarelas: o sublinhado é mais quente que a legenda.

## Fontes

| Papel | Fonte | Medida |
|---|---|---|
| Número | Inter 800, algarismos tabulares (o "1" tem pé) | 90,25 px, letter-spacing -4 px, caixa de x 63 a 480 |
| Pílula de título | Inter 700 | 28,5 px, linha de 40 px |
| Legenda | sans negrito amarela (hipótese: Inter 700, ~30 px; maiúscula de 22 px) | palavra-chave em serifa itálica ("ninguém", "lembra", "atitude") |
| Pílula final | monoespaçada (hipótese: JetBrains Mono 500, 30 px) | maiúscula de 23 px |

## Geometria

- Cantos em L: 22 x 22 px, traço 2 px, cantos em (28,103), (490,103), (28,394), (490,394).
- Número: topo da maiúscula em y 212, base da vírgula em y 301, centro x ≈ 271.
- Sublinhado: y 305–309 (5 px), sob o valor ("1,4"), centro x 269, largura final 208–212 px.
- Pílula de título, com raio 12:
  - linha 1: x 153,5, y 347,5, 230,5 x 44;
  - linha 2: x 122,7, y 388,5, 292 x 42,3.
  - A caixa de cada linha tem a largura do texto dela, mais ~15 px de cada lado. As duas se sobrepõem.
- Pílula final: cápsula de ~148 x 84 px em x 197, y 125, texto centrado.

## Curvas

- **Entrada do painel** (quadros 0–2):
  - Número: opacidade 0,36 → 0,68 → 1, com deslocamento de 16 → 8 → 0 px para cima e blur de 3 px até 0.
  - Cantos: entram fracos e borrados em 0–1 e firmam em 2.
- **Contagem**: o valor mostrado por quadro é:
  - 0–3 "0,0"; 4–5 "0,1"; 6 "0,4"; 7 "0,7"; 8 "1,2"; 9 "1,3"; 10+ "1,4".
  - Isso dá entrada e saída lentas, em ~7 quadros. Com algarismos tabulares, o número não treme.
- **Zoom lento do número**: escala 1 + 0,00068 · quadro (cerca de +4 % em 2,4 s).
- **Soco**: no quadro 13 o número fica 4,2 % maior por um quadro só, logo antes do sublinhado.
- **Sublinhado**: cresce do centro. Largura por quadro: 4, 24, 69, 130, 204 px (quadros 14–18), depois 208 e acompanha o zoom.
- **Legenda**: entra com pop de escala 0,85 → 0,91 → 1 em 3 quadros. Sai por corte seco quando a próxima entra.
- **Pílula final**: escala 1,12 → 1,015 → 1 em 3 quadros.
- **Última prova**: escurece de brilho médio 57 para 34 antes do painel final.

## Linha do tempo (quadros)

| Quadros | Cima | Legenda (baixo) |
|---|---|---|
| 0–57 | painel: número conta até "US$ 1,4 bi", sublinhado em 14–18 | 0–12 "Chegou a valer"; 13–49 sem legenda; 50–60 "dólares" |
| 58–81 | prova 1: lata da marca, com movimento | 61–71 "É a Liquid"; 72–82 "Death" |
| 82–116 | prova 2: vídeo de reunião ("publicidade"), movimento leve | 83–98 "O fundador vinha"; 99–118 "da publicidade e" |
| 117–137 | prova 3: garrafa de concorrente sobre fundo de duas cores | 119–133 "percebeu que *ninguém*"; 134–149 "*lembra* de marca" |
| 138–158 | prova 4: garrafa de concorrente, imagem parada | 150–160 "de água" |
| 159–184 | prova 5: vídeo de caveiras, câmera andando, escurece | 161–174 "então ele vendeu"; 175–186 "a *atitude*" |
| 185–191 | painel final: pílula "NOME" | 187+ "3 lições" |

A pílula de título fica de 0 a 119 e sai seca no quadro 120.

## Regras de edição tiradas da linha do tempo

- O número falado vira o painel, e a legenda some enquanto ele está na tela (13–49). O número não aparece duas vezes.
- O corte da prova vem 1 a 4 quadros antes da legenda que nomeia a coisa (58 → 61, 82 → 83, 159 → 161).
- Cada prova dura 21 a 35 quadros (0,9 a 1,5 s). O painel de abertura dura 58 quadros (2,4 s).
- A prova é a coisa nomeada: a marca, o concorrente, a ideia ("atitude" → caveiras). Não é ilustração genérica.
- O título fica fixo nos primeiros 5 s, sobre o painel e as primeiras provas. Depois a prova fica limpa.
- No fim, a prova escurece e entra o painel escuro com uma pílula só: o pedido ("NOME").
- A legenda tem 1 a 3 palavras. Uma palavra-chave por frase vai em serifa itálica.

## Conceito (o que levar para outros vídeos)

**A ideia:** quem fala conta; a metade de cima prova. O rosto dá confiança e ritmo. A prova dá o "é verdade".
O vídeo funciona porque a pessoa nunca precisa imaginar: toda coisa citada aparece na hora em que é dita.

**Quando usar:** história real com objetos, marcas, números ou lugares que existem e podem ser mostrados.
Não serve para dica, opinião ou conceito abstrato: sem coisa concreta, a metade de cima vira desenho de ideia (foi o erro dos quadros recusados).

**Princípios que valem fora deste template:**

1. **Uma prova por ideia, no tempo da fala.** A imagem entra 1 a 4 quadros antes da palavra que a nomeia. Nunca depois.
2. **Prova é a coisa, não a ilustração.** Foto do produto, do concorrente, do lugar, do número. Em ideia abstrata, a imagem mais concreta que a carrega ("atitude" → caveiras).
3. **Um canal por informação.** O número falado vira o painel e some da legenda. Nada aparece duas vezes ao mesmo tempo.
4. **Abrir com o dado mais forte, em movimento.** O número conta até o valor em ~0,4 s e ganha um sublinhado. É o gancho visual do primeiro segundo.
5. **Âncora de contexto só no começo.** O título fixa o assunto nos primeiros 5 s e sai. Depois a prova fica limpa.
6. **Ritmo de corte rápido e regular.** Prova a cada 0,9–1,5 s; legenda de 1–3 palavras com pop de 3 quadros.
7. **Um gesto de destaque por vez.** Uma palavra itálica por frase, um sublinhado por número, um soco de escala num quadro só.
8. **Fim escuro e simples.** A última prova escurece e entra um painel com um pedido só.

**O que pode variar sem quebrar o modelo:** cores, fontes, título, número, quantidade e tipo de provas, duração total, texto do pedido.
**O que não pode variar:** divisa fixa, rosto contínuo, prova concreta na palavra, corte seco, um destaque por vez.

**Correção da REFERENCIA.md:** o título não fica o vídeo inteiro; sai no quadro 120 (5 s). O número começa em 0,0, não em 0,1.

## Parâmetros para trocar o conteúdo

1. Título da pílula: 2 linhas curtas (até ~18 caracteres cada).
2. Número de abertura: prefixo, valor final, unidade e o trecho que leva o sublinhado.
3. Lista de provas: arquivo, quadro de entrada e tipo (vídeo com movimento ou foto parada).
4. Lista de legendas: texto, quadro de entrada e palavra em itálico.
5. Texto da pílula final.
6. Take do rosto, com o corte que põe o cabelo na divisa.

## O que não foi medido

- A foto muito escura sob o painel (variação de 2–4 níveis). A réplica usa cor lisa.
- A fonte exata da legenda e da serifa itálica.
- Movimento das provas (zoom, pan): na réplica elas vêm do próprio template.
- O áudio.
