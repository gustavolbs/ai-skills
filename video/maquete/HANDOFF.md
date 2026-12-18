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
- Método mudou em 18/12: réplica do template antes do conteúdo; depois, Gustavo pediu entender o visual, não clonar.
- Réplica parou em SSIM 0,744 / PSNR 16,13 dB (quadro 1). Ferramentas e medidas em `replica/` (`NOTAS.md`).
- `TEMPLATE.md` descreve como montar o visual: palco, peças, peça-herói, luz, câmera, legenda, selos, ritmo e como encaixar o roteiro.
- As cenas paradas de "risco no asfalto" foram aprovadas, mas são anteriores ao TEMPLATE.

## Próximos passos
1. Feito 18/12: trecho de 10 s de "risco no asfalto" pela lógica (`exemplos/risco-no-asfalto/filme.js`); Gustavo aprovou a lógica.
2. Feito 18/12: `SKILL.md` rascunhado; regra 7 aceita a ação cobrindo a peça-herói por um instante.
3. Feito 18/12: `SKILL.md` fechado, com a dependência do low-poly; README lista a skill.
4. Estacionado 18/12 (Gustavo): voz e vídeo inteiro ficam para depois; Render 3D não será feito.
5. Feito 18/12: Isométrico com lógica aprovada e `SKILL.md` próprio.

## Propostas para arquivos compartilhados (não editados)
- `video/low-poly/motor/mundo.js`: criar uma opção para desligar a vinheta e o brilho do `quadro()`. A Maquete usa fundo chapado e claro. Hoje a Maquete tem um `quadro()` próprio.

## Riscos
- O load da máquina passou de 30 com as 7 sessões. Os renders esperam o load cair abaixo de 12.
- O Render 3D precisa de addons do Three.js (MIT) e talvez de um HDRI do Poly Haven (CC0). Nada foi baixado. Peça OK antes.
