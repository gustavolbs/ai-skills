# Fila diária de posts

Rotina que monta a pauta, produz os posts com a `fabrica`, pede as aprovações pelo WhatsApp e agenda no Postiz.
Design: `docs/superpowers/specs/2026-12-19-fila-diaria-design.md`. Plano: `docs/superpowers/plans/2026-12-19-fila-diaria.md`.

## Prova de 19/12/2026

WhatsApp (bridge local, número do próprio Gustavo):
- Destino em `~/.config/fila/whatsapp.json` (chmod 600, fora do repo): `{"destino": "<telefone>@s.whatsapp.net"}`, tirado de `whatsmeow_device.jid` (parte antes de `:`).
- Envio: `POST http://localhost:8080/api/send` com `{"recipient", "message"}` ou `{"recipient", "media_path"}` e `Authorization: Bearer <token>` (token em `~/assistente/whatsapp-mcp/whatsapp-bridge/store/.bridge-token`). Resposta 200 `{"success": true}`. Não imprimir o corpo da resposta: ele traz o número.
- Leitura: `messages.db` (somente leitura). O chat "Você" usa `chat_jid` = destino, tanto para o que o bridge envia quanto para o que o Gustavo digita no celular. Todas essas mensagens têm `is_from_me = 1`.
- Formato de `timestamp`: `2026-12-19 11:38:28-03:00` (texto, comparável como string dentro do mesmo fuso).
- Mensagem para si mesmo não gera notificação no celular. Por isso os pedidos saem em horários fixos.

Claude sem tela:
- O login OAuth do perfil pessoal no WSL expira. A rotina usa um token de 1 ano (`claude setup-token`) em `~/.config/fila/claude.env` (`CLAUDE_CODE_OAUTH_TOKEN`, chmod 600).
- Linha que funcionou:
  `systemd-run --user --wait -p WorkingDirectory=$HOME/WORK/ai-skills -p EnvironmentFile=$HOME/.config/fila/claude.env -E CLAUDE_CONFIG_DIR=$HOME/.claude_personal_home $HOME/.local/bin/claude -p "<prompt>" --allowedTools "Write"`
- O mesmo arquivo pode ter `ELEVENLABS_API_KEY=` (ou `ELEVENLABS_ENV_FILE=`, o caminho de um arquivo com a chave). Sem uma delas, `teto_ok` fica sempre False e a voz paga nunca roda.
- O token vence em 19/12/2027. Renovar com `claude setup-token`.

## Timers (systemd do usuário)

Units em `publicacao/fila/systemd/`: `fila-pauta` (domingo 20:00), `fila-produzir` (todo dia 05:00, produz o dia seguinte), `fila-enviar-0900` e `fila-enviar-1400` (um serviço por horário, porque `enviar` exige `--hora`) `fila-ouvir` (a cada 5 min) e `fila-noticias` (todo dia 07:00). Os serviços são `Type=oneshot`: uma rodada lenta nunca abre uma segunda instância. Pauta, produzir, noticias e enviar usam `Persistent=true`, então uma rodada perdida roda após o boot.

Os serviços `pauta`, `produzir`, `noticias` e `ouvir` exigem `~/.config/fila/claude.env` (token do Claude, ver acima), porque rodam `claude -p`. Os dois `enviar` não rodam claude e aceitam o arquivo ausente (`EnvironmentFile=-`). Todos esperam o repo em `~/WORK/ai-skills`. Instale só depois que o branch entrar na `main`.

Instalar (precisa do OK do Gustavo, é configuração persistente):

```
mkdir -p ~/.config/systemd/user
cp publicacao/fila/systemd/* ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now fila-pauta.timer fila-produzir.timer fila-enviar-0900.timer fila-enviar-1400.timer fila-ouvir.timer fila-noticias.timer
```

Pausar tudo: `systemctl --user disable --now 'fila-*.timer'` (a pausa sobrevive a reinício do WSL). `stop` pausa só até o próximo boot. Retomar: `systemctl --user enable --now 'fila-*.timer'`. Ver próximos disparos: `systemctl --user list-timers 'fila-*'`. Log de uma rodada: `journalctl --user -u fila-ouvir -n 50`.

