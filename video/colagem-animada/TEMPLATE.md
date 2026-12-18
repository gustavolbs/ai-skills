# Colagem animada (32): a montagem, tirada da réplica

Fonte dos números: a réplica em `replica/` (Raea). Ela bate com a referência a 28,85 dB PSNR e 0,948 SSIM na média dos 120 quadros (`replica/metricas-v5.txt`).
Não está igual. A réplica parou aqui de propósito (Gustavo, 18/12: entender a estrutura e extrair conceitos, não clonar).
Todo número abaixo foi medido na referência, salvo onde diz "estimado".

## Unidades

- Posições e tamanhos em pixels da referência (288 x 512). No canvas 1080 x 1920, multiplique por K = 3,75.
- Tempo em "arquivo": arquivo = quadro + 1, a 24 qps. Arquivo 24 = 1 s.
- Tamanho de fonte = `font-size` em px da referência.

## Camadas (de baixo para cima)

1. Fundo chapado da cena (troca a cada cena).
2. Conteúdo da cena: recorte vivo, palavras, número, sublinhado. Só esta camada sofre a transição.
3. Guias: linha horizontal clara em y 232,1–234,4 e vertical clara em x 144–146. Ao lado de cada uma, uma linha escura fraca (sombra de dobra).
4. Cabeçalho: legenda mono à esquerda ("MARCA - ASSUNTO") e contador de página à direita ("06 / 22"), topo em y 73,1, 7,9 px. O contador sobe 1 a cada cena.
5. Marcas de corte em L nos cantos do retângulo (30,6; 95) a (257,75; 382), braços para fora, cor da tinta.

Guias, cabeçalho e marcas ficam nítidos durante a transição. A "folha" fica; só o conteúdo treme.

## Paleta

| Papel | Cor |
|---|---|
| Fundo escuro | `#211f19` |
| Fundo bege | `#dfd6c9` |
| Fundo laranja | `#ef5d24` |
| Destaque (palavra no escuro ou no bege) | `#ff5821` |
| Sublinhado | `#ff550f` |
| Tinta sobre bege | `#180f06` |
| Tinta sobre laranja (número) | `#060606` |
| Creme (texto sobre escuro) | `#ede8e3` |
| Guia clara | branco 20–22 % |
| Guia escura | preto 5 % |

Ordem das cenas: bege, escuro, bege, laranja. O fundo bege da referência é chapado; as "faixas" vistas antes eram ruído do codec.

## Fontes

| Papel | Fonte | Medida |
|---|---|---|
| Palavra principal | Anton (OFL) | caixa-alta; 67,5 px (NUNCA), 57 px (VISTO), 54 px (ANTES.), 75 px (1 ANO,), 71,2 px (número). Espaço entre letras -0,7 px |
| Ligação | Instrument Serif Italic (OFL) | minúscula; 38,7 px ("Em menos de"), 32,6 px ("usuários"), 22,4 px ("a marca soma:") |
| Cabeçalho e rodapé | mono regular | caixa-alta, 7,9 px no cabeçalho, 7,3 px no rodapé ("NÚMERO DE EXEMPLO") |

Margem esquerda do texto: x ≈ 18,5 (Anton) e x ≈ 20–22 (itálica).

## Curvas

