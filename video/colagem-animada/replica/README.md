# Réplica da referência (estudo interno)

Nunca publique e nunca mande para fora. Serve só para medir a montagem; a lógica está em `../TEMPLATE.md` e os números em `../MEDIDAS.md`.

## Arquivos

- `replica.tsx`: a réplica no Raea, 1080 x 1920, 24 qps, 120 quadros.
- `roda.sh vN`: espera o load cair abaixo de 12, renderiza os 120 quadros em PNG, codifica em 288 x 512 (x264, bt709) e compara.
- `compara.sh VID OUT`: PSNR e SSIM por quadro contra a referência; grava `OUT/metricas.txt`.
- `lado.sh VID OUT.png "quadros"`: folha referência | réplica | diferença x4 (quadros contados de 0).
- `metricas-v5.txt`: PSNR e SSIM por quadro da versão atual.
- `progresso.txt`: média de cada versão (v1 25,7 dB a v5 28,9 dB).
- `analise/`: scripts de medida. Leem `../refq2/` e `../rq2/` (quadros da referência e da réplica em PNG).
  - `caixas.py`, `linhas.py`, `bbox2.py`, `cols2.py`: caixas, linhas e colunas de tinta.
  - `cent2.py`: diferença de centroide referência menos réplica, por elemento.
  - `anel.py`: centro do anel por quadro.
  - `fatias.py BORRADO NITIDO`: desfoque, deslocamento e ganho por fatia na transição.
  - `bandas.txt`: limites das fatias e ganho por linha do quadro 52.

## Fora do git

Ficam só na pasta de estudo do Windows (`C:\Users\gusta\raea-teste\colagem2\media\`):

- `anel.png`, `moedas.png`, `busto.png`: recortes da referência, só para isolar o movimento.
- `consola.ttf`: fonte do Windows, não é livre.
- A referência `colagem-animada.mp4`. Defina `REF=<caminho>` antes de rodar `compara.sh` e `lado.sh`.
- Anton e Instrument Serif: copie de `../../colagem-simples/fontes/`.
