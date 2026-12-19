# Fila diária de posts: design

Data: 19/12/2026. Decisões do Gustavo nesta data.

## Objetivo

Uma rotina no WSL produz e agenda os posts da Civitasly e da Urbanify todo dia. O Gustavo aprova pelo WhatsApp só o necessário. A rotina aprende com as aprovações e, com o tempo, deixa de pedir.

## Cadência

| Marca | Peça | Quantidade |
|---|---|---|
| Civitasly | Reel | 2 por dia |
| Civitasly | Carrossel | 1 por semana |
| Urbanify | Reel ou carrossel | 3 por semana |

- Todo Reel sai como **Reel de teste** (`is_trial_reel`), salvo pedido explícito do Gustavo.
- TikTok segue privado (`SELF_ONLY`) até a auditoria da Content Posting API.

## Fontes de conteúdo

- Só a `conteudo/fabrica` e os modelos do menu dela (aprovados em 18/12/2026).
- A fila **não usa** skills antigas da Civitasly (`civitasly-reels` e afins). O que vale é o que foi feito recentemente.
- Voz: o banco de frases (`video/voz/BANCO.md`) vem antes de qualquer geração nova.

## Aprovações

1. **Roteiro**: só quando o post precisa de geração paga nova (ElevenLabs sem frase suficiente no banco, ou HeyGen). A mensagem traz o roteiro e o gasto previsto. O OK autoriza o gasto deste post.
2. **Vídeo final** (ou slides finais): sempre, até o par ganhar autonomia. O OK autoriza agendar o post no horário da pauta.

Sem OK, nada vai ao ar. Se o horário passar sem resposta, o post volta para a fila e ocupa o próximo horário livre.

## Autonomia

- O contador é por par **modelo + objetivo**. Pares diferentes têm contadores diferentes.
- 5 posts seguidos aprovados sem ajuste soltam o par: ele passa a sair sem pedir OK.
- Qualquer ajuste do Gustavo zera o contador do par e prende o par de novo.
- Par solto ainda manda o resumo do dia, com os posts agendados.

## Peças

1. **Pauta semanal** (domingo à noite): monta os horários da semana. Cada horário tem data, hora, marca, peça, modelo, objetivo e tema. A pauta equilibra os modelos e objetivos pelo registro das semanas anteriores. Vai ao WhatsApp só como aviso.
2. **Produção diária** (de madrugada): para cada horário do dia seguinte, roda a `fabrica` até o fim. Pede as aprovações que a seção "Aprovações" exige.
3. **Escuta do WhatsApp** (a cada poucos minutos): lê as respostas do Gustavo. Cada pedido leva um código curto (ex.: `C12`). Respostas: `C12 ok` ou `C12 <ajuste>`.
4. **Agendamento**: com o OK final, `publicacao/rascunho.py` cria o post agendado no Postiz, não um rascunho. Esse é o único ponto que publica.
5. **Registro** (`publicacao/fila/registro.jsonl`): uma linha por evento (pauta, pedido, OK, ajuste, agendado, falha). Ele guarda o tipo de cada post, alimenta a autonomia e a pauta. Calendário e performance o Gustavo vê no Postiz e no Instagram.

## Execução

- Timers do systemd do usuário no WSL (já existem outros timers lá).
- Passos criativos (pauta, roteiro, render) rodam em `claude -p`. Escuta, contador e agendamento são scripts simples, com teste.
- Antes de render pesado, a rotina confere a carga (`uptime`). Carga acima de 12: espera.
- Falha de render ou de API: avisa no WhatsApp e pula o horário. Não tenta de novo sem limite.

## Riscos

- O WhatsApp numa sessão sem tela ainda não foi testado. É a primeira tarefa do plano.
- Agendar no Postiz é publicar. Só acontece com OK ou com par solto.
- Gasto: teto de 30.000 créditos ElevenLabs por mês (Gustavo, 19/12/2026), em `publicacao/fila/config.json`. Ao bater o teto, a rotina para de gerar voz e avisa. Teto do HeyGen: a confirmar; até lá, todo post com HeyGen pede OK do roteiro.

## Fora do escopo

- Métricas próprias e painel (o Postiz e o Instagram já mostram).
- Cupom da Civitasly e textos de DM por vídeo.
