# Guia para o Claude Code: instalar o Postiz no WSL

O Gustavo não roda comandos: faça tudo e peça só o que está marcado com **Gustavo**. Nunca mostre, peça no chat ou grave no repositório senha, token ou o conteúdo do `.env`.

Os scripts foram testados com Docker e Cloudflare simulados. Se algo falhar, ache a causa, corrija aqui e registre no README.

## 1. Conferir a máquina

- WSL 2 com systemd (`cat /proc/1/comm` dá `systemd`), 8 GB livres de memória e 50 GB de disco.
- Docker com Compose 2.24 ou mais novo (`docker compose version`). Se já houver Docker Desktop ligado ao WSL, use-o. Se não houver nenhum, instale o Docker Engine pelo repositório oficial; a senha do `sudo` é do **Gustavo**.
- Portas 4007 e 7233 livres. Não pare nada que já esteja rodando: se houver conflito, pergunte.
- Não rode `wsl --shutdown`: derruba você e tudo o que estiver aberto no WSL.

## 2. Subir local

```bash
./instalar.sh
```

Clone e dados ficam em `~/postiz`, no disco do Linux, nunca em `/mnt/c`.

**Gustavo:** abrir `http://localhost:4007` no Chrome e criar a conta de dono.

## 3. Fechar o cadastro e abrir na internet

Confirme que a conta existe, troque para `DISABLE_REGISTRATION=true` em `~/postiz/.env` e rode:

```bash
./publicar.sh postiz.linearcraft.dev
```

**Gustavo:** autorizar `linearcraft.dev` na página do Cloudflare que abrir. Não mexa em outros registros do domínio. Se `post` já existir no DNS, pare e pergunte.

Confira: a página abre em https, uma aba anônima não consegue criar conta, e uma imagem enviada abre pelo endereço público.

## 4. Deixar sempre ligado

```bash
powershell.exe -ExecutionPolicy Bypass -File "$(wslpath -w manter-wsl-ligado.ps1)" -Distro "$WSL_DISTRO_NAME"
```

- Dispensável se usar Docker Desktop com início automático.
- Veja com `powercfg.exe /query SCHEME_CURRENT SUB_SLEEP STANDBYIDLE` se o PC suspende na tomada. **Gustavo:** só mude com o OK dele.
- Teste: feche os terminais do WSL, espere 2 minutos e abra o endereço pelo celular.

## 5. Ligar o Instagram

Precisa de um app no Meta for Developers com Instagram Login e conta profissional.

- Endereço de retorno: `https://postiz.linearcraft.dev/integrations/social/instagram-standalone`
- Cada conta entra como "Instagram Tester" e aceita o convite no Instagram.
- **Gustavo:** colar ID e segredo do app do Instagram em `INSTAGRAM_APP_ID` e `INSTAGRAM_APP_SECRET`, direto no `~/postiz/.env`.
- Rode `./instalar.sh` de novo. No Postiz, adicione o canal "Instagram (Standalone)". O login é do **Gustavo**.

## 6. Ligar o Claude

Conector personalizado em claude.ai: `https://postiz.linearcraft.dev/mcp-oauth-dynamic`. No Claude Code:

```bash
claude mcp add --transport http postiz https://postiz.linearcraft.dev/mcp-oauth-dynamic
```

Pronto quando a ferramenta de listar integrações mostrar a conta. **Não publique nada como teste.**

## 7. Encerrar

Atualize o estado no README, faça commit e diga em poucas linhas o que ficou no ar e o que falta.