## Notícia do dia

Todo dia às 07:00 o timer `fila-noticias` roda `rotina.py noticias`. A rotina busca notícias de hoje no Google News para cada marca. Se o Claude achar uma forte, ele cria um Reel de teste extra, às 21:00, com objetivo "Notícia". Dia sem notícia forte não manda mensagem.

O que acontece a cada horário:
- 07:00: busca e roteiro. O item nasce esperando o OK do roteiro.
- 09:00: `enviar` manda o roteiro. Responda `C12 ok` ou `C12 <ajuste>`.
- Depois de um ajuste: o roteiro refeito vai assim que fica pronto (o `ouvir` roda a cada 5 min), se for antes das 12:00.
- 14:00: `enviar` manda o vídeo. Se o render terminar depois das 14:00, o vídeo vai assim que fica pronto, se for antes das 20:00.
- 21:00: horário do post. O horário nunca muda.

Prazos: OK do roteiro até 12:00 e OK do vídeo até 20:00 (`prazo_roteiro` e `prazo_video` em `config.json`). Passou do prazo, a notícia é descartada. Um render ou uma espera de carga que passa do prazo também descarta. Se 21:00 já passou na hora de agendar, descarta. A rotina manda `[fila] C12 notícia descartada: <motivo>` e anota o evento `descartado`. Notícia descartada nunca vai para outro dia nem para o próximo horário livre. Responder a um código descartado devolve "C12 descartada".

O horário da busca (07:00) fica em `systemd/fila-noticias.timer`, não no `config.json`. A busca de notícias ignora a carga da máquina: ela só escreve texto e lê páginas. Os renders mantêm o portão de carga.

O Claude recebe `WebFetch` e `WebSearch` nesta etapa. O `link` do Google News é um redirecionamento e não abre. Por isso o Claude acha a matéria no site do veículo pelo título e confere lá. O roteiro enviado no WhatsApp traz a linha `Fonte:`.

Editar os termos de busca: bloco `noticias` de `config.json`, lista `termos` de cada marca. Pausar só a notícia do dia: `systemctl --user disable --now fila-noticias.timer`.

## Ler o registro

O estado inteiro fica em `publicacao/fila/registro.jsonl` (um evento JSON por linha, só acrescenta). Exemplos:

```
tail -n 20 publicacao/fila/registro.jsonl
grep '"codigo": "C3"' publicacao/fila/registro.jsonl
grep '"tipo": "falha"' publicacao/fila/registro.jsonl
```

## Quando algo trava

- **Semana parcial ou resumo não reenviado após queda.** A pauta não se repete numa semana que já tem horário gravado. Se a rodada caiu no meio, apague as linhas `horario` dessa semana de `registro.jsonl` (só dos códigos sem produção) e rode `rotina.py pauta --segunda AAAA-MM-DD`. Resumo perdido: reenvie o texto à mão.
- **Processo morto deixa o item em `produzindo`.** Veja com `grep '"tipo": "produzindo"' publicacao/fila/registro.jsonl` e confira se o código não tem evento depois dele. Para refazer, acrescente uma linha `{"tipo": "falha", "codigo": "C12", "erro": "reiniciado à mão"}`. O item sai de `produzindo` e o Gustavo decide.
- **`ouvir` bloqueia até 3600 s durante um render.** Respostas novas esperam o render acabar. O serviço é `oneshot`, então não abre uma segunda instância.
- **Reel atrasado da Civitasly.** Se o horário do Reel já passou na hora de agendar, ele vai para o próximo horário livre, que pode ficar a dias de distância.
- **Resposta antes do envio.** `C12 ok` só vale depois que o pedido da etapa foi enviado e só se chegou depois dele. Antes disso a rotina responde "ainda não foi enviado".
- **HeyGen.** Modelos em `modelos_heygen` (config.json) sempre param no OK do roteiro.
