# Postiz: agendar Reels e carrosséis (Instagram e TikTok)

Postiz open source, self-hosted no WSL. Scripts e detalhes de instalação: [`postiz/`](postiz/README.md).

## Como subir

```bash
cd ~/WORK/ai-skills/publicacao/postiz && ./instalar.sh
```

- O script clona o compose oficial em `~/postiz`, gera `~/postiz/.env` (chmod 600) e sobe tudo.
- O mesmo comando atualiza o Postiz e aplica mudanças do `.env`.
- Parar: `cd ~/postiz && docker compose down`. Os dados ficam nos volumes do Docker.

## Estado (18/12/2026)

- 4 contas conectadas: Instagram @civitasly e @urbanifybr (canal Instagram Standalone, app Meta "Civitasly Marketing"); TikTok @civitasly e @urbanifybr (app TikTok "Linear Craft", chaves do **sandbox**).
- TikTok ainda não publica em conta pública. Até a aprovação, promova pelo agendador nativo do TikTok Studio.
- Review do app TikTok: enviado em 18/12/2026 (status "In review"; demo em `~/postiz/review/linearcraft-tiktok-demo.mp4`). Depois: auditoria da Content Posting API e troca para as chaves de produção.
- Rascunho pela API pública: `POST /api/public/v1/posts` com `"type":"draft"` (`"type":"schedule"` agenda de verdade, via `rascunho.py --agendar`); a chave da API fica em Settings do Postiz (não copie para o repo).

## Endereço

- Uso diário: `https://postiz.linearcraft.dev` (túnel do Cloudflare `postiz`, container `postiz-tunel`, aberto em 18/12/2026 com OK do Gustavo).
- Cadastro fechado (`DISABLE_REGISTRATION=true`): uma conta de dono; a API pública responde "Registration is disabled".
- Local: `http://localhost:4007`, preso a `127.0.0.1`. No Mac: `fwd 4007`. Abra em janela anônima: os cookies dos outros apps do `localhost` estouram o nginx (erro 400 "Request Header Or Cookie Too Large").
- MCP: `https://postiz.linearcraft.dev/mcp-oauth-dynamic`.
- Config do túnel: `~/postiz/tunel/` (credencial do túnel lá; não copie). Login do cloudflared: `~/.cloudflared/cert.pem`.

## Onde ficam configs e segredos

Só caminhos e nomes. Nunca copie valores para o repo, o ledger ou o chat.

| O quê | Onde |
|---|---|
| Compose oficial + nosso override | `~/postiz/docker-compose.yaml`, `~/postiz/docker-compose.override.yaml` (fonte: `postiz/docker-compose.override.yaml`) |
| Segredos do Postiz (`JWT_SECRET`, `DB_PASSWORD`) | `~/postiz/.env` |
| Instagram: `INSTAGRAM_APP_ID`, `INSTAGRAM_APP_SECRET` | `~/postiz/.env` |
| TikTok: `TIKTOK_CLIENT_ID`, `TIKTOK_CLIENT_SECRET` | `~/postiz/.env` |
| App da Meta reaproveitado | Meta for Developers, app "Civitasly Marketing", Casos de uso > API do Instagram > Configuração da API com login do Instagram. O ID do app do Instagram está no código do MKT (`~/WORK/deedscope/apps/marketing/lib/meta/oauth.ts`, `DEFAULT_INSTAGRAM_APP_ID`). O segredo não está em disco nem no Vercel `mkt-civitasly` (conferido em 18/12/2026). |

## Por que o túnel

Instagram e TikTok **baixam a mídia por URL pública**, e o TikTok só aceita redirect https. Só em `localhost`, a publicação falha. Por isso o Postiz roda com `POSTIZ_URL=https://postiz.linearcraft.dev`.

## Instagram (canal "Instagram (Standalone)")

Fonte: docs.postiz.com, self-host/providers/instagram (lida em 18/12/2026).

