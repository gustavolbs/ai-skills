---
name: fabrica
description: Faz um vídeo curto do pedido ao rascunho no Postiz, para Civitasly ou Urbanify. Use quando o Gustavo disser "faz um vídeo pra <marca>", "cria um reel pra <marca>" ou "vídeo para o Civitasly/Urbanify", com ou sem tema. Escolhe o modelo, escreve o roteiro, espera o OK, gera voz e vídeo, espera o segundo OK e cria só o rascunho.
---

# Fábrica: um pedido, um rascunho

Esta skill **orquestra**. Ela chama as outras skills na ordem e não repete as regras delas. Leia cada arquivo citado no passo em que ele entra.

**Duas paradas, sem exceção:** o roteiro e o vídeo final. Sem o OK do Gustavo no roteiro, não gere voz nem render: a voz gasta crédito do ElevenLabs.
**O resultado é um rascunho.** Nunca agende nem publique. Agendar e publicar ficam na interface do Postiz, com o Gustavo.

## Menu de modelos aprovados

Só entram modelos cuja skill cita um exemplo aprovado pelo Gustavo. Modelo fora desta tabela não vai para o pedido.

| Modelo | Skill | Duração | Bom para | Exemplo aprovado |
|---|---|---|---|---|
| Tela dividida | `video/rosto` | 40 a 60 s | uma coisa concreta para provar (produto, lugar, número, tela) | Civitasly |
| Viagem | `video/ilustracao` | segue a fala | jornada de A a B, com resultado que vira destino | Civitasly |
| Chapado | `video/ilustracao` | segue a fala | o produto fazendo uma tarefa, com tela real do app | Civitasly |
| Colagem | `video/colagem` | 15 a 20 s (motion de texto) ou 60 a 90 s (narrada) | ideias em folhas montadas à mão | Urbanify |
| Colagem animada | `video/tipografico` | cerca de 11 s | uma afirmação e um número verdadeiro que a prova | Civitasly |

Sem tema ou tipo claro, recomende o que combina com o objetivo em `objetivos.md`, na coluna "Formatos que combinam".

## Passos

1. **Entenda o pedido.** Anote marca, tema, dados que o Gustavo deu, tipo, objetivo e público.
2. **Pergunte só o que falta,** com AskUserQuestion, numa rodada só:
   - tipo: o menu acima, com o recomendado primeiro;
   - objetivo: um de `conteudo/gestao-de-conteudo/objetivos.md`;
   - público: só na Urbanify (morador, prefeitura ou revendedor). A Civitasly fala com corretor de imóveis.
   - **Nunca pergunte o tema.**
3. **Monte a base.**
   - Com dados no pedido, eles são a fonte. Busque só para checar fato.
   - Sem dados, siga `conteudo/gestao-de-conteudo/pauta.md`: nicho e notícias da data de hoje.
4. **Escreva o roteiro** com `conteudo/gestao-de-conteudo/SKILL.md` e passe por `revisor.md`. Depois faça a **checagem de claims**:
   - compare cada frase com a seção "Não dizer" de `fichas/<marca>.md`;
   - liste cada dúvida;
   - não corrija em silêncio.
5. **Aprovação 1.** Mostre o roteiro, as notas do revisor e as dúvidas de claims. **Pare e espere o sim.** Ajuste pedido volta ao passo 4.
6. **Produção,** só depois do sim:
   1. Voz: `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>`. Perfis em `video/voz/perfis/`. Veja `video/voz/README.md`.
   2. Vídeo: siga a skill do modelo escolhido.
   3. Legenda: `video/legenda/SKILL.md`, com a fala escrita em `--texto`.
7. **Aprovação 2.** Envie o vídeo ao Gustavo com SendUserFile. **Pare e espere o sim.** Cada ajuste volta ao passo que o muda. Nunca diga que ficou bom antes do veredito.
8. **Pacote e rascunho,** só com o vídeo aprovado:
   1. Siga `publicacao/PACOTE.md`. As legendas de Instagram e TikTok saem da skill `ig-caption`.
   2. Rode `publicacao/rascunho.py` com `--marca <marca>`. No Reel, use `--peca reel`.
   3. Civitasly posta 2 Reels de teste por dia: nesse caso, some `--teste`.
   4. Precisa de `POSTIZ_API_KEY` em `~/postiz/api.env`. Sem a chave, o script para e mostra o caminho. Nada é enviado.
9. **Entrega.** Escreva uma linha por rede: id do rascunho e horário sugerido. Diga que nada foi agendado nem publicado.

## Frequência

- Urbanify: 3 peças por semana.
- Civitasly: 2 Reels de teste por dia.
- Peça nova varia o assunto da anterior (`pautas/` e `exemplos/` mostram o que já saiu).

## Limites

- Som: só a narração. Sem música nem efeito.
- Baixar arquivo, instalar ferramenta e gastar crédito: só com OK do Gustavo.
- Sem conta TikTok conectada, o rascunho sai só no Instagram, e o script avisa. Reporte isso na entrega.
- No TikTok em sandbox, o post sai `SELF_ONLY` até a auditoria.
