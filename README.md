# ai-skills

Minhas skills para agentes de IA. Cada skill é uma pasta com `SKILL.md`, separada por assunto.

| Skill | O que faz |
|---|---|
| [`conteudo/gestao-de-conteudo`](conteudo/gestao-de-conteudo/SKILL.md) | Escolhe o tema, escreve e revisa roteiros de vídeo para qualquer projeto. 11 objetivos, 6 formatos e 14 exemplos |
| [`conteudo/fabrica`](conteudo/fabrica/SKILL.md) | Do pedido "faz um vídeo pra <marca>" ao rascunho no Postiz, com duas paradas: roteiro e vídeo |
| [`conteudo/anuncio`](conteudo/anuncio/SKILL.md) | Anúncio pago em vídeo: pesquisa na Biblioteca da Meta, ângulos, storyboard aprovado antes de gastar, duas famílias feitas com IA e variações de gancho |
| [`video/low-poly`](video/low-poly/SKILL.md) | Vídeos verticais em 3D low-poly, com personagens, narração e legenda |
| [`video/legenda`](video/legenda/SKILL.md) | Legenda palavra por palavra em qualquer vídeo com fala |
| [`video/maquete`](video/maquete/SKILL.md) | Vídeos verticais em que a ideia vira um mundo em miniatura de brinquedo, visto de cima. Usa o motor do low-poly |
| [`video/isometrico`](video/isometrico/SKILL.md) | Vídeos verticais em que os números da fala fazem um mundo em grade crescer em isométrico. Usa o motor da Maquete |
| [`engenharia/entrega`](engenharia/entrega/SKILL.md) | Entrega uma feature ou ticket sem babá: dúvidas, design, plano, TDD, revisão, portão de pronto e evidência por papel |
| [`engenharia/fila`](engenharia/fila/SKILL.md) | Orquestra tickets do Jira em lanes, com uma sessão `/entrega` por ticket, integração, QA da sprint, auditorias de segurança e liberação para stg e produção |

**Comece por aqui:** [`CONTINUAR.md`](CONTINUAR.md), com o estado de tudo e o próximo passo.

**Em construção:** [`video/tipografico`](video/tipografico/README.md), com as telas paradas aprovadas, e [`video/som`](video/som/README.md), com as ferramentas e o passo a passo de som.

**Fim da fábrica:** [`publicacao/PACOTE.md`](publicacao/PACOTE.md), que junta peças aprovadas, legendas e claims numa pasta. Nada é publicado.

**Ferramentas:** [`publicacao/postiz`](publicacao/postiz/README.md), para agendar e publicar, inclusive Reels de teste.

**Planejamento:** [modelos de vídeo escolhidos](referencias/modelos-de-video.md) e [o que falta](referencias/pendencias.md).

## Usar no Claude Code

Aponte as skills para este repositório, em vez de copiar. Assim, um `git pull` atualiza tudo, e a skill de conteúdo consegue guardar aqui as pautas e os roteiros aprovados.

```bash
git clone git@github.com:gustavolbs/ai-skills.git ~/ai-skills
mkdir -p ~/.claude/skills
ln -s ~/ai-skills/conteudo/gestao-de-conteudo ~/.claude/skills/gestao-de-conteudo
ln -s ~/ai-skills/conteudo/fabrica ~/.claude/skills/fabrica
ln -s ~/ai-skills/video/low-poly ~/.claude/skills/low-poly
ln -s ~/ai-skills/video/legenda ~/.claude/skills/legenda
ln -s ~/ai-skills/video/maquete ~/.claude/skills/maquete
ln -s ~/ai-skills/video/isometrico ~/.claude/skills/isometrico
```

### Testar a skill de conteúdo

Em uma conversa nova, sem dar tema:

> Use a skill gestao-de-conteudo e gere os roteiros da semana do Urbanify.

Passou se ela não perguntar o tema, mostrar as notas do revisor e a maioria dos roteiros agradar de primeira. O que for reprovado, e o motivo, entra no `revisor.md`.
