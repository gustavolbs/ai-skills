# Banco de frases (voz Will)

Frases já pagas, com tempo de cada palavra. Antes de gerar voz nova, procure aqui. Corte pelo `.palavras.json` (início da primeira palavra menos 0,05 s, fim da última mais 0,3 s).
Só entra a voz Will (`CstacWqMhJQlnfLPxRG4`). Os áudios de `deedscope/marketing/promo-video/public/audio/ads/` são de outra voz (Cartesia) e ficam de fora.

Inventário de 19/12/2026. Takes antigos são `eleven_v4`; os novos saem em Flash. O Gustavo não ouviu diferença entre os dois.

## Urbanify

Fonte: `video/tipografico/buraco-na-frase/will/vozes/final.mp3` (take da v6 aprovada).

| Frase | Início–fim (s) | Uso |
|---|---|---|
| Tem um buraco no meio desta frase. | 0,00–2,14 | gancho de buraco |
| Na primeira vez, ele atrapalha. Na segunda, você já lê pulando. Na terceira, nem repara mais. | 2,42–9,76 | costume com o problema |
| Na sua rua foi igual. | 9,91–11,69 | virada para a rua de quem assiste |
| Há quanto tempo você desvia do mesmo buraco? | 11,97–14,95 | pergunta final |

Falta: produto, revendedor e chamada. Nada disso existe ainda em voz Will.

## Civitasly

Fonte: `~/WORK/_ferramentas/voz-cache/` (anúncio Patrícia, aprovado em 18/12).

| Frase | Arquivo | Início–fim (s) | Uso |
|---|---|---|---|
| A Patrícia, que é corretora, finalmente alugou um apartamento que estava vazio havia três meses. | `6c28c62e6210a49d` | 0,00–6,24 | só no anúncio da Patrícia |
| Agora, no Civitasly, você manda um áudio como o que ela mandou para a sócia, e o assistente prepara o rascunho do aluguel. | `ec780c01516862a0` | 13,84–21,20 | produto (cita "ela": precisa de personagem antes) |
| É só conferir e confirmar. | `ec780c01516862a0` | 21,32–23,52 | produto, genérica |
| Baixe o Civitasly. | `ec780c01516862a0` | 23,64–25,12 | chamada |
| Veja Civitasly ponto com. | `2998d06e7ba173fa` | 10,32–12,48 | chamada |

Não reusar: "O plano custa noventa e sete reais por mês, trinta por cento menos até trinta e um de dezembro." O preço e o prazo vencem.

## A gerar uma vez (com OK do Gustavo)

Urbanify, perto de 230 caracteres (cerca de 115 créditos em Flash):
- Com a Urbanify, o morador registra o pedido com uma foto.
- E acompanha até o conserto.
- Quem apresenta isso à prefeitura é o revendedor.
- Ele implanta, e a implantação quem cobra é ele.
- Passa no link do perfil.

Civitasly, perto de 25 caracteres:
- Passa no link do perfil.

## Como funciona o banco
O banco guarda todo áudio de voz já pago, cortado em unidades entre pausas reais. Fica em `~/WORK/_ferramentas/voz-banco.sqlite`, fora do git. A variável `VOZ_BANCO` troca o caminho.
O `voz.py` usa o banco só em perfil com `"banco": true`. Hoje só o `civitasly.json` tem isso. Sem trecho do banco no plano, o `voz.py` gera tudo como antes.
A montagem usa só unidade da marca do perfil, de take que passou nos portões, sem `vence` e sem emenda ruim. Frase coberta só em parte é gerada inteira.
A montagem reprovada nos portões cai para a geração completa. O relatório grava o motivo em `banco_erro`.

## Subcomandos do `voz-banco`
Rode com `video/voz/voz-banco <subcomando>`.
1. `carrega`: indexa os takes novos de `~/WORK/_ferramentas/voz-cache/`. Exemplo: `voz-banco carrega`.
2. `busca`: acha unidades e frases por texto, sem acento. Exemplo: `voz-banco busca "é só conferir" --marca civitasly`.
3. `monta`: só leitura. Mostra quantas frases vêm do banco e quantos créditos sobram. Exemplo: `voz-banco monta roteiro.md --perfil civitasly`.
4. `embute`: calcula os vetores de sentido. Exemplo: `voz-banco embute`.
5. `parecido`: acha trechos de sentido próximo. Exemplo: `voz-banco parecido "chamada para baixar o app" -k 5`.
6. `aprova <pasta>`: marca como aprovados os takes do `relatorio.json` da pasta de saída. Exemplo: `voz-banco aprova saida/`.
7. `vence <unidade>`: marca a unidade como dado que vence. Exemplo: `voz-banco vence 42`.
8. `emenda-ruim <pasta> <segundo>`: marca como ruim a emenda mais próxima do segundo dado. Erra com código 2 se nenhuma emenda fica a menos de 1 s. Exemplo: `voz-banco emenda-ruim saida/ 3.1`.

## Dado que vence
O corte marca sozinho a unidade com `reais`, `por cento`, nome de mês, `até` ou `por mês`, na forma falada. Essa unidade nunca entra na montagem. Preço e prazo mudam. Para marcar outra unidade à mão, use `vence`.

## Aprovação
Gere o áudio com `voz.py`. Mostre a narração ao Gustavo. Com o sim dele, rode `voz-banco aprova <saida>`. Se ele apontar uma emenda ruim, rode `voz-banco emenda-ruim <saida> <segundo>`. A montagem para de usar essa emenda.

## Sentido (`parecido`)
O `parecido` precisa de `fastembed` e do modelo `paraphrase-multilingual-MiniLM-L12-v2` (0,22 GB). Eles ainda não estão instalados. Instale o pacote na venv e baixe o modelo com `voz-banco embute --baixar`. O download exige o OK do Gustavo. Sem eles, `parecido` e `embute` falham com uma mensagem clara. As outras funções não dependem deles.
