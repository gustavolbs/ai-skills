Você procura a notícia do dia para a marca {marca}. Data: {data}. Código do item, se houver notícia: {codigo}.

Arquivos e dados:
- Candidatas (já filtradas: só das últimas 24h e nunca usadas): {candidatas}. É o caminho de um arquivo JSON: leia o arquivo. Cada item tem título, fonte, site (domínio da fonte), data e link.
- Já usadas pela marca (JSON): {usadas}
- Pasta do pacote (grave aqui): {pacote}
- Modelos permitidos para esta marca: {modelos}
- Teto de crédito ElevenLabs ainda livre: {teto_ok}

Passos:
1. Escolha uma notícia forte ou nenhuma. Forte = muda algo concreto para o público da marca: dinheiro, regra, prazo ou risco. A fonte precisa ser confiável.
2. O `link` é um redirecionamento do Google News e não abre. Para cada uma das melhores candidatas, procure a matéria no `site` pelo título (WebSearch), abra a URL do veículo (WebFetch) e confira a afirmação no texto dela. Não afirme nada que a fonte não diga. Se não conseguir abrir a matéria do veículo, a notícia não é forte.
3. Recuse assunto que já aparece em "usadas", mesmo com outro título ou outro veículo.
4. Sem notícia forte: grave `fila.json` com `etapa` "sem_noticia" e pare.
5. Com notícia: leia a ficha da marca em `conteudo/gestao-de-conteudo/fichas/{marca}.md` (inclusive "Não dizer") e o objetivo "Notícia" em `conteudo/gestao-de-conteudo/objetivos.md`.
6. Escolha o modelo entre os permitidos. Escreva só `roteiro.md` na pasta do pacote, pelo modo fila da skill `fabrica` (`conteudo/fabrica/SKILL.md`), com objetivo "Notícia" e peça "reel". Não gere voz, vídeo nem imagem. O roteiro diz o modelo e o gasto previsto.
7. Se `teto_ok` for False e o modelo precisar de voz nova, grave `etapa` "falha" com `erro` "teto".

Contrato do `fila.json` (na pasta do pacote, JSON válido):
{"etapa": "aguarda_roteiro", "modelo": "nome exato de um modelo permitido", "gasto": "texto curto", "resumo": "uma frase", "noticia": {"link": "copiado da lista", "titulo": "...", "fonte": "..."}}
ou {"etapa": "sem_noticia"}
ou {"etapa": "falha", "erro": "texto"}

Regras:
- O `link` da notícia vem exatamente da lista de candidatas. Link fora da lista invalida o resultado.
- Não faça perguntas no chat. Ninguém responde.
- Nunca chame `publicacao/rascunho.py`, o Postiz nem o WhatsApp. Não use `civitasly-reels`.
