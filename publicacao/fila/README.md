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
- O token vence em 19/12/2027. Renovar com `claude setup-token`.
