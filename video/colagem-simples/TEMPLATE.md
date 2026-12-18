# Colagem simples (31): a montagem, tirada da réplica

Fonte dos números: a réplica em `replica/` (Raea). Ela bate com a referência a 34,28 dB PSNR e 0,974 SSIM na média dos 120 quadros (`replica/metricas-v15.txt`).
Todo número aqui foi medido na referência, não estimado.

## Unidades

- Posições e tamanhos em pixels da referência (288 x 512). No canvas 1080 x 1920, multiplique por K = 3,75.
- Tempo em "arquivo": arquivo = quadro + 1, a 24 qps. Arquivo 24 = 1 s.
- Tamanho de fonte = `font-size` em px da referência.

## Camadas (de baixo para cima)

1. Fundo chapado da cena.
2. Guias: uma linha horizontal clara em y 232–234,4 e uma vertical clara em x 144–146. Ao lado de cada uma, uma linha escura bem fraca (sombra de dobra).
3. Marcas de corte em L nos cantos do retângulo (30,6; 83,85) a (257,75; 380,4). Braço de 12 px, traço de 3 px no canvas 1080, cor da tinta, braços para fora.
4. Recorte de foto (busto), parado.
5. Bloco de cor atrás da palavra-chave (só cena C).
6. Texto: linha condensada, ligação itálica, carimbo.

As cenas mudam por corte seco. A cena inteira (camadas 3 a 6) sai junta para a esquerda.

## Paleta

| Papel | Cor |
|---|---|
| Fundo laranja | `#ef5d24` |
| Fundo bege | `#dfd6c9` |
| Bloco e destaque | `#fb581c` |
| Tinta | `#140f08` |
| Creme (palavra de destaque sobre laranja) | `#ece3da` |
| Guia clara | branco 18–25 % |
| Guia escura | preto 4–7,5 % |

## Fontes

| Papel | Fonte | Medida |
|---|---|---|
| Palavra principal | Anton (OFL) | caixa-alta; 67,9 px em duas linhas, 53,1–53,5 px na linha de destaque, 100 px no bloco. Espaço entre letras -0,7 px nas linhas de 67,9 px |
| Ligação | Instrument Serif Italic (OFL) | minúscula; 28 px na frase, 44 px no "é", 63 px no "conheça" |
| Carimbo | mono negrito | caixa-alta, 12,3 px |

Margem esquerda do texto: x ≈ 18. Entre linhas de 67,9 px, o topo da maiúscula avança 63 px (≈ 0,93 do tamanho).

## Curvas

- **Letra de entrada (Anton)**: cada letra tem seu início `t0`. Com `dt = t - t0`:
  - opacidade = `1 - 2^(-2·dt)`;
  - deslocamento para baixo = `36 · 2^(-2·dt)` px.
  - Em 3 quadros a letra está a 98 %.
  - Intervalo entre letras: 1 a 1,2 quadro.
- **Palavra no bloco**: mesma curva, mas mais lenta: deslocamento `40 · 2^(-dt)`. Intervalo entre letras de 0,8 a 1,4 quadro.
- **Ligação que sobe ("conheça")**: deslocamento `40 · 0,55^dt` px, sem fade. Uma máscara corta tudo abaixo de y 207 até a última letra firmar (arquivo 115).
- **Ligação curta ("é")**: só fade linear em 3 quadros.
- **Carimbo**: escala 1,8 → 1,46 → 1,17 → 0,935 → 0,94 → 0,97 → 1, um valor por quadro. Opacidade 0,1 → 0,3 → 1 nos três primeiros quadros. Fica girado -4,7°.
- **Marcas de corte na entrada da cena**: vêm de fora para dentro, deslocamento 62 → 36 → 20 → 11 → 5 → 1 → 0 px, um valor por quadro.
- **Bloco**: nasce com 4 px de largura e cresce para a direita: 4, 20, 36, 65, 122, 216, 234, 244, 250, 256 px, um valor por quadro.
- **Saída da cena**: deslizamento para a esquerda, acelerando: 0, -2, -20, -49, -125, -400 px, um valor por quadro. Depois, corte seco.

## Linha do tempo (arquivos)

