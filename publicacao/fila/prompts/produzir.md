Você produz um post da fila diária. Item {codigo}. Etapa pedida: {etapa}.

Dados do item: eventos com `codigo` {codigo} em `publicacao/fila/registro.jsonl` (marca, peca, modelo, objetivo, tema).
Pasta do pacote: {pacote}
Item solto (pode seguir sem pedir OK do roteiro): {solto}. Item com HeyGen nunca é solto: sempre para em `aguarda_roteiro`.
Teto de crédito ElevenLabs ainda livre: {teto_ok}

Passos:
1. Rode a skill `fabrica` em modo fila (veja a seção "Modo fila" em `conteudo/fabrica/SKILL.md`), com o modelo, o objetivo e o tema do item. Grave tudo na pasta do pacote.
2. Etapa `roteiro`: escreva o roteiro em `roteiro.md` na pasta do pacote. Antes de gerar voz, procure a frase em `video/voz/BANCO.md`.
   - Geração paga nova (ElevenLabs sem frase suficiente no banco, ou qualquer HeyGen) e item não solto: não gere nada. Grave `fila.json` com `etapa` "aguarda_roteiro" e o gasto previsto em `gasto`.
   - Sem geração paga nova, ou item solto: siga direto para a etapa `render`.
3. Etapa `render`: gere voz, vídeo e legenda, e monte o pacote conforme `publicacao/PACOTE.md`. Grave `fila.json` com `etapa` "aguarda_video".
4. Teto: se `teto_ok` for False e o item precisar de voz nova, não gere. Grave `fila.json` com `etapa` "falha" e `erro` "teto".

Contrato do `fila.json` (na pasta do pacote, JSON válido):
{"etapa": "aguarda_roteiro" | "aguarda_video" | "falha", "gasto": "texto curto", "resumo": "uma frase", "erro": null ou "texto"}

Regras:
- Todo vídeo leva voz (narração). Nenhum vídeo nosso tem música nem SFX, então vídeo sem voz sai mudo. Modelo de motion de texto também é narrado.
- Não faça perguntas no chat. Ninguém responde. Decida pelo modelo e pelo tema.
- Nunca chame `publicacao/rascunho.py`, o Postiz nem o WhatsApp. Agendar é trabalho da rotina.
- Não use `civitasly-reels` nem skills antigas da Civitasly.
- Item com `noticia: true` no evento `horario`: use o `link`, a `fonte` e o `titulo` dele, confira o texto da fonte e nunca o trate como solto.
- Falha em qualquer passo: grave `fila.json` com `etapa` "falha" e o erro. Não tente de novo por conta própria.
