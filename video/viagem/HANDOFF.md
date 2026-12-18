# Viagem: handoff (18/12/2026)

## Feito
- Referência desmontada: `REFERENCIA.md` (viagem.mp4 da BrandsDecoded, 5 s, vista quadro a quadro; arquivo fora do repo).
- Roteiro escolhido: "A boa notícia da Patrícia" (`conteudo/gestao-de-conteudo/exemplos/civitasly-boa-noticia.md`). A jornada é a da notícia: proprietário, sócia, marido, computador.
- Seis quadros-chave: `quadros/V1..V6.png`, folha em `quadros/folha.png`. Código: `quadros.py` (Chrome headless + ffmpeg).

## Onde parou
Portão: cenas paradas, à espera do Gustavo.

## Decisões de desenho (a confirmar)
- O carro da Patrícia fica parado na tela; o mundo muda atrás dele (dia, fim de tarde, noite, computador, app).
- A placa "ALUGADO" vai amarrada no teto em todas as cenas: a notícia que viaja.
- Barra de progresso "A NOTÍCIA" com as quatro paradas; no fim, "COMPUTADOR" vira "CIVITASLY".
- Título em duas linhas, 2ª linha sobre faixa dourada (o dourado não pode ser texto sobre claro).
- Sem granulado (o Gustavo pediu sem textura no Tipográfico).

## Próximos passos
1. Aprovação das cenas (ou ajuste, uma coisa por vez).
2. Trecho de 10 s (V1 a V2: título que sobe palavra a palavra, mundo em paralaxe, barra andando). Sem voz nova; sem som.
3. Só depois: `SKILL.md`.

## Riscos
- V6 usa tela do assistente **desenhada e provisória**. O formato pede a tela real e atual: falta o print do assistente com o áudio e o rascunho do aluguel.
- `quadros.py` lê as fontes de `video/low-poly/exemplos/civitasly-marcos/` (DM Serif Display e DM Sans, OFL).

## 18/12, 11:20: cenas v1 RECUSADAS
Gustavo: "ai-slop. Fugiu totalmente da qualidade dos vídeos modelo."
Diagnóstico (do Claude, a confirmar):
- Paleta apagada (bege, sálvia, verde). A referência vive de contraste forte: laranja vivo, azul cobalto, preto, creme.
- Cena vazia: céu grande sem nada. A referência enche o quadro de camadas e detalhe (janelas, nuvens, árvores, adereços).
- Celular com bolhas de chat e cartões como herói: é o clichê de vídeo feito por IA. A referência mostra a tela abstrata e pequena.
- Letra: serifa com marca-texto parece modelo pronto. A referência usa grotesca pesada condensada em caixa alta.
- Bonecos toscos (busto, cara feia), sem acabamento nem granulado.
- Causa de fundo: formas primitivas desenhadas à mão em SVG pelo modelo não chegam ao nível de ilustrador.

## 18/12, 12:30: lógica fixada (método novo)
- Gustavo: entender a estrutura e fixar a lógica, não clonar. `TEMPLATE.md` = obrigatórios, variáveis, regras, formato, ritmo em fração do tempo, encaixe do roteiro, checagem. `MEDIDAS.md` = números da amostra, só como exemplo.
- Réplica Raea parada em v13 (PSNR 19,54 dB, SSIM 0,859). Código e métricas em `replica/`. Lado a lado interno: `replica/saida/lado-a-lado-v13.mp4` (fora do git, nunca publicar).
- Próximo: Gustavo aprovar a lógica; depois encaixar um roteiro do Civitasly (da `gestao-de-conteudo`) e renderizar 5 s.

## 18/12, 12:40: encaixe Civitasly c1 (aguarda Gustavo)
- `civitasly/viagem.tsx`: roteiro "A boa notícia da Patrícia", trecho "no caminho para casa". 5 s, ritmo do TEMPLATE.
- Herói: carro da Patrícia (dourado), placa ALUGADO no teto, ondas de áudio no para-brisa. Barra: RASCUNHO DO ALUGUEL, termina em PRONTO. Título: CONTE PARA O / CIVITASLY. Placa: PRÓXIMA SAÍDA / JANTAR. Carimbo: CONTADO.
- Paleta da marca: papel, dourado, floresta, tinta. Fonte DM Sans 600 (único peso local).
- Riscos: dourado sobre papel tem contraste baixo (~2:1) na linha 2; DM Sans 600 é mais leve que a grotesca pesada da amostra.
- Render: `civitasly/roda.sh <tag>`; mp4 em `civitasly/saida/` (fora do git).
- 12:45 c2 (pedido do Gustavo: carro parecia ao contrário, fonte fraca, verde demais): carro vira hatch com traseira reta à esquerda e para-brisa inclinado à direita; título, placa e carimbo engrossados com contorno da mesma cor (DM Sans 600 é o único peso local); calçada creme, janelas creme, faixa do carro em tinta.
