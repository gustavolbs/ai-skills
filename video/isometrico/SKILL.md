---
name: isometrico
description: Cria vídeos verticais 9:16 em que os números da fala fazem um mundo em grade crescer em volta de um ponto fixo, visto em isométrico, com cartões de dado que contam e legenda palavra por palavra. Use quando pedirem layout Isométrico, cidade que cresce, número que vira tamanho ou dado encenado num tabuleiro.
---

# Vídeo Isométrico

Esta skill guarda a **lógica visual**. O roteiro vem sempre da skill de conteúdo (`conteudo/gestao-de-conteudo`).
O que cresce, o ponto focal, os cartões e a paleta mudam a cada vídeo.

Leia antes de montar:
- `TEMPLATE.md`: elementos obrigatórios, variáveis, regras que ligam as partes e formato fixo.
- `exemplos/pizzaria/filme.js`: um trecho de 11 s montado por essa lógica. Copie a estrutura, não o conteúdo nem as cores.
- `MEDIDAS.md` e `REFERENCIA.md`: medidas da referência, só como amostra.

Depende de `video/maquete` (motor e `scripts/render.py`) e de `video/low-poly` (motor `mundo.js`). Instale as três skills juntas.

## Quando usar

O roteiro precisa ter **números**: pelo menos um que sobe (pessoas, pedidos, reais, cidades). Sem número, use outro layout (Maquete, por exemplo).

## Passo a passo

1. **Roteiro:** receba-o pronto. Marque cada número da fala, a palavra em que ele é dito e a última palavra do vídeo.
2. **Variáveis:** escolha o que cresce, o ponto focal, os cartões e a paleta. Escreva-as no topo do `filme.js`.
   - Paleta do mundo: tons suaves tirados da marca do projeto. Cada tipo de objeto tem sua cor.
   - Cor de destaque: a cor mais forte da marca. Ela marca só dado e foco.
   - Procure os tokens da marca no repo do projeto (ex.: Urbanify em `packages/tokens/src/theme.ts`).
3. **Tempos da fala:** com voz pronta, os tempos de cada palavra vêm do alinhamento do ElevenLabs ou de `video/transcricao` (`alinha`). Sem voz, estime os tempos (cerca de 2,5 palavras por segundo) e avise. Gerar voz gasta crédito: só com OK do Gustavo.
4. **Escreva `<pasta>/filme.js`** com `function filme(MQ)`, que devolve `t => S`:
   - `S.cena`: tabuleiro, ponto focal, objetos e cartões, montados uma vez fora do `t => ...`;
   - `S.cam`: `{p, a, f}`. Lente `f` 9, câmera a cerca de 200 de distância, mira abaixo do centro para o tabuleiro ficar na faixa de cima;
   - `S.fundo`: gradiente suave numa função `(ctx, W, H)`;
   - `S.extra(ctx)`: desenha a legenda por cima.
5. **Monte com as peças de `video/maquete/motor/maquete.js`:** `bloco`, `cil`, `bola`, `pino`, `palco`, `mat` e `geoR`. Antes de criar uma peça, procure-a lá.
6. **Ligue número e mundo:** uma só curva de contagem (ex.: `1-(1-u)^3.3`) move o número do cartão e o nascimento dos objetos. Cada objeto nasce no tempo em que a contagem passa pela fração dele.
7. **Cartões:** um por número, cada um num ponto próprio do tabuleiro. Entra com mola, conta em 0,6 a 0,8 s e chega ao valor final na palavra. A câmera avança até ele em 0,2 a 0,3 s.
8. **Confira parado:** `python3 video/maquete/scripts/render.py <pasta>/filme.js <saida> 1 31 73 ...`, com pelo menos um quadro por cartão. Monte a folha e confira as 8 regras do `TEMPLATE.md`.
9. **Render final:** veja o `uptime` (com load acima de 12, espere). Renderize em lotes de 30 quadros: `render.py ... <saida> 1-30 --escala 1080x1920`, depois `31-60` e assim por diante. Junte com `ffmpeg -framerate 30 -i <saida>/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18`. Por último, junte o áudio.
10. **Confira o MP4:** monte uma folha com 1 quadro a cada 20 e procure:
    - objeto que nasce no ponto focal ou na frente do cartão;
    - número do cartão diferente do número da legenda no mesmo quadro;
    - cartão listrado (piscando);
    - legenda sobre o tabuleiro.

## Regras aprendidas

- Com a câmera longe, superfícies a menos de 0,07 uma da outra piscam (z-fighting). O fundo do cartão fica a 0,1 atrás da face.
- O cartão é um plano com textura de canvas (640 × 470), largo o bastante para ler no celular: 3,6 de largura no tabuleiro de 15.
- A fonte da legenda (`Lg`) tem espaço estreito. Use um vão fixo de 24 px entre as palavras.
- Cores com `convertSRGBToLinear()` e luz ambiente baixa (cerca de 0,8). Sem isso, tudo fica lavado.
- Número pequeno (1, 2) não conta: aparece pronto na palavra.
- No fim, a câmera chega perto e a frente do tabuleiro pode alcançar a faixa da legenda. A referência faz o mesmo.

## Custo

Chromium headless com swiftshader, sem placa de vídeo: 11 s (330 quadros em 1080 × 1920) levam cerca de 25 min.
Um render por vez. Não renderize com o load acima de 12.

## Limites

- Falta som: não ponha efeito qualquer. O som segue a skill `video/som` quando ela estiver pronta para este layout.
- A câmera é de perspectiva com lente longa, não ortográfica. O motor não tem câmera ortográfica.
- O teste `pizzaria` usa laranja e cinza, antes da regra de cor da marca. Ele não serve de modelo de cor.
