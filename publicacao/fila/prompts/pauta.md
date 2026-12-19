Monte a pauta da semana que começa em {segunda}.

O arquivo {arquivo} é uma lista JSON de horários vazios (marca, peca, data, hora).
Preencha cada item com três campos novos: `modelo`, `objetivo` e `tema`. Opcional: `"publico": true` só se o Gustavo pediu esse Reel público.

Passos:
1. Leia `conteudo/gestao-de-conteudo/SKILL.md`, `pauta.md`, `objetivos.md` e a ficha da marca em `conteudo/gestao-de-conteudo/fichas/`. Use essa skill para escolher temas.
2. Leia o "Menu de modelos aprovados" em `conteudo/fabrica/SKILL.md`. `modelo` é um nome exato desse menu. `objetivo` é um nome exato de `objetivos.md`.
3. Leia `publicacao/fila/registro.jsonl` (se existir). Veja os eventos `horario` das 4 semanas anteriores. Equilibre modelos e objetivos: evite repetir o que mais saiu e não repita tema.
4. Escolha o tema de cada item sozinha. Não pergunte nada. Um tema é uma frase curta e concreta.
5. Itens da Urbanify chegam com `peca` igual a "post" (marcador). Troque por "reel" ou "carrossel", conforme o tema. Não mude a `peca` dos itens da Civitasly.
6. Reel da Civitasly e carrossel: escolha modelos do menu que combinem com o objetivo. Urbanify: prefira modelos de Colagem ou Tipográfico.

Regras:
- Não use `civitasly-reels` nem skills antigas da Civitasly.
- Não mude nem apague os campos que já existem. Não mude a quantidade nem a ordem dos itens.
- Grave o resultado no mesmo arquivo {arquivo}, como JSON válido. Não escreva outro arquivo.
- Não gere vídeo, voz nem imagem.
