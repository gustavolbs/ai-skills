# Banco de voz

Banco SQLite com todo áudio de voz já pago. Para ver o que existe, use `voz-banco busca` e `voz-banco monta`. Não há lista manual de frases.

## Como funciona o banco
O banco guarda todo áudio de voz já pago, cortado em unidades entre pausas reais. Fica em `~/WORK/_ferramentas/voz-banco.sqlite`, fora do git. A variável `VOZ_BANCO` troca o caminho.
O `voz.py` usa o banco só em perfil com `"banco": true`. Hoje só o `civitasly.json` tem isso. Sem trecho do banco no plano, o `voz.py` gera tudo como antes.
A montagem usa só unidade da marca do perfil, de take que passou nos portões, sem `vence` e sem emenda ruim. Frase coberta só em parte é gerada inteira.
A montagem reprovada nos portões cai para a geração completa. O relatório grava o motivo em `banco_erro`.

## Subcomandos do `voz-banco`
Rode com `video/voz/voz-banco <subcomando>`.
1. `carrega`: indexa os takes de `~/WORK/_ferramentas/voz-cache/` que estão listados em `banco-carga.json`. Exemplo: `voz-banco carrega`.
2. `busca`: acha unidades e frases por texto, sem acento. Exemplo: `voz-banco busca "é só conferir" --marca civitasly`.
3. `monta`: só leitura. Mostra quantas frases vêm do banco, quantos créditos custa gerar o resto e quanto o banco economiza. Exemplo: `voz-banco monta roteiro.md --perfil civitasly`.
4. `embute`: calcula os vetores de sentido. Exemplo: `voz-banco embute`.
5. `parecido`: acha trechos de sentido próximo. Exemplo: `voz-banco parecido "chamada para baixar o app" -k 5`.
6. `aprova <pasta>`: marca como aprovados os takes do `relatorio.json` da pasta de saída. Exemplo: `voz-banco aprova saida/`.
7. `vence <unidade>`: marca a unidade como dado que vence. Exemplo: `voz-banco vence 42`.
8. `emenda-ruim <pasta> <segundo>`: marca como ruim a emenda mais próxima do segundo dado. O segundo conta no `voz.mp3`, não no vídeo final. Erra com código 2 se nenhuma emenda fica a menos de 1 s. Em emenda com um lado gerado, a unidade do banco deixa de ser usada, e a frase sai gerada inteira. Exemplo: `voz-banco emenda-ruim saida/ 3.1`.

## Dado que vence
O corte marca sozinho a unidade com `reais`, `por cento`, nome de mês, `até` ou `por mês`, na forma falada. Essa unidade nunca entra na montagem. Preço e prazo mudam. Para marcar outra unidade à mão, use `vence`.

## Aprovação
Gere o áudio com `voz.py`. Ele indexa todo take gerado e lista no `relatorio.json` os takes usados, sem aprovar nenhum. Mostre a narração ao Gustavo. Com o sim dele, rode `voz-banco aprova <saida>`. Se ele apontar uma emenda ruim, rode `voz-banco emenda-ruim <saida> <segundo>`. O `<segundo>` é o tempo no `voz.mp3`, não no vídeo final. A montagem para de usar essa emenda, dentro da frase e entre frases. Se um dos lados da emenda foi gerado, a unidade do banco deixa de ser usada, e a frase é gerada inteira.

## Sentido (`parecido`)
O `parecido` precisa de `fastembed` e do modelo `paraphrase-multilingual-MiniLM-L12-v2` (0,22 GB). Eles ainda não estão instalados. Instale o pacote na venv e baixe o modelo com `voz-banco embute --baixar`. O download exige o OK do Gustavo. Sem eles, `parecido` e `embute` falham com uma mensagem clara. As outras funções não dependem deles.