| Arquivos | Cena | O quê |
|---|---|---|
| 1–8 | A, bege | Fim da cena anterior: foto no círculo, "parece com as outras," + "FALTA UMA" + "IDENTIDADE". Sai para a esquerda (o vídeo é um laço). |
| 9 | B, laranja | Corte seco. Fundo e guias. |
| 10–16 | B | Marcas de corte entram. |
| 13,6–17 | B | "SUA", letra a letra. |
| 20,5–27 | B | "IMAGEM", letra a letra. |
| 44–47 | B | "é" aparece. |
| 49,6–62 | B | "INEGOCIÁVEL" em creme, letra a letra. |
| 72–78 | B | Carimbo bate por cima, entre "é" e a palavra de destaque. |
| 78–97 | B | Tudo parado para ler (0,8 s). |
| 97–102 | B | Saída para a esquerda. |
| 103 | C, bege | Corte seco. |
| 104–110 | C | Marcas de corte entram. |
| 106,8–115 | C | "conheça" sobe, letra a letra, cortado pela máscara. |
| 110–119 | C | Bloco laranja cresce. |
| 113,5–118 | C | "NORTE" letra a letra dentro do bloco. |
| 114–116 | C | Busto aparece no canto direito de cima. |

Ritmo: a cena B tem 94 quadros (3,9 s): montagem 69 quadros (até o carimbo firmar), leitura 19, saída 6.

## Parâmetros (o que trocar com o nosso conteúdo)

| Parâmetro | Na referência | Regra |
|---|---|---|
| Texto principal | "SUA / IMAGEM" | 1 a 2 linhas, até ~7 letras por linha a 67,9 px |
| Ligação | "é", "parece com as outras,", "conheça" | minúscula, curta |
| Destaque | "INEGOCIÁVEL" | 1 palavra, até ~11 letras a 53 px |
| Carimbo | "LOGO · SITE · RÓTULO" | 3 itens curtos com " · " |
| Palavra no bloco | "NORTE" | até ~5 letras a 100 px |
| Recorte | busto | foto nossa, CC0 ou domínio público, sem fundo |
| Cores | laranja / bege | três tons da marca: destaque, papel, tinta |
| Início de cada palavra | tabela acima | a próxima palavra começa quando a anterior acaba |

Fixos do modelo: guias, marcas de corte, curvas, margem esquerda, saída para a esquerda, corte seco.

## Conceito (o que levar para outros vídeos)

**A ideia:** uma frase de venda por cena, dita em duas vozes tipográficas. O grito carrega a palavra que importa; o sussurro só liga. Papel, recorte e carimbo dão cara de peça feita à mão, não de slide.

**Quando usar:** mensagem curta de posicionamento, com uma tese clara e um nome no fim. Cabe em 3 a 5 frases.
Não serve para tutorial, lista longa ou história com personagem.

**Princípios que valem fora deste template:**

1. **Uma frase por cena; a cena acaba quando a frase acaba.** Depois da última palavra, nada se mexe por ~0,8 s. Só então a cena sai.
2. **Duas vozes.** Grotesca condensada pesada, caixa-alta, para a palavra forte. Serifa itálica fina, minúscula, para a ligação. Quem lê só o grito já entende.
3. **Um destaque de cor por frase.** Uma palavra troca de cor. Nunca duas.
4. **O texto entra no ritmo da fala.** Letra a letra (1 a 1,2 quadro entre letras), com pausas entre palavras.
5. **O abstrato ganha um carimbo concreto.** Palavra vaga ("imagem") recebe um carimbo que diz o que ela é na prática ("logo · site · rótulo"). O carimbo bate com escala que passa e volta.
6. **A cor vem do bloco, nunca da foto.** Recorte P&B sobre disco ou bloco chapado.
7. **O nome ganha o único bloco de cor.** A marca entra por último, dentro do bloco que cresce da esquerda.
8. **Transição é um empurrão, não um fade.** A cena sai para a esquerda acelerando e corta seco.

**O que pode variar sem quebrar o modelo:** cores (papel + cor da marca), fontes (desde que grito condensado + sussurro itálico), textos, número de cenas, duração das pausas, recorte, texto do carimbo.
**O que não pode variar:** duas vozes, um destaque por frase, recorte P&B sobre cor chapada, entrada letra a letra, leitura parada depois da frase, saída lateral com corte seco, nome no bloco no fim.

Outra sessão estudou o mesmo vídeo como modelo 23 (`video/colagem/TEMPLATE.md`, branch `claude/video-colagem-fa5ab7`) e chegou aos mesmos princípios. Vale juntar os dois num modelo só.

## O que a réplica ainda não reproduz

- Arquivo 101 (26 dB): na saída rápida, as bordas das letras ficam meio pixel fora.
- Arquivos 114–120 (~28 dB): a letra da referência é um pouco mais estreita e mais pesada que a Anton. No arquivo 120 o "E" de NORTE ainda está entrando.
- Carimbo nos arquivos 72–74: na referência ele entra com rastro (borrão de movimento). A réplica usa só escala e fade.
- Tudo isso fica abaixo de 1 px ou de 3 quadros. Não muda a montagem descrita acima.
