---
name: colagem
description: Cria vídeos verticais 9:16 em que cada ideia do roteiro vira uma folha montada à mão, com texto em duas vozes, recorte de gravura ou foto e uma ênfase por folha, trocada por um movimento físico. Use quando pedirem layout Colagem, colagem ilustrada, recorte e papel, ou um Motion de texto com folhas de papel ou Animação narrada com cara de feito à mão.
---

# Vídeo Colagem

Regras comuns (roteiro, aprovação, uptime, som, voz): `video/COMUM.md`.

Esta skill guarda a **lógica visual**. O roteiro vem sempre da skill de conteúdo (`conteudo/gestao-de-conteudo`).
Paleta, superfície, sinal de montagem, fontes, recortes, composição e ritmo mudam a cada vídeo.

Leia antes de montar:
- `TEMPLATE.md`: 8 elementos obrigatórios, variáveis, regras de relação, formato e checagem.
- `teste-seu-jorge/folhas.html` e `LEIA.md`: um vídeo de 20 s montado por essa lógica (aprovado em 18/12/2026). Copie a estrutura do código, não as escolhas.
- `MEDIDAS.md`: como a amostra fez, com números. Só exemplo.
- Variante com movimento contínuo: `video/colagem-animada/TEMPLATE.md`.

## Passo a passo

1. **Roteiro:** receba-o pronto. Confira o formato: Colagem serve a **Motion de texto** (15–20 s, sem fala) e **Animação narrada** (60–90 s). Demonstração do app não usa Colagem. Se o pedido é só um trecho, a última folha do trecho faz o papel de fecho (regra 7) e não há laço.
2. **Folhas:** divida o roteiro em ideias. Uma ideia, uma folha, com **no máximo 12 palavras** (cerca de 5 s de fala). Ideia mais longa vira duas folhas. Em cada folha, marque as palavras da voz pesada (quem lê só elas entende a ideia) e a ênfase dominante. Registre tudo no `LEIA.md` da pasta (modelo: `teste-seu-jorge/LEIA.md`).
3. **Variáveis:** no mesmo `LEIA.md`, escreva a escolha de cada variável do `TEMPLATE.md` e o motivo tirado do roteiro. Pelo menos 4 diferem de `MEDIDAS.md` (texto e imagem não contam).
   - Paleta: parte das cores da marca do projeto. Se não bastam, some cores que combinem. 2 a 4 cores, contando fundo e tinta.
   - Contraste: texto pequeno ≥ 4,5:1 sobre o fundo; texto grande (voz pesada) ≥ 3:1. Calcule antes.
   - Uma ênfase dominante por folha. O recorte só é a ênfase quando a folha não tem outra; com tarja, cor ou carimbo, o recorte é apoio e fica menor.
   - Folhas seguidas contrastam em pelo menos 2 pontos.
4. **Recortes:** o recorte é obrigatório no vídeo, não em toda folha.
   - Licença: só domínio público ou CC0. CC BY e CC BY-SA ficam de fora (pedem crédito na tela).
   - Onde buscar: Wikimedia Commons. A busca por texto erra muito e dá 429; liste uma categoria (`generator=categorymembers`, ex. `Category:Gossip in art`) e leia `extmetadata.LicenseShortName`. Espere alguns minutos depois de um 429.
   - **Veja cada imagem antes de usar.** O nome do arquivo engana: uma "árvore" era um galo; um "saco de pão" tinha escrita chinesa.
   - O recorte não pode contradizer a palavra (lampião aceso em "apagado"): troque o recorte ou a ênfase.
   - Baixar só com OK do Gustavo: diga arquivo, fonte e tamanho da miniatura de 1400 px. Guarde em `<pasta>/recortes/` e registre origem, URL e licença no `RECORTES.md` da pasta.
   - `scripts/recorta.py` serve para gravura de fundo claro. Água-forte ou foto com fundo cheio: use como recorte retangular de papel (borda clara e leve giro).
