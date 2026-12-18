# Colagem (modelo 23): handoff

18/12/2026. Branch `claude/video-colagem-fa5ab7`. Parado no portão 2: **cenas paradas esperando o Gustavo**.

## Feito

- Referência desmontada: `REFERENCIA.md` (amostra 23 do combo, quadro a quadro, mais mg-styles-15 e vox-explainer de per-simmons, ambos MIT).
- Roteiro: `civitasly-cliente-sumiu` (explica por que o cliente some).
- 6 cenas paradas: `cliente-sumiu/quadros/folha.png` (código em `cliente-sumiu/cenas.html`).
- Ferramentas sem instalar nada: `scripts/recorta.py` (numpy + ffmpeg, recorta gravura de fundo claro) e `scripts/quadros.sh` (Chrome headless).
- Fontes OFL e 3 gravuras de domínio público, com OK do Gustavo: `CREDITOS.md`.

## Onde parou

Esperando o Gustavo aprovar ou recusar as 6 cenas. Nada de movimento ainda.

## Próximos passos

1. Aprovadas: trecho de 10 s (cenas 1 a 3) no Raea, sem som, com a voz Will já existente se servir.
2. Decidir com o Gustavo: texto **palavra por palavra no ritmo da fala** (como a amostra 23) ou **frase inteira no início** (regra 1 do Tipográfico).
3. Print real do app para a cena do produto (anotação da visita e agenda).
4. Só depois do trecho aprovado: `SKILL.md`.

## Riscos

- Três sessões irmãs tiveram cenas recusadas hoje como "ai-slop" (campo vazio, cartão pequeno, paleta apagada). Aqui o tipo ocupa a largura toda e os recortes são gravuras reais, como na amostra. Ainda assim, a cena 2 e a 6 são só tipo, com metade de baixo vazia, como a amostra.
- O verde `#007a52` é mais escuro que o laranja da amostra; o contraste da tinta preta no verde é menor.
- `recorta.py` engrossa o traço para fechar frestas; em gravura de contorno aberto use `engrosso` maior (a mão usou 10).

## Propostas para arquivos compartilhados (não editados)

- `referencias/modelos-de-video.md`: trocar "vox-explainer (Apache 2.0)" por "per-simmons/vox-explainer-skill (MIT)"; o de Apache não foi achado.
