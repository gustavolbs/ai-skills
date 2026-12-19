---
name: fabrica
description: Faz um vídeo curto do pedido ao rascunho no Postiz, para Civitasly ou Urbanify. Para só o texto do roteiro, use `gestao-de-conteudo`; para auditar Reel já postado, `civitasly-reels`. Use quando o Gustavo disser "faz um vídeo pra <marca>", "cria um reel pra <marca>" ou "vídeo para o Civitasly/Urbanify", com ou sem tema. Escolhe o modelo, escreve o roteiro, espera o OK, gera voz e vídeo, espera o segundo OK e cria só o rascunho.
---

# Fábrica: um pedido, um rascunho

Esta skill **orquestra**. Ela chama as outras skills na ordem e não repete as regras delas. Leia cada arquivo citado no passo em que ele entra.

**Duas paradas, sem exceção:** o roteiro (Aprovação 1) e o vídeo final (Aprovação 2). Não existe terceira.
- O sim do roteiro autoriza a voz e o render deste vídeo. Não peça OK de novo.
- A mensagem da Aprovação 1 traz a lista de gastos e downloads (passo 5). O sim cobre a lista.
- O "mostre ao Gustavo" das skills de modelo vira a Aprovação 2, com o vídeo já pronto (voz e legenda).
**O resultado é um rascunho.** Nunca agende nem publique. Agendar e publicar ficam na interface do Postiz, com o Gustavo.
Os caminhos são relativos à raiz do repositório ai-skills.

## Menu de modelos aprovados

Só entram modelos cuja skill cita um exemplo aprovado pelo Gustavo. A marca do exemplo não limita o uso.

| Modelo | Skill | Formato do roteiro | Voz | Legenda | Exemplo aprovado |
|---|---|---|---|---|---|
| Tela dividida | `video/rosto` | tela dividida, 40 a 60 s | HeyGen (Marina) com tempos de `video/transcricao`. Gasta crédito HeyGen | na cena | Civitasly |
| Viagem | `video/ilustracao` | demonstração do app | `voz.py`. Gasta crédito ElevenLabs | `legenda.py` pilula (tabela em `video/legenda/SKILL.md`) | Civitasly |
| Chapado | `video/ilustracao` | demonstração do app | `voz.py`. Gasta crédito ElevenLabs | `legenda.py` pilula (tabela em `video/legenda/SKILL.md`) | Civitasly |
| Colagem, motion de texto | `video/colagem` | motion de texto, 15 a 20 s | sem voz | na cena | Urbanify |
| Colagem, narrada | `video/colagem` | animação narrada, 60 a 90 s | `voz.py`. Gasta crédito ElevenLabs | na cena | Urbanify |
| Colagem animada | `video/tipografico` | motion de texto, 5 a 12 s (roteiro mais curto que o formato) | sem voz | na cena | Civitasly |
| Tipográfico | `video/tipografico` (seção "Tipográfico, passo a passo") | segue o roteiro | `voz.py` (Will PT). Gasta crédito ElevenLabs | na cena | Urbanify "Buraco": `video/tipografico/buraco-na-frase/`, v6, aprovado em 18/12/2026 |

Recomende pelo objetivo do pedido (`objetivos.md`, coluna "Formatos que combinam"), ligando o formato ao modelo. Sem objetivo, recomende Tela dividida (Civitasly) ou Colagem (Urbanify).

## Passos

1. **Entenda o pedido.** Anote marca, tema, dados que o Gustavo deu, tipo, objetivo e público.
2. **Pergunte só o que falta,** com AskUserQuestion, numa rodada só. Se o pedido já diz, não pergunte (ex.: "para revendedor" já é o público).
   - tipo: o menu acima, com o recomendado primeiro;
   - objetivo: um de `conteudo/gestao-de-conteudo/objetivos.md`;
   - público: só na Urbanify (morador, prefeitura ou revendedor). A Civitasly fala com corretor de imóveis.
   - **Nunca pergunte o tema.**
3. **Monte a base.**
   - Com dados no pedido, eles são a fonte. Busque só para checar fato.
   - Sem dados, siga `conteudo/gestao-de-conteudo/pauta.md`, seções 1 e 2 (procurar e reprovar). Escolha **um** tema. Ignore a seção 3, mas registre o tema escolhido em `conteudo/gestao-de-conteudo/pautas/AAAA-MM-DD.md`, como a seção 3 faz. Assim "varie o assunto" vale com 2 Reels por dia.
4. **Escreva o roteiro** com `conteudo/gestao-de-conteudo/SKILL.md` e passe por `revisor.md`. Depois faça a **checagem de claims**:
   - rode o verificador da ficha (quando existir; veja `fichas/<marca>.md`) e só depois a lista "Não dizer";
   - compare cada frase com a seção "Não dizer" de `fichas/<marca>.md`;
   - ache promessa de renda ou ganho ("renda extra", "ganhe R$"). Nunca afirme valor de ganho (ficha e regra 6 de `gestao-de-conteudo`);
   - liste cada dúvida;
   - não corrija em silêncio.
