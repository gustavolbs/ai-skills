# Réplica da referência (estudo interno)

Nunca publique e nunca mande para fora. Serve só para medir a montagem; a lógica está em `../TEMPLATE.md` e os números em `../MEDIDAS.md`.

## Arquivos

- `replica.tsx`: a réplica no Raea, 1080 x 1920, 24 qps, 120 quadros.
- `roda.sh vN`: renderiza os 120 quadros em PNG, codifica em 288 x 512 (x264, bt709) e compara.
- `compara.sh VID OUT`: PSNR e SSIM por quadro contra a referência; grava `OUT/metricas.txt`.
- `lado.sh VID OUT.png "quadros"`: folha referência | réplica | diferença x4.
- `metricas-v15.txt`: PSNR e SSIM por quadro da versão atual.
- `progresso.txt`: média de cada versão (v1 27,9 dB a v15 34,3 dB).
- `analise/`: scripts de medida (centroide de tinta, ladrilhos piores, mapa de erro, largura de letras). Leem `../refq/` e `../rq/` (quadros da referência e da réplica em PNG).

## Fora do git

Ficam só na pasta de estudo do Windows (`C:\Users\gusta\raea-teste\colagem\media\`):

- `refA.png` e `refC.png`: recortes da referência, só para isolar letra e movimento.
- `consolab.ttf`: fonte do Windows, não é livre.
- A referência `colagem.mp4`. Defina `REF=<caminho>` antes de rodar `compara.sh` e `lado.sh`.
- Anton e Instrument Serif: copie de `../fontes/`.
