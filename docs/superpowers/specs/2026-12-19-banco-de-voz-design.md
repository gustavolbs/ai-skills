# Banco de voz da fábrica (design)

Data: 19/12/2026. Pedido do Gustavo. Escopo: só Civitasly.

## Por que

O ElevenLabs tem 10 mil créditos por mês, e a fábrica quer muitos vídeos por semana (Civitasly: 2 Reels de teste por dia). Cada narração de 60 s custa cerca de 450 créditos em Flash. O Gustavo quer reaproveitar a voz já paga: guardar cada áudio com texto, tempo e entonação, achar o que já existe e gerar só o que falta. O limite pode subir para 30 mil ou mais quando os vídeos provarem retorno.

## Já decidido pelo Gustavo

- Voz padrão: `eleven_flash_v2_5`, voz Will (`CstacWqMhJQlnfLPxRG4`). Ele não ouviu diferença entre v4, Flash e Turbo.
- Só Civitasly. A Urbanify não está pronta para anúncios: os takes dela não entram na montagem.
- Indexar cada áudio inteiro, por frase completa e com entonação, e tornar pesquisável.
- Corte só no meio de uma pausa real. O teste de 19/12 provou: corte pelo tempo das palavras do ElevenLabs sai picotado; corte no meio do silêncio (abaixo de -40 dB por 70 ms ou mais) soou natural nas 3 amostras, inclusive juntando takes diferentes.
- Busca por texto (FTS) e busca por sentido (embeddings), no mesmo SQLite.
- O sentido da frase montada vem do roteiro. O banco não inventa frase: só fornece o áudio das palavras que o roteiro pede.

## Metas

1. Todo take novo do `video/voz/gera.py` entra no banco sozinho, sem custo.
2. Os takes já pagos (`~/WORK/_ferramentas/voz-cache/`) entram por uma carga inicial.
3. `banco.py monta <roteiro.md>` diz quanto do roteiro já existe e quanto custa o resto, antes de gastar. Exemplo: "6 de 9 trechos no banco; gerar 3 frases, 140 caracteres, ~70 créditos".
4. Com OK, gera só o que falta, corta, junta e entrega `narracao.mp3` + `narracao.palavras.json` no mesmo formato de hoje (a etapa de vídeo não muda).
5. `banco.py busca "texto"` (palavras exatas) e `banco.py parecido "ideia"` (sentido) ajudam quem escreve o roteiro a preferir frases já pagas.

## Fora do escopo

- Urbanify (fica indexável no futuro, mas não agora).
- Outras vozes (os áudios Cartesia de `deedscope/marketing/promo-video/public/audio/ads/` ficam de fora).
- Juntar palavras soltas fora de pausa.
- Interface gráfica.

## Anti-metas

- Narração que soa picotada. Se a emenda soar ruim, o padrão é gerar a frase inteira.
- Gastar crédito sem mostrar a conta antes.
- Reusar frase com dado que vence (preço, prazo, "até 31 de dezembro").
- Banco que só funciona na máquina de quem fez: tudo roda no WSL, com o venv `~/WORK/_ferramentas/voz-venv`.

## Abordagens consideradas

1. **SQLite com busca por texto e por sentido (escolhida pelo Gustavo).** Um arquivo, sem servidor. FTS5 acha palavras exatas; embeddings acham ideia parecida.
2. SQLite só com busca por texto. Mais simples, mas não ajuda a escrever roteiro reaproveitando frases.
3. JSON por take com grep. Rápido de fazer, sem ranking nem filtro por entonação; não escala.

## Como funciona

### Unidades

Cada take vira:
- **unidades**: trechos entre duas pausas reais (ex.: "no Civitasly,", "e o assistente prepara"). É a menor peça reusável.
- **frases**: de maiúscula a ponto final, cada uma é uma sequência de unidades.

Cada unidade guarda: marca, take (arquivo e hash), modelo, texto, texto normalizado (sem acento, minúsculas, sem pontuação), início e fim do corte (meio da pausa), palavras com tempo, frase a que pertence, posição na frase (abre, meio, fecha), pontuação final, aprovação.

### Entonação

Medida do áudio da unidade, com `librosa` (já instalado no venv):
- contorno final da altura (F0 por `pyin` nos últimos 300 ms): sobe, desce ou fica;
- velocidade (palavras por segundo);
- energia média em dB;
- duração da pausa antes e depois.

Rótulo derivado: `fecha-afirmação` (desce + ponto), `pergunta` (sobe + "?"), `suspensão` (vírgula ou fica), `chamada` (imperativo no fim do take).

### Montagem

