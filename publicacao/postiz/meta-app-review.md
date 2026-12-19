# Meta App Review for Postiz keyword DMs

Goal: Postiz sends a DM to anyone who comments a keyword on a post of @civitasly or @urbanifybr. Today it works only for accounts with a role in the app. The Meta app needs Advanced Access to do it for everyone.

- App: "Civitasly Marketing" (`2672278289886664`), Instagram app "Civitasly Marketing-IG" (`1356576712986166`). Gustavo chose to reuse this app on 18/12/2026.
- Review: submission `2673068609807632`, sent on 19/12/2026 with Gustavo's OK. Status: in review (Meta says most reviews take up to 20 days).
- Permissions in the draft: `instagram_business_basic`, `instagram_business_manage_comments`, `instagram_business_manage_messages`, `public_profile`.
- Removed from the draft on 18/12/2026 (Civitasly MKT ads items, not used by Postiz): Marketing API Access Tier, `pages_show_list`, `business_management`, `ads_read`, `pages_read_engagement`, `ads_management`, `instagram_business_content_publish`, `instagram_business_manage_insights`. To add one back: Casos de uso > Personalizar > Adicionar à análise do app.
- Already done in the draft: Verificação, Configurações do app, Tratamento de dados.
- 19/12/2026: the three permission descriptions, the screencasts and the reviewer instructions went into the submission (the live text in Meta is the final version). The reviewer email and password are in the "test credentials" field (accesscode-web-1). Video upload failed in one Chrome profile with a Meta error and worked in another.
- After the result: delete the test automation "TESTE DM (apagar)" and rotate the reviewer password (it was exposed on 19/12/2026).
- Screencasts: `~/postiz/review/meta-review-1-basic.mp4` for instagram_business_basic, `meta-review-2-comments-dm.mp4` for manage_comments and manage_messages. Copies are in the Mac Downloads folder.
- Keep the Postiz automation "Comments with GUIDE" (channel civitasly) and post `DePAY8LkbtD` live until Meta finishes the review: the reviewer instructions point to them.

## Webhook

- Postiz endpoint: `https://postiz.linearcraft.dev/api/public/automations/instagram` (GET verification tested: right token 200, wrong token 403).
- Verify token: `AUTOMATIONS_VERIFY_TOKEN` in `~/postiz/.env`. Never copy the value here.
- Before: the callback pointed to `https://mkt.civitasly.com/api/meta/webhook`. After the change, Civitasly MKT receives comments only through Zernio.

## What Gustavo must do (Claude does not type tokens or passwords)

1. In the Meta app: Casos de uso > API do Instagram > Configuração da API com login do Instagram > 3. Configurar webhooks. Set the callback URL above, paste the verify token from `~/postiz/.env`, then click "Verificar e salvar". Keep `comments` subscribed. Also subscribe to `messages` if it is listed.
2. Reviewer login: created on 18/12/2026 (user "Meta Reviewer", role USER, in the main organization). The email and password are in `~/postiz/review/revisor-meta.txt` (chmod 600). Paste them only in the "Instruções para o analista" field. Claude does not type passwords in web forms.

## What Claude does after step 1

1. Reconnect both Instagram channels in Postiz to grant `instagram_business_manage_messages`.
2. Create one test automation on a post and test it with a tester account comment (needs Gustavo's OK, because the comment is public).
3. Record three screencasts and fill the forms below.
4. Stop before "Enviar para análise" and ask Gustavo.

## Text for the forms (English, for the reviewer)

### instagram_business_basic

Linear Craft is our self-hosted content calendar (Postiz) at postiz.linearcraft.dev. Our team uses it to schedule posts and to answer comments on our own two Instagram business accounts (@civitasly and @urbanifybr). We request instagram_business_basic to connect each Instagram business account and show its username and profile picture in the channel list, so the team can pick the account when it schedules a post or sets up a comment automation. It is also a dependency of instagram_business_manage_comments and instagram_business_manage_messages.

How to test: log in with the reviewer account in the instructions. Click "Add Channel" > "Instagram (Standalone)" and connect your Instagram business account. The username and picture show in the left channel list.

### instagram_business_manage_comments

When we schedule a Reel, we attach a keyword to it (for example "GUIDE"). Our app receives the comments webhook for our account. When a comment on that post contains the keyword, the app replies once under the comment ("Thanks! Check your DMs."). We use this permission only to read new comments on our own posts and to post that one public reply. We do not moderate, hide or delete comments, and we do not read comments on other accounts.

How to test: open a scheduled post with an automation, or create one in "Automations". Comment the keyword on that post from another Instagram account. Within seconds a public reply appears under the comment.

### instagram_business_manage_messages

The same automation sends one private reply (Instagram private reply to a comment) to the person who commented the keyword. The DM carries what the video promised: a link to a guide or PDF, and, for Civitasly, a discount code for new customers. We send one message per comment, within 7 days of the comment, and only to people who commented the keyword. We do not send bulk or promotional messages to people who did not comment.

How to test: after the comment in the previous step, open the DMs of the commenting account. A message from our account arrives with the link.
