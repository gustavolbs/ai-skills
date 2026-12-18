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
