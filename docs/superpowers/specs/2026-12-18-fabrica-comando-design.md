# Comando "faz um vídeo pra <marca>": design

Aprovado pelo Gustavo em 18/12/2026, no chat.

## Para quê

Hoje cada peça é feita por partes, com o Claude juntando as skills à mão. O Gustavo quer pedir em uma frase ("faz um vídeo pra Civitasly", "faz um vídeo pra Urbanify sobre revendedor tirar renda extra") e receber o vídeo pronto como rascunho no Postiz. É a base da fila: o calendário e a rotina diária (tarefa 2) vão chamar este comando.

## Metas

- Um pedido em linguagem natural inicia o fluxo inteiro.
- A skill pergunta só o que falta: tipo de vídeo, objetivo e, na Urbanify, o público. Lê a ficha antes de perguntar.
- Com dados do Gustavo no pedido, eles são a base da pesquisa. Sem dados, a skill segue `pauta.md` (nicho, notícias do dia).
- Duas aprovações do Gustavo: o roteiro (já revisado e com claims checados) e o vídeo final.
- Fim: pacote (`publicacao/PACOTE.md`) e rascunho no Postiz, Instagram e TikTok da marca, com horário sugerido.

## Fora do escopo

- Calendário, rotina diária e métricas (tarefas 2 e 3 da fila).
- Publicar ou agendar. O rascunho fica no Postiz; o Gustavo agenda. Com o tempo a skill melhora até dispensar a aprovação (decisão dele, não agora).
- Modelos de vídeo novos. O menu só tem modelos aprovados.

## Anti-metas

- Perguntar o que a ficha, o pedido ou o `pauta.md` já respondem.
- Inventar número, cliente ou resultado. Prometer o que a ficha proíbe.
- Gastar voz ou render antes do roteiro aprovado.

## Abordagens

1. **Skill nova `conteudo/fabrica/` que encadeia as existentes (escolhida).** Instruções em prosa; o único código novo é o envio do rascunho ao Postiz. Cada skill continua dona da sua etapa.
2. Inchar a `gestao-de-conteudo` com produção e publicação. Ela já é grande e trata só de roteiro.
3. Um script que roda tudo sozinho. Não serve: roteiro e escolha de modelo exigem julgamento e duas aprovações.

## Decisões

- Rascunho no Postiz por um script Python sem dependências (`publicacao/rascunho.py`), pela API pública. Chave em arquivo fora do repo.
- TikTok aceita legenda de até 150 caracteres: o pacote ganha `legenda-tiktok.txt`.
- Reel de teste da Civitasly vai como Reel de teste do Instagram (`is_trial_reel`), por flag.
- O TikTok ainda roda em sandbox: o post sai privado (`SELF_ONLY`) até a auditoria do app.

## Para quem constrói decidir

- O texto exato das perguntas e a ordem dos passos na SKILL.md, desde que siga as metas.
- O horário sugerido padrão, até existir o calendário (tarefa 2).
