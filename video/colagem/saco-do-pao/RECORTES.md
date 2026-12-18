# Recortes do "saco do pão" (fase 1: nada baixado)

Consulta feita em 18/12/2026 pela API do Wikimedia Commons (só metadados e `HEAD` da miniatura; nenhum arquivo baixado). A busca do Openverse respondeu 429 e ficou de fora.

**Aviso:** escolhi pelo nome do arquivo e pela licença do Commons. Não vi nenhuma imagem. Antes de pedir o OK final, abra a página de cada candidato e confirme o desenho. Os arquivos da lista primária só valem se a página ainda disser "Public domain" ou "CC0".

Tamanho = o que `recorta.py` baixaria: miniatura de 1400 px de largura (como o `fone.png` do CREDITOS), ou o original quando ele é menor que 1400 px. Medido pelo `Content-Length` do `HEAD`.

## O que cada folha pede e o que já existe

| Folha | Recorte | Já existe em `video/colagem/`? | Decisão |
|---|---|---|---|
| 1 | mulher saindo com sacola ou cesta | não | baixar (candidato A) |
| 2 | nenhum | n/a | n/a |
| 3 | poste de rua | não | baixar (candidato B) |
| 4 | mão que aponta | **sim**: `cliente-sumiu/recortes/dedo.png` (Right Index 1, Cincinnati Type Foundry 1882, domínio público) | reusar, 0 MB |
| 5 | lixeira | não | baixar (candidato C) |
| 6 | árvore | não | baixar (candidato D) |
| 7 | vizinhos conversando | não | baixar (candidato E) |
| 8 | saco de papel | não | baixar (candidato F) |

`fone.png` (homem com dois telefones) e `mesa.png` (mesa) não servem neste trecho. A mesa serve à cena 3 (a cozinha), que fica fora do trecho.

## Candidatos principais (6 arquivos, cerca de 2,9 MB)

| # | Folha | Arquivo no Commons | Página | Licença | Original | Baixaria |
|---|---|---|---|---|---|---|
| A | 1 | `Marchande de saucisses (BM 1861,1012.751).jpg` (estampa do British Museum, mulher vendedora) | https://commons.wikimedia.org/wiki/File:Marchande_de_saucisses_(BM_1861,1012.751).jpg | Public domain | 1947 × 2500, 0,67 MB | 0,87 MB |
| B | 3 | `Street Lamp - Double.svg` (vetor, poste de duas lâmpadas) | https://commons.wikimedia.org/wiki/File:Street_Lamp_-_Double.svg | CC0 | 725 × 725, 0,01 MB | 0,05 MB (PNG rasterizado a 1400 px) |
| C | 5 | `PSM V88 D135 A garbage can which cannot spill.png` (Popular Science Monthly, desenho de linha) | https://commons.wikimedia.org/wiki/File:PSM_V88_D135_A_garbage_can_which_cannot_spill.png | Public domain | 497 × 648, 0,09 MB | 0,09 MB |
| D | 6 | `Beneath the Willow Tree - title page woodcut.jpg` (xilogravura de salgueiro) | https://commons.wikimedia.org/wiki/File:Beneath_the_Willow_Tree_-_title_page_woodcut.jpg | Public domain | 650 × 636, 0,18 MB | 0,18 MB |
| E | 7 | `ToledanoStreetScandal.JPG` (The Mascot, Nova Orleans; título sugere gente conversando na rua) | https://commons.wikimedia.org/wiki/File:ToledanoStreetScandal.JPG | Public domain | 2496 × 1986, 2,49 MB | 0,97 MB |
| F | 8 | `Bag Originally Containing Sweet Cakes - NARA - 6037018.jpg` (foto de um saco de papel, arquivo NARA) | https://commons.wikimedia.org/wiki/File:Bag_Originally_Containing_Sweet_Cakes_-_NARA_-_6037018.jpg | Public domain | 2775 × 2846, 0,79 MB | 0,76 MB |
| | | | | | **Total** | **cerca de 2,9 MB** |

## Alternativas (se o desenho do principal não servir)