5. **Fontes:** use as de `fontes/` (OFL) ou a fonte da marca. Copiar a fonte do repo do projeto também pede OK. O Raea lê `ttf`, `woff` e `woff2`; o caminho do `@font-face` é relativo ao HTML, na pasta de trabalho. `fitLines()` foi calibrado para a Anton (estreita): com fonte larga, baixe as larguras-alvo.
6. **Voz:** sem fala no Motion de texto. Na Animação narrada, os tempos de cada palavra vêm de `palavras.json`, gerado por `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>` (modelo `eleven_flash_v2_5`; frases prontas em `video/voz/BANCO.md`). Gerar voz gasta crédito: peça OK antes. Sem voz (teste), estime e avise: cada palavra leva 0,10 s + 0,06 s por letra; some 0,2 s depois de vírgula ou dois-pontos e 0,35 s depois de ponto. Quando a voz chegar, troque a estimativa pelos tempos do alinhamento.
7. **Escreva `<pasta>/folhas.html`** a partir de `teste-seu-jorge/folhas.html`. Copie também `roda.sh` e troque nele a pasta de trabalho, as linhas que copiam fontes e recortes, e o nome do MP4.
   - `LINES`: `[folha, voz, tamanho ou largura-alvo, x, y, cor, texto]`. A voz pesada recebe largura-alvo e `fitLines()` acha o tamanho da fonte.
   - **Ajuste `data-duration`** do `<body>` ao fim real (`END` ÷ qps, arredondado para cima). O Raea corta o render nessa duração.
   - Folha parada: com voz, até o fim da fala da folha. Sem voz, o tempo de ler a folha duas vezes, no mínimo 1,5 s (o `HOLD` de 0,8 s do teste é curto).
   - A troca de folha é um movimento com direção; escolha qual (a nova sobe e cobre, a atual é puxada para cima, desliza de lado). Para puxar a atual, empilhe as folhas com `z-index` decrescente. Nunca dissolve, gira ou dá zoom.
8. **Confira parado:** `./roda.sh 0,24,48,...` (um quadro por segundo) renderiza só esses quadros. Veja cada folha depois da última peça assentar.
9. **Render final:** veja o `uptime` (com load acima de 12, espere). `./roda.sh` sem argumento renderiza tudo e gera o MP4. Um render por vez, em background.
10. **Confira o MP4:** monte uma folha de quadros (`ffmpeg -i <mp4> -vf "select='not(mod(n\,40))',scale=216:-1,tile=13x2" -frames:v 1 folha.png`) e responda as 6 perguntas de "Como conferir" do `TEMPLATE.md`. Mostre ao Gustavo e espere o veredito.

## Regras aprendidas (Raea, motor HTML)

- `performance.now()` é virtual: dirija a linha do tempo por um laço de `requestAnimationFrame`.
- Notas gerais do Raea (arredondamento de texto, encoder): `video/raea.md`.
- Conteúdo posto por `innerHTML` não tem layout antes de um quadro: meça dentro do laço, em fases (`phase`).
- `display:none` zera a medida. Esconda folha com `opacity:0`.
- Uma linha `position:absolute` não encolhe ao texto: meça os `span` das palavras com `getBoundingClientRect`.
- Mover nó no DOM trava o render e `<img>` criada por script falha. Deixe o esqueleto fixo no HTML.
- Funcionam: `clip-path: polygon(...)` (rasgo), `box-shadow`, `border` em `<img>`, gradientes.
- Texto do carimbo: `white-space: nowrap` e caixa larga o bastante, senão a última palavra cai para fora.
- Acento de palavra grande (Â, É, Ã) sobe acima da caixa medida: deixe folga para a linha de cima e suba a tarja atrás da palavra, senão ela cobre o acento.
- Área segura (regra 10): nada importante no quarto de baixo, abaixo de 1440 px.

## Custo

Raea no Windows a partir do WSL: cerca de 3 min a cada 20 s de vídeo (480 quadros em 1080 × 1920), com o encode.

## Limites

- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`).
- A amostra de referência (`replica/`) é estudo interno: nunca publique nem copie marca, personagem ou imagem dela.