1. Conta profissional (Business ou Creator).
2. No app da Meta, em "Login comercial do Instagram", adicione o redirect: `<POSTIZ_URL>/integrations/social/instagram-standalone`. Aqui: `https://postiz.linearcraft.dev/integrations/social/instagram-standalone`.
3. App em modo desenvolvimento: a conta entra como "Instagram Tester" e aceita o convite em instagram.com/accounts/manage_access (aba "Convites do testador"). Sem isso o connect falha com "Invalid API key".
4. Ponha o segredo em `~/postiz/.env` (`INSTAGRAM_APP_SECRET`) e rode `./instalar.sh`.
5. No Postiz: Add Channel > Instagram (Standalone) > login do Gustavo.

Reel de teste (só para quem não segue; é o padrão do `rascunho.py`, `--publico` desliga):

```json
{"__type":"instagram-standalone","post_type":"post","is_trial_reel":true,"graduation_strategy":"MANUAL"}
```

## TikTok

Fonte: docs.postiz.com, self-host/providers/tiktok (lida em 18/12/2026).

- App "Linear Craft" em developers.tiktok.com: produção `7720750303934564370`, sandbox "postiz" `7720736266349987847`. Login Kit e Content Posting API (Direct Post).
- Escopos: os 6 que o Postiz pede (`user.info.basic`, `user.info.profile`, `user.info.stats`, `video.list`, `video.publish`, `video.upload`). Sem todos, a conexão falha.
- `~/postiz/.env` tem hoje as chaves do **sandbox**. Depois da aprovação, troque pelas de produção, rode `./instalar.sh` e reconecte as duas contas.
- Sandbox: a conta precisa estar em "Target users" do sandbox.
- Redirect: `https://postiz.linearcraft.dev/integrations/social/tiktok`. **Só https.**
- Termos e privacidade (exigidos pelo TikTok): `https://postiz.linearcraft.dev/terms/` e `/privacy/`, servidos pelo container `postiz-site` (caddy, pasta `~/postiz/site`, fonte `postiz/site/`). O túnel manda `/terms`, `/privacy` e o arquivo `tiktok*.txt` de verificação para ele.
- Mídia por `PULL_FROM_URL`: o domínio da mídia precisa estar verificado no app do TikTok.
- **Sem auditoria do TikTok**: todo post sai privado (`SELF_ONLY`), no máximo 5 contas por 24 h, e **a conta inteira** precisa estar privada. Senão: `unaudited_client_can_only_post_to_private_accounts` (no Postiz: "App not approved for public posting").
- O editor do Postiz abre com "Public to everyone". Antes da aprovação, troque para "Self only".
- Trocar de conta TikTok no connect: o TikTok autoriza sozinho a conta logada. Pegue a URL em `GET /api/integrations/social/tiktok`, acrescente `disable_auto_auth=1` e use "Mudar de conta".
- `content_posting_method`: use `DIRECT_POST`. `UPLOAD` só manda para a caixa de entrada do app do TikTok.

## Limites por rede (como o Postiz trata)

| | Instagram | TikTok |
|---|---|---|
| Vídeo | MP4, até 100 MB no Postiz; 1 vídeo por Reel | até 287,6 MB no Postiz |
| Carrossel | até 10 itens (imagem ou vídeo) | carrossel de fotos (`autoAddMusic` só em foto) |
| Legenda | 2.200 caracteres | 150 caracteres na legenda; título até 90 |
| Teste | Reel de teste (`is_trial_reel`) | sem auditoria: só privado |

Fontes: postiz-agent `SUPPORTED_FILE_TYPES.md` e `PROVIDER_SETTINGS.md` (lidas em 18/12/2026). Lacunas de fonte: o limite de 10 itens e 2.200 caracteres do Instagram vem da doc da Meta e não foi relido nesta sessão.

## Regra

Publicar é público. O agente deixa em rascunho ou agendado, mostra vídeo, texto, conta e horário, e só publica com o OK do Gustavo.
