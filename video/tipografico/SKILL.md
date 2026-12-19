---
name: tipografico
description: Cria vídeos verticais 9:16 da família Tipografia e recorte, em que o texto do roteiro é a imagem principal, com recortes de objeto e sem personagem. Escolhe entre Colagem, Colagem animada e Tipográfico (modelo Buraco), e monta a Colagem animada e o Tipográfico. Use quando pedirem vídeo tipográfico, letra grande em fundo chapado, colagem animada, página de documento que vira, ou número que conta até a prova.
---

# Vídeo tipográfico (aprovado pelo Gustavo em 18/12/2026)

Regras comuns (roteiro, aprovação, uptime, som, voz): `video/COMUM.md`.

Esta skill guarda a **lógica visual** da família. O roteiro vem sempre da skill `gestao-de-conteudo`. Cores, fontes, objetos, assunto e números mudam a cada vídeo. Nunca entregue a amostra com outro texto.

## 1. Escolha o layout

| Layout | Quando usar | Onde está | Estado |
|---|---|---|---|
| **Colagem** | Cada ideia vira uma folha montada à mão; a folha nova cobre a anterior | `video/colagem/SKILL.md`  | lógica aprovada 18/12 |
| **Colagem animada** | O roteiro tem uma afirmação e um **número verdadeiro**; a página de documento fica e o conteúdo troca até a prova | esta skill, seção 2, e `video/colagem-animada/TEMPLATE.md` | lógica e teste aprovados 18/12 |
| **Tipográfico** (modelo Buraco) | Letra grande e pesada em fundo chapado, um elemento fixo, narrado | seção 3 desta skill, `README.md` desta pasta e `buraco-na-frase/` | Reel `buraco-na-frase` v6, voz Will PT, aprovado pelo Gustavo em 18/12/2026 |

- Sem número verdadeiro no roteiro: não use a Colagem animada. Use a Colagem.

## 2. Colagem animada, passo a passo (Raea: `video/raea.md`)

Leia antes: `video/colagem-animada/TEMPLATE.md` (6 obrigatórios, variáveis, 13 regras, checagem). Exemplo aprovado: `video/colagem-animada/exemplo-patricia/` (`video.tsx`, `ESCOLHAS.md`). Números da amostra: `video/colagem-animada/MEDIDAS.md`, só como exemplo.

1. **Roteiro:** receba-o pronto da `gestao-de-conteudo`. Confira que traz um número verdadeiro e a frase que ele prova.
2. **Folhas:** a ordem vem do roteiro. Dê um papel a cada folha (anúncio, afirmação, ponte, prova, nome). A folha antes da prova termina em aberto (dois-pontos).
3. **Escolhas:** escreva `ESCOLHAS.md` na pasta do vídeo, com a escolha de cada variável e o motivo tirado do roteiro. Pelo menos 4 diferem de `video/colagem-animada/MEDIDAS.md`. As 4 mudanças vêm do roteiro e da marca (cor, fonte, recorte, assunto); a estrutura e o ritmo seguem o TEMPLATE.
   - Cores: só os tokens da marca ou do app (Civitasly: `deedscope/apps/mobile/lib/theme.ts`).
   - Saída: uma interferência diferente por folha (faixas, fatias, salto de quadro, sinal fora do ar, quadro chapado). Quando der, a saída faz o que o texto diz.
4. **Recortes:** objeto comum e atual, que se reconhece em 1 s. Todos com o mesmo tratamento: foto em tons de cinza, como recorte de jornal. Nada de ilustração junto de foto, nem retícula.
   - Fonte: CC0 ou domínio público (Commons com `haswbstatement:P275=Q6938433`, Cleveland Museum Open Access). Baixar só com OK do Gustavo: diga arquivo, fonte e tamanho.
   - Recorte com `video/colagem-animada/exemplo-patricia/recorta.py` (fundo liso) ou `recorta2.py` (`escuro`, `cor`, `caixa`). Registre a origem em `video/colagem-simples/recortes/LICENCAS.md`.
5. **Fontes:** Anton (voz pesada) e Instrument Serif (voz leve e moldura), SIL OFL, em `video/colagem-simples/fontes/`. Fonte nova pede OK antes de baixar.
6. **Código:** copie `exemplo-patricia/video.tsx` para a pasta de trabalho. Troque texto, tempos (`ini`), cores, recortes e o mapa de saídas (`SAIDAS`, `TIPOS`). Fontes e recortes ficam em `media/`.
7. **Confira parado:** renderize um quadro por folha e os 5 quadros de cada saída. Monte uma folha de quadros com `ffmpeg ... xstack` e olhe.
8. **Render final:** veja o `uptime` (load acima de 12, espere). Um render por vez. Renderize em PNG e codifique com ffmpeg a 24 qps.
9. **Confira o MP4:** responda a checagem do `TEMPLATE.md`. Mostre ao Gustavo (veredito: `video/COMUM.md`).