5. **Aprovação 1.** Mostre o roteiro, as notas do revisor, as dúvidas de claims e a **lista de gastos e downloads**. Monte a lista pelo modelo escolhido e pela voz. Cada linha traz o que é, a fonte e o custo ou tamanho estimado:
   - crédito ElevenLabs, se o modelo usa `voz.py` (estime pelo tamanho do roteiro);
   - economia do banco de voz (Civitasly): rode `video/voz/voz-banco monta <roteiro.md> --perfil civitasly` e copie a primeira linha da saída (frases do banco e créditos) junto do gasto;
   - crédito HeyGen, se o modelo é Tela dividida;
   - cada arquivo a baixar: fotos CC0 de recorte, fonte, modelo do `legenda.py` na primeira vez.
   Sem gasto nem download, escreva "nenhum". **Pare e espere o sim.** O sim cobre a lista. Se o Gustavo pedir ajuste, volte ao passo 4.
6. **Produção,** só depois do sim. Siga as colunas Voz e Legenda do menu:
   1. Voz `voz.py`: `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>`. Perfis em `video/voz/perfis/`. Veja `video/voz/README.md`. O modelo é sempre `eleven_flash_v2_5` (vem do perfil). Antes de gerar, rode `voz-banco busca "<frase>"` ou `voz-banco monta <roteiro.md> --perfil <marca>` (em `video/voz/BANCO.md`).
   2. Sem voz: não rode `voz.py`.
   3. Vídeo: siga a skill do modelo escolhido.
   4. Legenda por `legenda.py`: `video/legenda/SKILL.md`, com a fala em `--texto`. Legenda "na cena" já está no vídeo: não rode `legenda.py` (legenda dupla).
7. **Aprovação 2.** Envie o vídeo ao Gustavo com SendUserFile. **Pare e espere o sim.** Se pedir ajuste, volte ao passo que o muda. Nunca diga que ficou bom antes do veredito.
   Com o vídeo aprovado, rode `voz-banco aprova <saida>`. Se o Gustavo apontar uma emenda ruim, rode `voz-banco emenda-ruim <saida> <segundo>`, com o segundo contado no `voz.mp3`.
8. **Pacote e rascunho,** só com o vídeo aprovado:
   1. Siga `publicacao/PACOTE.md`, passos 1 a 6 (o passo 7 dele é o 8.2 abaixo). O texto alternativo (passo 4) só vale para carrossel. As legendas de Instagram e TikTok saem da skill `ig-caption`.
   2. Rode uma única vez: `python3 publicacao/rascunho.py <pasta> --marca <marca> --peca reel [--publico]`. Use `--quando` para não repetir o horário de outro rascunho.
   3. O Reel sai como teste (`is_trial_reel`) por padrão. Use `--publico` só quando o pedido disser "público" ou "não é teste". Sem essa palavra, não use.
   4. Precisa de `POSTIZ_API_KEY` em `~/postiz/api.env`. Sem a chave, o script para e mostra o caminho. Pare e peça a chave ao Gustavo. Nunca use o MCP do Postiz, a interface do Postiz nem outra via: elas podem agendar.
9. **Entrega.** Escreva uma linha por rede: id do rascunho e horário sugerido. Liste as dúvidas de claims achadas nas legendas (ou "nenhuma"), não só as do LEIAME. Diga que nada foi agendado nem publicado.

## Modo fila

Quando a rotina `publicacao/fila` chama a fábrica (o prompt traz `{codigo}` e a pasta do pacote), valem estas trocas:
- As aprovações vão pela fila (WhatsApp), não pelo chat. Não pergunte nada e não espere sim no chat: o passo 3 vira o `roteiro.md` e o passo 7 vira o `fila.json`.
- Modelo com HeyGen (hoje Tela dividida) sempre para em `aguarda_roteiro`, solto ou não: a rotina passa `solto` falso. Nos demais, pare em `aguarda_roteiro` só quando há geração paga nova (ElevenLabs sem frase no banco) e o item não está solto. Antes disso, nada é gerado.
- O passo 8 (pacote) vale; os passos 8.2 a 8.4 (rascunho no Postiz) não. Nunca rode `rascunho.py`: a rotina agenda.
- Termine sempre gravando `fila.json` na pasta do pacote, no formato de `publicacao/fila/prompts/produzir.md`.

## Frequência

Referência de pauta para amostras; nunca agende, dispare nem publique peças sozinho; lançar é decisão separada do Gustavo.

- Urbanify: 3 peças por semana.
- Civitasly: 2 Reels de teste por dia, mais um conteúdo de cada tipo.
- Peça nova varia o assunto da anterior (`pautas/` e `exemplos/` mostram o que já saiu).

## Limites

- Som: só a narração. Sem música nem efeito.
- Sem conta TikTok conectada, o rascunho sai só no Instagram, e o script avisa. Reporte isso na entrega.
- No TikTok em sandbox, o post sai `SELF_ONLY` até a auditoria.
