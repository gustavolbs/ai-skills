# Colagem animada (modelo 32): a referência desmontada

Fonte: `colagem-animada.mp4` da página combo.brandsdecoded.com.br/combo-claude-ads (pasta `assets/combo/motion2/`, rótulo "Colagem animada" no site).
Baixada em 18/12/2026 só para estudo, fora do git. 288 x 512, 24 quadros por segundo, 5 s (120 quadros), sem som.
Nada dela entra no nosso vídeo: nem marca, nem texto, nem imagem, nem quadro.

## O que é igual à Colagem simples

Mesmo sistema visual: fundo chapado que troca a cada cena, linhas-guia e marcas de corte, caixa-alta condensada pesada à esquerda, ligação em serifada itálica, foto de objeto recortada em preto e branco. Veja `../colagem-simples/REFERENCIA.md`.

## O que muda

| Item | Como é na referência |
|---|---|
| Cabeçalho | Linha fina no topo, com legenda mono minúscula à esquerda (marca e assunto) e contador de página à direita ("06 / 22"). O contador sobe a cada cena. |
| Terceira cor | Fundo quase preto entra na alternância (laranja, bege, preto). |
| Recorte vivo | O recorte se mexe sozinho enquanto a cena segura: um anel boia devagar; duas moedas entram rolando da direita e param lado a lado. |
| Número | Contador que sobe ("+0 MIL" até "+120 MIL") com desaceleração forte. A unidade fica parada; só o número muda. |
| Sublinhado | Traço da cor de destaque que se desenha da esquerda para a direita sob o número. |
| Linha de apoio | Frase pequena em serifada itálica sob o destaque ("a marca soma:"). |
| Transição | Desfoque de movimento: a cena inteira borra numa direção por ~3 quadros e corta. A próxima entra borrada e firma. Não desliza como na simples. |

## Movimento, medido quadro a quadro (24 qps)

| O quê | Quando | Duração |
|---|---|---|
| Saída por borrão | cena borra na horizontal e some | ~3 quadros |
| Entrada | próxima cena começa borrada e firma | ~3 quadros |
| Palavra principal | letra a letra, cada letra desce com borrão vertical | ~2 quadros por letra |
| Recorte | entra desfocado e firma; depois boia ou gira devagar | entra em ~4, boia o tempo todo |
| Contador | 0, 7, 43, 85, 96, 104, 109, 115, 117, 118, 120 | ~14 quadros, desacelerando |
| Moedas | entram rolando da direita, uma depois da outra | ~6 quadros cada |
| Segurar | texto parado; só o recorte se mexe | ~1 s |

## O que isso pede de nós

- Tudo o que a Colagem simples pede (paleta, fontes, recortes).
- Um número verdadeiro no roteiro, para o contador. Nada de número inventado: no Civitasly, só o que o roteiro aprovado diz ("três meses", "quatro vezes").
- Movimento do recorte sempre lento e contínuo, nunca mola que passa do ponto (diagnóstico de "cara de IA" no buraco).
- A referência tem faixas horizontais claras no fundo bege (papel escaneado). O Gustavo vetou textura no Tipográfico ("Não coloca textura"). Não vamos pôr sem ele pedir.
