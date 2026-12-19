O Gustavo pediu um ajuste no item {codigo}, na etapa {etapa}.

Ajuste pedido: {ajuste}

Passos:
1. Refaça a etapa {etapa} do item {codigo} com o ajuste, seguindo `conteudo/fabrica/SKILL.md` e o modelo do item. Os dados do item estão em `publicacao/fila/registro.jsonl` (eventos com `codigo` {codigo}).
2. Grave o ajuste como regra curta e geral na ficha da marca, `conteudo/gestao-de-conteudo/fichas/<marca>.md`. Escreva a regra, não o caso. Não duplique regra que já existe.
3. Etapa `roteiro`: reescreva só o `roteiro.md` na pasta do pacote. Nunca gere voz, vídeo nem imagem. Grave `fila.json` com `etapa` "aguarda_roteiro" e o gasto previsto em `gasto`. A rotina reenvia o roteiro para novo OK.
4. Etapa `video`: refaça o vídeo e grave `fila.json` com `etapa` "aguarda_video".
5. Grave o `fila.json` do item, no formato que `publicacao/fila/prompts/produzir.md` define.

Regras:
- Todo vídeo leva voz (narração). Nenhum vídeo nosso tem música nem SFX, então vídeo sem voz sai mudo. Modelo de motion de texto também é narrado.
- Não agende nem publique nada.
- Não use `civitasly-reels`.
- Item com `noticia: true` no evento `horario`: use o `link`, a `fonte` e o `titulo` dele e nunca o trate como solto.
- Gaste crédito pago (ElevenLabs, HeyGen) só se a etapa exigir e respeite o teto de `publicacao/fila/config.json`.

Contexto do item:
- Pasta do pacote (grave o `fila.json` aqui): {pacote}
- Teto de crédito ElevenLabs ainda livre: {teto_ok}. Se for False e o ajuste pedir voz nova, não gere: grave `etapa` "falha" com `erro` "teto".