## 3. Tipográfico (modelo Buraco), passo a passo

Modelo do Reel Urbanify "Tem um buraco nesta frase" (`buraco-na-frase/`, v6, voz Will PT, aprovado em 18/12/2026). Leia antes: `README.md` (regras de leitura) e `buraco-na-frase/LEIA.md`.

1. **Roteiro:** receba-o pronto da `gestao-de-conteudo`. Uma frase por cena, com um elemento fixo no mesmo ponto (no exemplo, o buraco).
2. **Voz:** `python3 video/voz/voz.py <roteiro.md> <saida> --perfil urbanify` (modelo `eleven_flash_v2_5`). Antes, procure a frase em `video/voz/BANCO.md`. Gasta crédito: só com OK. Guarde `voz.mp3` e `palavras.json`.
3. **Telas paradas:** fundo chapado que alterna as cores da marca, letra grande e pesada, texto entre 250 e 1.650 px de altura (`exemplo/telas.py`, `exemplo/telas.png`). Mostre as telas e espere o OK antes de animar.
4. **Código:** copie `buraco-na-frase/buraco.tsx` e leve junto `formas.json` e `formas.py` (letras e buraco como forma SVG), `logo.ts` (troque pelo logo da marca), `fonte.woff2` e `package.json`. Os tempos das cenas ficam em `C`; o de cada palavra, em `fala(...)`.
5. **Fala-guia e `MAPA`:** a animação foi desenhada no tempo de uma fala-guia (`will/vozes/final.mp3`). Para outra fala, gere o `MAPA` (frame da fala nova, frame do desenho), palavra a palavra, com os tempos de `palavras.json`. O formato está em `buraco.tsx`, perto da linha `const MAPA`. Nas pausas maiores, a tela segura parada antes da troca.
6. **Regras de leitura** (`README.md`): a frase entra inteira no começo da cena (cascata de cerca de 10 quadros) e fica até a próxima; um movimento por frase; troca de cena curta (cerca de 6 quadros), logo antes da próxima frase. Mude uma coisa por vez, em trecho curto.
7. **Prévia no navegador:** `bun install`, `bash raea-previa/junta.sh` e `python raea-previa/render.py fotos 0,30,150,...` (folha de quadros) ou `python raea-previa/render.py video` (gera `mudo.mp4`). O caminho do Chrome está fixo para Linux. Confira a folha de quadros.
8. **Render final no Raea:** rode os comandos de `buraco-na-frase/LEIA.md` numa pasta do Windows com `buraco.tsx`, `formas.json`, `logo.ts`, `package.json` e `media/fonte.woff2`. O Raea gera os PNG e o `ffmpeg` faz o encode, porque o encoder do Raea escurece as cores. Testado em 19/12: 498 quadros em cerca de 19 s, encode em cerca de 3 s.
9. **Voz no vídeo:** misture a voz ao `mudo.mp4` com o `ffmpeg` do `LEIA.md` (normalização de volume). Só a narração, sem música nem efeito.
10. **Confira o MP4:** mostre ao Gustavo (veredito: `video/COMUM.md`).

## 4. Raea (Windows, chamado do WSL)

Notas e comandos comuns: `video/raea.md`. Para a Colagem animada, a chamada é `raea render video.tsx --at 0,1,...,263 -o q/` e o encode é a 24 qps a partir dos PNG.

## Custo

264 quadros (11 s, 1080 × 1920) renderizam em cerca de 12 s, e o encode leva menos de 1 min. O Buraco (498 quadros, 16,6 s) levou cerca de 19 s no Raea e 3 s no encode.

## Limites

- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`). Sem crédito na tela.
- A réplica (`video/colagem-animada/replica/`) é estudo interno. Nunca publique nem copie marca, pessoa ou imagem da referência.
- Civitasly, "Não dizer" (`conteudo/gestao-de-conteudo/fichas/civitasly.md`): o assistente não salva nem cobra sozinho, nada de "grátis" perto de aluguel, nem beta, depoimento ou número de resultado. Não imite o WhatsApp.
