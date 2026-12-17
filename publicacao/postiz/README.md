# Postiz na própria máquina

Agenda e publica Reels, **Reels de teste**, carrosséis, imagens e stories, em várias contas. Tem MCP, então o Claude agenda direto.

**Estado: arquivos validados (`docker compose config`), instalação real ainda não feita.**

## O que precisa

- Uma máquina que fique ligada, com Docker. 2 GB de memória é o mínimo, 8 GB é o recomendado. Desligada, não publica.
- Um endereço `https` público: o Instagram busca o vídeo por ele, e o login volta por ele. `localhost` não serve para publicar.
- Um app no Meta for Developers com Instagram Login, e contas profissionais.

## Passos

1. `./instalar.sh`. Gera as senhas em `~/postiz/.env` (nunca vai para o repositório) e sobe em `http://localhost:4007`.
2. Criar a conta de dono. Depois, `DISABLE_REGISTRATION=true` no `.env`. **Só então abrir para a internet**, senão qualquer um se cadastra.
3. Túnel no Cloudflare apontando o endereço para `http://postiz:5000`. O token vai em `TUNNEL_TOKEN`.
4. `./instalar.sh https://endereco`. Atualiza a URL e liga o túnel.
5. App da Meta: retorno em `https://endereco/integrations/social/instagram-standalone`; ID e segredo em `INSTAGRAM_APP_ID` e `INSTAGRAM_APP_SECRET`; cada conta entra como testadora. Rodar `./instalar.sh` de novo.
6. No Postiz, adicionar o canal "Instagram (Standalone)".
7. MCP no Claude: `https://endereco/mcp-oauth-dynamic`.

## Reel de teste

Na configuração do post:

```json
{"__type":"instagram-standalone","post_type":"post","is_trial_reel":true,"graduation_strategy":"MANUAL"}
```

`MANUAL`: a pessoa libera para os seguidores no app do Instagram. `SS_PERFORMANCE`: o Instagram libera sozinho se for bem. Um vídeo só por post, em MP4.

## Regra

Publicar é público. O agente deixa agendado ou em rascunho e mostra vídeo, texto, conta e horário antes; só publica com o OK.