- **Letra de entrada (Anton)**: igual à Colagem simples. Com `dt = t - t0`: opacidade `1 - 2^(-2·dt)`, deslocamento para baixo `36 · 2^(-2·dt)` px, desfoque `4 · 2^(-2·dt)` px. Intervalo entre letras: 0,7 a 1,1 quadro.
- **Palavra itálica que sobe**: deslocamento `40 · 0,55^dt` px, sem fade, atrás de uma linha de corte logo abaixo da base. A linha some quando a última palavra firma. Intervalo entre palavras: 1,4 a 2 quadros.
- **Sublinhado**: cresce da esquerda, 6 px de altura. Largura por arquivo (53–61): 0, 2, 25, 61, 151, 211, 246, 250, 251 px.
- **Anel (recorte que boia)**: entra de baixo, 30 → 18 → 10 → 6 → 3 → 1 → 0 px (arquivos 6–12), com fade em 3 quadros e desfoque 6 → 0 em 4. Depois cresce devagar, sem parar: escala `1 + 0,0016` por quadro.
- **Moedas**: entram rolando da direita, 150 → 60 → 18 → 4 → 0 px (arquivos 76–80), fade em 2 quadros. Depois quase paradas.
- **Contador**: valor por arquivo (75–87): 0, 0, 7, 43, 85, 96, 104, 109, 115, 117, 118, 119, 120. Desacelera forte. A unidade ("MIL") fica parada; o número borra na vertical enquanto conta.
- **Transição (o glitch)**: o conteúdo é cortado em 11 fatias horizontais. As fatias claras (y 8–59, 95–148, 185–235, 257–308, 351–399, 433–497) borram na horizontal e ganham brilho ×1,036. As fatias escuras entre elas borram ~1/3 disso. Tudo desloca 2 a 16 px para a esquerda.
  - Desfoque das fatias claras (σ, px): 4,5 no primeiro quadro de saída, 6 no último; 11 no primeiro de entrada, 3–4 no segundo, 0 no terceiro.
  - Cada transição repete um quadro: 1≈2, 48≈49, 51≈52, 71≈72, 118≈119. O tremor "trava" um quadro.
  - Saída: 3 quadros. Entrada: 2 a 3 quadros. Sem deslizar, sem fade.

## Linha do tempo (arquivos)

| Arquivos | Cena | O quê |
|---|---|---|
| 1–3 | A, bege, "05" | Fim da cena anterior (o vídeo é um laço): "À MARCA / LANÇA / um recurso" + busto no disco. Saída por glitch. |
| 4 | B, escuro, "06" | Corte seco. |
| 4,3–7,9 | B | "NUNCA" em creme, letra a letra. |
| 6–12 | B | Anel entra de baixo e firma; depois boia até a saída. |
| 15,5–18,9 | B | "VISTO" em destaque. |
| 27–32,1 | B | "ANTES." em creme. |
| 33–47 | B | Leitura (0,6 s). Só o anel se mexe. |
| 48–50 | B | Saída por glitch. |
| 51–54 | C, bege, "07" | Entrada por glitch. |
| 50,5–53,6 | C | "Em menos de" sobe, palavra a palavra. |
| 53–61 | C | Sublinhado cresce. |
| 56,8–60,4 | C | "1 ANO," em destaque, letra a letra, sobre o sublinhado. |
| 62,2–65,2 | C | "a marca soma:" sobe. |
| 66–70 | C | Leitura (0,2 s). |
| 71–74 | C | Saída por glitch. |
| 75–77 | D, laranja, "08" | Entrada por glitch. |
| 75–87 | D | Contador "+0 MIL" até "+120 MIL". |
| 76–80 | D | Moedas entram rolando. |
| 96,8–100 | D | "usuários" sobe. |
| 111–112 | D | Rodapé mono "NÚMERO DE EXEMPLO" aparece. |
| 100–117 | D | Leitura (0,7 s). |
| 118–120 | D | Saída por glitch (laço para a cena A). |

Ritmo: cenas curtas (47, 24 e 46 quadros). Montagem rápida, leitura curta, número como clímax.

## Parâmetros (o que trocar com o nosso conteúdo)

