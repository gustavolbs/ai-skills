---
name: maquete
description: Cria vídeos verticais 9:16 em que a ideia vira um mundo em miniatura de brinquedo, visto de cima, com câmera em plano único, legenda palavra por palavra e selos curtos. Use quando pedirem layout Maquete, diorama, cidade de brinquedo ou um "e se" encenado num mundo pequeno.
---

# Vídeo Maquete

Regras comuns (roteiro, aprovação, uptime, som, voz): `video/COMUM.md`.

Esta skill guarda a **lógica visual**. O roteiro vem sempre da skill de conteúdo (`conteudo/gestao-de-conteudo`).
Lugar, hora, entorno, peça-herói, protagonista e paleta mudam a cada vídeo.

Leia antes de montar:
- `TEMPLATE.md`: elementos obrigatórios, variáveis, regras que ligam as partes e formato fixo.
- `exemplos/risco-no-asfalto/filme.js`: um trecho de 10 s montado por essa lógica. Copie a estrutura, não o conteúdo.
- `replica/NOTAS.md`: medidas da referência, só como amostra.

Depende de `video/low-poly` (o motor `motor/mundo.js` e as peças). Instale as duas skills juntas.

## Passo a passo

1. **Roteiro:** receba-o pronto. Marque as falas, a ação de cada fala e as 2 ou 3 palavras-chave.
2. **Variáveis:** escolha lugar, hora, entorno, peça-herói e protagonista. Escreva-as no topo do `filme.js`.
3. **Tempos da fala:** com voz pronta, os tempos de cada palavra vêm de `palavras.json`. Sem voz, estime os tempos (cerca de 2,5 palavras por segundo) e avise. Voz: `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>` (modelo `eleven_flash_v2_5`; frases prontas em `video/voz/BANCO.md`); os tempos saem em `<saida>/palavras.json`. Gerar voz gasta crédito: só com OK do Gustavo.
4. **Escreva `<pasta>/filme.js`** com `function filme(MQ)`, que devolve `t => S`:
   - `S.cena`: a cena Three.js, montada uma vez fora do `t => ...`;
   - `S.cam`: `{p, a, f}`, com as chaves da câmera em Catmull-Rom, para ela nunca parar;
   - `S.fundo`: duas cores ou uma função `(ctx, W, H)`;
   - `S.extra(ctx)`: desenha a legenda e os selos por cima.
5. **Monte com as peças de `motor/maquete.js`:** `bloco`, `cil`, `bola`, `predio`, `arvore`, `carro`, `caminhao`, `pino`, `boneco`, `palco`, `mat` e `sombra`. Antes de criar uma peça, procure-a lá.
6. **Confira parado:** `python3 scripts/render.py <pasta>/filme.js <saida> 1 31 73 ...`, com pelo menos um quadro por fala. Monte a folha e confira as 8 regras do `TEMPLATE.md`.
7. **Render final:** veja o `uptime` (com load acima de 12, espere). Renderize em lotes de 30 quadros: `render.py ... <saida> 1-30 --escala 1080x1920`, depois `31-60` e assim por diante. Junte com `ffmpeg -framerate 30 -i <saida>/%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18`. Por último, junte o áudio.
8. **Confira o MP4:** monte uma folha com 1 quadro a cada 20 e procure:
   - objeto que surge no meio do quadro;
   - peça-herói coberta;
   - texto sobre o protagonista.

## Regras aprendidas

- A peça-herói pode ser pequena na vida real, como um risco. Exagere a escala para ela ser lida.
- Tire do caminho da câmera tudo que fica na frente: prédio e árvore. Não deixe a câmera atravessar objetos.
- Carro e pessoa entram pela borda do tabuleiro. Nada surge no meio do quadro.
- Um selo por vez. A cor é dada por função e se repete no vídeo inteiro.
- Cores com `convertSRGBToLinear()`. Sem isso, tudo fica lavado.

## Custo

Chromium headless com swiftshader, sem placa de vídeo: 10 s (300 quadros em 1080 × 1920) levam cerca de 6 min.
Um render por vez. Não renderize com o load acima de 12.

## Limites

- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`).
- O desfoque de profundidade da referência ainda não existe no motor.
