# Postiz na própria máquina

Agenda e publica Reels, **Reels de teste**, carrosséis, imagens e stories, em várias contas. Tem MCP, então o Claude agenda direto.

**Destino:** PC com Windows, dentro do WSL, em `https://postiz.linearcraft.dev` (DNS no Cloudflare; o nome estava livre em 17/12/2026).
**Estado (18/12/2026):** no ar em `https://postiz.linearcraft.dev` (túnel) e `http://localhost:4007`; cadastro fechado; 2 Instagram e 2 TikTok conectados (TikTok no sandbox, só posts privados). Resumo e pendências: [`../POSTIZ.md`](../POSTIZ.md). Guia para o agente que vai instalar: [`INSTALAR-WSL.md`](INSTALAR-WSL.md).

| Arquivo | O que faz |
|---|---|
| `instalar.sh` | Baixa o compose oficial, gera as senhas em `~/postiz/.env` e sobe em `http://localhost:4007`. Serve também para atualizar |
| `publicar.sh <endereço>` | Cria o túnel no Cloudflare e abre o endereço https. Recusa se o cadastro ainda estiver aberto |
| `manter-wsl-ligado.ps1` | Tarefa do Windows que mantém o WSL vivo sem terminal aberto |
| `docker-compose.override.yaml` | Nossas diferenças em relação ao compose oficial |

## Reel de teste

Na configuração do post:

```json
{"__type":"instagram-standalone","post_type":"post","is_trial_reel":true,"graduation_strategy":"MANUAL"}
```

`MANUAL`: a pessoa libera para os seguidores no app do Instagram. `SS_PERFORMANCE`: o Instagram libera sozinho se for bem. Um vídeo só por post, em MP4.

## Bom saber

- O PC desligado, suspenso ou sem login no Windows não publica.
- O plano grátis do Cloudflare corta envios acima de 100 MB. Exporte os vídeos abaixo disso.
- O MCP fica na raiz, `/mcp-oauth-dynamic`. A imagem oficial só leva `/api` ao backend, então o túnel manda `/mcp*` e `/.well-known/oauth-*` direto para ele. Sem isso, o login do Claude não funciona.

## Regra

Publicar é público. O agente deixa agendado ou em rascunho e mostra vídeo, texto, conta e horário antes; só publica com o OK.
