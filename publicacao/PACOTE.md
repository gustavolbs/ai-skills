# Pacote: peças prontas para postar

Junte as peças aprovadas numa pasta só, com legendas, texto alternativo e checagem de claims. O pacote é o fim da fábrica. Publicar é outra decisão, fora destas skills.

## Quando usar

Depois que o Gustavo aprova as peças (Reel, carrossel ou os dois). Peça não aprovada não entra.

## Passos

1. **Crie a pasta** `publicacao/pacotes/AAAA-MM-DD-<marca>-<tema>/`. Ela fica fora do git (`publicacao/.gitignore`).
2. **Copie as peças** sem renderizar de novo:
   - Reel: `reel/<nome>-v<n>.mp4`, 1080x1920.
   - Carrossel: `carrossel/s1.png` ... `sN.png`, 1080x1350 (saída de `carrossel/<modelo>/<marca>/out/`).
3. **Escreva uma legenda por peça** com a skill `ig-caption`:
   - Reel = Job A. O vídeo já tem o gancho. A primeira linha é o pedido (ex.: "Conta nos comentários...").
   - Carrossel = Job B. A primeira linha é o gancho e repete a capa com outras palavras.
   - Um pedido só por legenda. Até 3 hashtags, no fim. Sem link.
   - Coloque 2 ou 3 termos de busca como frase normal no corpo (ex.: "buraco na rua", "zeladoria urbana").
   - Verifique: `python3 ~/.claude_personal_home/skills/ig-caption/caption.py legenda-reel.txt --keywords "termo 1,termo 2"`.
   - O aviso `ONE ASK` sai mesmo com pedido em português: o detector só lê inglês. Confira o pedido a olho e diga isso no LEIAME.
   - Salve como `legenda-reel.txt` e `legenda-carrossel.txt`.
   - Reel para TikTok: escreva também `legenda-tiktok.txt`, até 150 caracteres.
4. **Escreva o texto alternativo** do carrossel em `alt-carrossel.txt`: uma linha por slide, com o que a imagem mostra e o texto do slide.
5. **Cheque os claims** de cada legenda e de cada slide contra a ficha da marca (seção "Não dizer"):
   - Urbanify: `conteudo/gestao-de-conteudo/fichas/urbanify.md`.
   - Civitasly: `deedscope/docs/marketing/mensagens.md` e `marketing/claims/`.
   - Anote no LEIAME cada frase que ficou em dúvida. Não corrija em silêncio.
6. **Escreva o `LEIAME.md`** com o modelo abaixo.
7. **Crie o rascunho no Postiz** (só com o pacote aprovado):
   `python3 publicacao/rascunho.py publicacao/pacotes/<pacote> --marca <civitasly|urbanify> [--peca reel|carrossel] [--publico] [--agendar] [--sem-ia] [--de-novo] [--quando AAAA-MM-DDTHH:MM-03:00]`
   - Precisa de `POSTIZ_API_KEY` em `~/postiz/api.env`. Contas em `publicacao/contas.json`.
   - Por padrão o script só cria rascunho. Sem `--quando`, a data sugerida é amanhã às 18:00. `--agendar` troca o rascunho por agendamento de verdade (`type: schedule`) em `--quando`: só a rotina `publicacao/fila` usa, depois do OK do Gustavo. Publicar fora da fila fica na interface do Postiz.
   - Ao terminar, o script grava `postiz.json` na pasta do pacote: ids dos rascunhos por rede, data e flags. Nunca grava a chave.
   - Se `postiz.json` já existe, o script para sem chamar o Postiz (evita rascunho duplicado). `--de-novo` roda de novo de propósito e cria outro rascunho.
   - Sem conta TikTok conectada, ele cria só o do Instagram e avisa. Carrossel não vai ao TikTok nesta versão.
   - No TikTok em sandbox o post sai `SELF_ONLY` até a auditoria. Rótulo de IA ligado por padrão; `--sem-ia` desliga. O Reel do Instagram sai como teste (`is_trial_reel`) por padrão; `--publico` desliga.

## Modelo do LEIAME

```markdown
# Pacote: <Marca>, tema <tema> (DD/MM/AAAA)
Perfil: @<perfil>. Nada publicado.

| Peça | Arquivo | Legenda | Extra |
|---|---|---|---|
| Reel <dur> s, 1080x1920 | reel/<arquivo>.mp4 | legenda-reel.txt | capa: <quadro> |
| Carrossel <N> slides, 1080x1350 | carrossel/s1..sN.png | legenda-carrossel.txt | alt-carrossel.txt |

- Origem: <modelo de vídeo e versão aprovada>; <modelo de carrossel e pele> (commit).
- Claims: <o que foi checado e o que ficou em dúvida>.
- Verificador de legenda: <resultado; avisos e por que não valem>.
- Ordem sugerida: <ex.: Reel primeiro, carrossel 2 a 3 dias depois>.
```

## Pronto quando

- Toda peça da pasta foi aprovada pelo Gustavo.
- Cada peça tem legenda verificada, e o carrossel tem texto alternativo.
- O LEIAME lista as dúvidas de claims, ou diz que não há.

Exemplo: `publicacao/pacotes/2026-12-18-urbanify-buraco/` (só no WSL).