1. Normaliza o roteiro e divide em frases.
2. Para cada frase, procura cobrir as palavras com unidades do banco, nesta ordem de preferência: frase inteira igual; unidades seguidas do mesmo take; unidades de takes diferentes. Só junta onde as duas pontas são pausa.
3. A unidade só serve se a entonação combina com o lugar: a que fecha frase vai no fim de frase do roteiro; a de suspensão vai antes de vírgula.
4. O que não for coberto vira geração. O padrão é gerar a frase inteira que contém o buraco. Gerar só o pedaço, com `previous_text` e `next_text` do ElevenLabs para manter a entonação, é a segunda opção, a testar.
5. Mostra o relatório e a conta. Só gasta com OK.
6. Junta: corte no meio da pausa, fade de 10 a 15 ms, volume igualado (loudnorm). Grava o `palavras.json` da narração montada.
7. O take novo entra no banco.

### Busca por sentido

Embedding de cada frase e de cada unidade, guardado como BLOB no SQLite; busca por cosseno em força bruta (poucos milhares de linhas). Modelo local multilíngue, sem `torch` (ex.: ONNX via `fastembed`, família `multilingual-e5-small`). Baixar o modelo pede OK do Gustavo, com nome, fonte e tamanho.

### Onde fica

- Código: `video/voz/banco.py` e `video/voz/test_banco.py`, no ai-skills.
- Banco: `~/WORK/_ferramentas/voz-banco.sqlite` (fora do git, como o cache).
- `video/voz/BANCO.md` passa a explicar o uso; o inventário manual sai de lá.
- `conteudo/fabrica/SKILL.md`: antes da Aprovação 1, rodar `monta` e pôr a conta de créditos na lista de gasto.

## Restrições

- Nunca imprimir a chave do ElevenLabs (`ELEVENLABS_API_KEY` em `~/WORK/deedscope/apps/web/.env.local`).
- Testes e carga em no máximo metade dos núcleos.
- Python 3.12 no venv existente; dependência nova só a de embedding.

## Fica para quem constrói

- Limiar exato de silêncio e duração mínima de pausa (começar em -40 dB e 70 ms, que passaram no teste).
- Esquema das tabelas e índices.
- Como pontuar candidatos quando há mais de uma unidade possível.
- Como marcar "aprovado": de início, take usado em peça que o Gustavo aprovou.

## Respostas à revisão (19/12)

Decisões tomadas por quem escreveu o design (o Gustavo pode corrigir):
- **`monta` vive dentro do `voz.py`, não ao lado.** Quando o perfil tem `"banco": true` (só `civitasly.json`), o `voz.py` consulta o banco antes de gerar. A saída não muda: `voz.mp3`, `palavras.json`, `relatorio.json`, mesmos códigos de saída (0/1/2). Os portões de `portoes.avalia` (texto pelo Whisper, alinhamento, pico) rodam na narração montada. As 3 sementes valem só para as frases geradas. O relatório ganha "trechos do banco" e "créditos economizados". A Urbanify segue como hoje.
- **Quais takes entram na montagem:** os que passaram nos portões. Versões reprovadas pelos portões não entram. Take usado em peça aprovada pelo Gustavo ganha prioridade na escolha.
- **Marca e modelo dos takes antigos:** a carga inicial usa um mapa manual (os 4 takes do anúncio da Patrícia são Civitasly, `eleven_v4`). Para os takes novos, o `voz.py` passa o nome do perfil (a marca) e o modelo ao banco.
- **Dado que vence:** marcação automática (R$, %, datas, "até", "por mês") mais marcação manual. Unidade marcada não entra na montagem.

Decisões do Gustavo (19/12):
- **Emenda ruim:** o Gustavo pega na Aprovação 2, sem parada nova. Cada emenda guarda suas medidas (salto de volume e de altura entre as pontas, duração da pausa, modelos dos dois lados). Quando ele reprova uma emenda, ela fica marcada como ruim no banco, e a frase é gerada inteira. Com essas marcações, a medida automática aprende o limite: a meta é a fábrica pegar sozinha a emenda ruim antes de mostrar o vídeo.
- **v4 + Flash:** pode misturar na mesma narração.

Decisão do Gustavo (19/12, depois da revisão):
- **O banco é do PC, não do ai-skills.** Qualquer projeto no WSL usa o mesmo banco (`~/WORK/_ferramentas/voz-banco.sqlite`) por um comando no PATH (`voz-banco busca|parecido|monta|carrega`). Cada linha guarda o projeto e a marca de origem. O código pode morar no ai-skills, mas o comando e o banco não dependem de estar dentro dele. A regra "só Civitasly" vale para a montagem da fábrica agora, não para o banco: outros projetos indexam e buscam os próprios takes.