| Folha | Arquivo | Licença | Baixaria | Nota |
|---|---|---|---|---|
| 1 | `Dites donc, Mlle. Dauphiné, la mercière d'à côté qui n'est plus avec on même.... (BM 1880,0508.243).jpg` | Public domain | 1,45 MB | estampa com mulher; legenda de texto na estampa precisa de corte |
| 1 | `Der vorsichtige Baecker (The careful baker) (BM 1868,0328.443).jpg` | Public domain | 1,42 MB | tema padaria, mas é um padeiro |
| 8 | `Hibler's Bread Flour bag design, 1926 (MOHAI 11699).jpg` | Public domain | 0,11 MB | é projeto gráfico de saco de farinha, tem texto impresso |
| 4 (opcional) | `Broken Bricks of Sideway Pavement at Sanmin Road, Taipei 20161120.jpg` | CC0 | cerca de 1 MB | foto colorida da calçada quebrada; só se a folha 4 ganhar recorte próprio em vez da mão |

## Problemas conhecidos dos candidatos

- A, E e F são **fotos ou estampas com fundo**; `recorta.py` foi feito para gravura de fundo claro e branco. Quem testar o recorte do saco (fundo e papel kraft) e da estampa A pode precisar de ajuste manual, ou de uma máscara por cor.
- B é vetor moderno limpo, não gravura. Serve como silhueta.
- D tem a palavra "title page" no nome: pode trazer texto. Confira e corte.
- E: não sei se o desenho é de vizinhos ou de outra cena. É o candidato mais incerto.
- Nenhum candidato foi visto. O próximo passo é abrir as 6 páginas (cerca de 5 min) e trocar os que não servirem, antes do OK do Gustavo.

## Texto para o CREDITOS.md (quando houver OK)

Cada linha: recorte, arquivo de origem, licença, autor ou acervo, data de leitura, URL da página. O CREDITOS.md atual não tem coluna de autor nem de URL (ver `FALHAS-DA-SKILL.md`, ponto 10).

## Fonte (para a folha de vozes)

- Poppins ExtraBold 800 (OFL, a fonte da marca): já existe no repo da Urbanify, em `packages/ui/node_modules/@fontsource/poppins/files/poppins-latin-800-normal.woff` (e `.woff2`). Só existe em `woff`/`woff2`, não em `ttf`. Copiar de lá é cópia local, não download; a skill diz que fonte nova pede OK, então peço também. Precisa testar se o Raea lê `woff`.
- Instrument Serif Italic: já em `fontes/`.

## Decisão final (18/12/2026, depois de ver as imagens; download com OK do Gustavo)

Dos 6 candidatos, 2 serviram. A "árvore" era um galo, o "saco" tinha escrita chinesa, os "vizinhos" eram caricatura ruim e o poste era vetor moderno.

| Arquivo em `recortes/` | Origem (Commons) | Licença | Uso |
|---|---|---|---|
| `mulher.png` | File:Marchande de saucisses (BM 1861,1012.751).jpg | Public domain | Dona Lúcia (folha 1) |
| `lixo.png` | File:PSM V88 D135 A garbage can which cannot spill.png | Public domain | lixo (folha 5) |
| `lampiao.png` | File:L-Gasbeleuchtung.png (Fig. 32, cortada) | Public domain | poste apagado (folha 3) |
| `vizinhas.jpg` | File:Adriaen van Ostade, Two Gossips, probably 1642, NGA 32954.jpg | CC0 | vizinhos que contam (folha 7). Água-forte com fundo: use como recorte retangular de papel (borda e leve giro), não sem fundo |
| `../../cliente-sumiu/recortes/dedo.png` | já existia | Public domain | mão que aponta |

Sem árvore: a folha da árvore usa ênfase tipográfica. Sem saco: o saco do pão vira a **superfície** da folha final (papel kraft em CSS), com as anotações escritas nele.

Fonte da marca: `fontes/poppins-latin-800-normal.woff` e `.woff2` (OFL, copiada do repo da Urbanify). Falta testar se o Raea lê woff. Se não ler, use Anton de `../fontes/` e anote.
