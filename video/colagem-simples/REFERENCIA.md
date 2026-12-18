# Colagem simples (modelo 31): a referência desmontada

Fonte: `colagem.mp4` da página combo.brandsdecoded.com.br/combo-claude-ads (pasta `assets/combo/motion2/`, rótulo "Colagem simples" no site).
Baixada em 18/12/2026 só para estudo, fora do git. 288 x 512, 24 quadros por segundo, 5 s (120 quadros), sem som.
Nada dela entra no nosso vídeo: nem marca, nem texto, nem imagem, nem quadro.

## O que define o modelo

| Item | Como é na referência |
|---|---|
| Fundo | Cor chapada que troca a cada cena: laranja vivo e bege de papel. Corte seco entre as cores. |
| Moldura | Duas linhas-guia finas e claras (uma vertical, uma horizontal) e marcas de corte em L nos quatro cantos de um retângulo interno. Fica igual em todas as cenas. |
| Letra principal | Caixa-alta condensada e muito pesada, alinhada à esquerda, em duas linhas coladas. Preto sobre laranja; a palavra de destaque vem em bege. |
| Letra de ligação | Serifada itálica, minúscula, bem menor ("é", "conheça", "parece com as outras,"). Faz a ponte entre os blocos grandes. |
| Carimbo | Etiqueta retangular com contorno fino, letra mono caixa-alta pequena, girada cerca de -4°. Fica por cima do texto, como um adesivo. |
| Bloco | Retângulo da cor de destaque, atrás de uma palavra, como uma tarja de papel colada. |
| Recorte | Foto de objeto em preto e branco (busto clássico), recortada, sem fundo. Pequeno, num canto, um por cena. Também aparece dentro de um círculo laranja. |
| Composição | Texto ocupa a metade de cima, encostado na margem esquerda. O resto da tela fica vazio. |

## Movimento, medido quadro a quadro (24 qps)

| O quê | Quando | Duração |
|---|---|---|
| Palavra principal | entra letra a letra; cada letra desce com borrão vertical e firma | ~2 quadros por letra, ~6 a 8 por palavra |
| Segunda linha | começa quando a primeira termina | igual |
| Ligação itálica | entra de baixo, cortada por uma máscara na linha de base | ~4 quadros |
| Carimbo | entra borrado e um pouco maior, firma no lugar | ~3 quadros |
| Segurar | tudo parado, para ler | ~1,2 s |
| Saída | a cena inteira desliza para a esquerda, acelerando, e some | ~4 quadros |
| Troca | corte seco para a próxima cor | 1 quadro |
| Bloco | nasce como uma linha fina vertical e cresce para a direita | ~8 quadros |
| Palavra no bloco | letra a letra, como a principal | ~8 quadros |
| Recorte | aparece borrado e firma, depois fica parado | ~3 quadros |

Cena montada em ~1 s; cena inteira entre 2 e 2,5 s.

## O que isso pede de nós

- Paleta de três tons da marca: destaque, papel e escuro. No Civitasly: terracota `#b4472a`, creme `#f4ead6`, verde `#1f4c39`.
- Fontes livres (OFL), em `fontes/`: Anton (condensada) e Instrument Serif Itálico (ligação). Mono do sistema no carimbo.
- Recortes de foto em domínio público ou CC0, em `recortes/`, com a licença de cada um em `recortes/LICENCAS.md`.
- Conflito com a regra do Tipográfico: lá, a frase entra inteira em ~10 quadros. Aqui a palavra entra letra a letra em 6 a 8 quadros por palavra. É curto o bastante para ler, mas o Gustavo precisa decidir no trecho de 10 s.
- A referência não tem textura de papel. Não vamos pôr.
