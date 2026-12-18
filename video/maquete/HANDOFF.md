# Handoff: família 3D (Maquete primeiro)

Data: 18/12/2026. Branch: `claude/video-3d-87f73f`.

## Feito
- Referências achadas e desmontadas: `video/maquete/REFERENCIA.md` (bf-isometrico.mp4), `video/isometrico/REFERENCIA.md` (motion2/iso-mg.mp4) e `video/render-3d/REFERENCIA.md` (motion2/render3d.mp4), todas do combo.brandsdecoded.com.br. Os vídeos ficaram só na pasta temporária, fora do repositório.
- A Maquete foi escolhida primeiro porque reaproveita mais o low-poly: o boneco com esqueleto, os carros, as árvores e o motor.
- O roteiro escolhido é `urbanify-risco-no-asfalto.md`, que já pede o layout Maquete.
- `video/maquete/motor/maquete.js` dá o acabamento de brinquedo: liso, com quinas redondas, fundo chapado, legenda e etiqueta. Ele usa `window.M` do `low-poly/motor/mundo.js` sem editar esse arquivo.
- `video/maquete/exemplos/risco-no-asfalto/cenas.js` tem 6 quadros-chave.
- `video/maquete/scripts/quadros.sh` gera os PNGs com o chrome-headless-shell do `~/.cache/ms-playwright`. O Playwright de Python não está no WSL.

## Onde parou
Portão 3 (cenas paradas): 6 quadros em `video/maquete/exemplos/risco-no-asfalto/quadros/` (k1 a k6 e folha.png) esperam a aprovação do Gustavo.

Falhas conhecidas, a ajustar depois do retorno:
- k1: o carro domina o quadro; o risco é uma linha reta demais.
- k3: no corte, o topo dos prédios aparece cortado.
- k4: o buraco aparece pouco atrás da roda do caminhão.
- Legendas longas ficam em 3 linhas. No vídeo, a legenda vai entrar palavra por palavra.
- Falta a cena da prefeitura longe dali (fala 7) e a passagem de dia e noite (fala 6).

## Próximos passos
1. Ajustar as cenas pelo retorno do Gustavo, uma coisa por vez.
2. Com as cenas aprovadas, fazer um trecho de 10 s (cenas 1 e 2: o risco e a câmera subindo).
3. Só depois do trecho aprovado, rascunhar `video/maquete/SKILL.md`.

## Propostas para arquivos compartilhados (não editados)
- `video/low-poly/motor/mundo.js`: criar uma opção para desligar a vinheta e o brilho do `quadro()`. A Maquete usa fundo chapado e claro. Hoje a Maquete tem um `quadro()` próprio.

## Riscos
- O load da máquina passou de 30 com as 7 sessões. Os renders esperam o load cair abaixo de 12.
- O Render 3D precisa de addons do Three.js (MIT) e talvez de um HDRI do Poly Haven (CC0). Nada foi baixado. Peça OK antes.
