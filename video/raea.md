# Raea (Windows, chamado do WSL)

Notas comuns a todo vídeo feito no Raea.

- Chamada: `powershell.exe -NoProfile -Command "cd C:\...\pasta; & C:\Users\gusta\.raea\bin\raea.exe render <cena>.tsx --at 0,1,... -o q/"`.
- `staticFile("x")` lê de `media/x`.
- Não chame uma família de fonte de "Serif": o Raea reclama. Use um nome próprio (`Rotulo`, `Liga`).
- O Raea arredonda texto para pixel inteiro. `rotate(0.01deg)` no `transform` desliga o arredondamento.
- O encoder do Raea escurece as cores. Codifique a partir dos PNG:
  `ffmpeg -framerate 24 -i q/frame-%05d.png -vf format=yuv420p -c:v libx264 -crf 18 -movflags +faststart video.mp4`