| Parâmetro | Na referência | Regra |
|---|---|---|
| Cabeçalho | "MARCA - APP DE FOCO" | marca e assunto, mono, até ~20 caracteres |
| Contador de página | "05 / 22" a "08 / 22" | sobe 1 por cena |
| Frase da cena B | "NUNCA / VISTO / ANTES." | 3 linhas curtas, a do meio em destaque |
| Recorte vivo | anel, moedas | objeto nosso, P&B, CC0 ou domínio público, sem fundo |
| Frase da cena C | "Em menos de / 1 ANO, / a marca soma:" | itálica + destaque com sublinhado + itálica que puxa o número |
| Número | "+120 MIL" + "usuários" | número VERDADEIRO do roteiro aprovado; unidade fixa |
| Rodapé | "NÚMERO DE EXEMPLO" | aviso quando o número é ilustrativo |
| Cores | escuro / bege / laranja | três tons da marca: escuro, papel, destaque |
| Início de cada palavra | tabela acima | a próxima palavra começa quando a anterior acaba |

Fixos do modelo: guias, cabeçalho, marcas de corte, curvas, margem esquerda, glitch por fatias, corte seco.

## Conceito (o que levar para outros vídeos)

**A ideia:** uma página de revista que vira sozinha. Cada cena é uma página numerada ("06 / 22"), com uma frase de impacto e um objeto que se mexe. A história fecha num número grande que conta até o valor final.

**Quando usar:** prova de resultado. Há um número verdadeiro (clientes, tempo, valor) e uma frase que o prepara. Cabe em 3 a 4 cenas, 5 s.
Não serve sem número verdadeiro, nem para tutorial ou história com personagem.

**Princípios que valem fora deste template:**

1. **A página é fixa; o conteúdo troca.** Guias, cabeçalho, contador e marcas de corte nunca se mexem. Isso dá a sensação de "documento" e liga as cenas.
2. **O contador de página promete uma série.** "06 / 22" diz ao olho que há mais. É um gancho visual barato.
3. **Uma frase por cena, uma palavra de destaque.** Igual à Colagem simples: grito condensado + sussurro itálico, um destaque de cor.
4. **O objeto nunca para.** Enquanto o texto segura, o recorte boia, cresce ou rola devagar. A cena parada continua viva sem roubar a leitura.
5. **O número é o clímax e conta.** Sobe rápido e freia forte (0 a 120 em 12 quadros, os últimos 5 quadros sobem só 5). A unidade fica parada para o olho ancorar.
6. **A frase prepara o número.** "Em menos de 1 ANO, a marca soma:" termina em dois-pontos e a cena corta. O número responde na cena seguinte.
7. **Transição é um tremor, não um deslize.** Glitch por fatias horizontais, com um quadro repetido, em 3 quadros. Rápido e com cara de impressão, sem cara de slide.
8. **Ritmo apertado.** Leitura de 0,2 a 0,7 s por cena. O vídeo inteiro é um laço de 5 s.
9. **Honestidade no número.** Se o número é ilustrativo, o rodapé diz isso.

**O que pode variar sem quebrar o modelo:** cores (escuro + papel + destaque da marca), textos, número e unidade, objeto do recorte, número de cenas (3 a 5), duração da leitura.
**O que não pode variar:** página fixa com cabeçalho e contador, grito + sussurro, um destaque por frase, objeto em movimento lento, número que conta e freia, glitch por fatias com corte seco.

## O que a réplica ainda não reproduz

- Média 28,85 dB. Por cena: A 28,3; B 28,3; C 29,3; D 29,2 dB. Piores quadros: 117, 79, 102, 114 (~26 dB), todos borda de letra Anton.
- Bordas das letras Anton: meio pixel de diferença (o Raea arredonda texto para pixel inteiro; outra sessão achou que `rotate(0.01deg)` na letra desliga isso, não testado aqui).
- Borrão vertical do número enquanto conta (arquivos 77–87): a réplica troca o número sem borrão.
- Entrada da cena A (arquivos 1–3) e desfoque das fatias de entrada: estimados a partir de 5 quadros medidos (48, 50, 52, 73, 119).
- Moedas depois de firmar: a referência deriva 1–2 px; a réplica fica parada.
