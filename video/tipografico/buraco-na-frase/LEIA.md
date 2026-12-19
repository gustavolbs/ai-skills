# Tem um buraco nesta frase: vídeo

16,6 s, 1080 x 1920, 30 quadros por segundo. **A v6 (voz Will PT) foi aprovada pelo Gustavo em 18/12/2026.** As seis telas paradas também (`../exemplo/telas.png`).

| Versão | O que era | O que o Gustavo disse |
|---|---|---|
| v1 | letras, buraco e carros chapados, som sintetizado, sem voz | "O som do vídeo ficou uma bosta. A animação tá claramente com cara de IA." |
| teste com asfalto realista | rua em 3D, tinta gasta | "Não coloca textura. É um vídeo de tipografia. A gente tira o ai-slop melhorando a qualidade da animação." |
| v2 | corte seco, buraco fixo, carros viraram palavras, efeitos sonoros prontos | "Péssimo. Conseguiu ficar pior que a anterior." Os sons "também ficaram péssimos". |
| v3 | animação da v1 no ritmo da narração, só voz (19,7 s, voz-guia) | histórico: foi substituída pela v6 |
| **v6 (aprovada)** | versão final com voz Will PT | aprovada em 18/12/2026 |

A v1 e o som dela estão no commit `fe10a61`.

## Arquivos

- `previa-v3.mp4`: **histórico** (v3, 19,7 s, voz-guia). A v6 aprovada (16,6 s, voz Will PT) está no pacote da fábrica, não aqui.
- `buraco.tsx`: a composição, escrita para o **Raea** (React e TypeScript). Os tempos das cenas ficam em `C`, e o de cada palavra em `fala(...)`.
- `voz.wav`: narração da v3 (histórico), já com as pausas. Voz-guia gratuita (Supertonic, voz 6, velocidade 1,05, feita com `video/low-poly/scripts/voz.py`). **A voz aprovada é a Will PT, do ElevenLabs** (takes em `will/`). Trocou a voz, os tempos mudam: ache o novo tempo de cada palavra com a função `ouve` do mesmo `voz.py` e ajuste o código.
- `formas.json`, `formas.py`: letras e buraco como formas SVG. `logo.ts`: logo do Urbanify.

## Renderizar no Windows, com o Raea

Pasta do Windows com `buraco.tsx`, `formas.json`, `logo.ts`, `package.json` e `media/fonte.woff2` (`staticFile("x")` lê `media/x`). Do WSL:

```
PS=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
$PS -NoProfile -Command "cd C:\Users\gusta\raea-teste\buraco; & C:\Users\gusta\.raea\bin\raea.exe render buraco.tsx --at $(seq -s, 0 497) -o q/"
ffmpeg -y -framerate 30 -i q/frame-%05d.png -vf format=yuv420p -c:v libx264 -crf 18 -movflags +faststart mudo.mp4
ffmpeg -i mudo.mp4 -i voz.wav -af "highpass=f=70,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000" -c:v copy -c:a aac -b:a 192k -shortest final.mp4
```

Use o encode do `ffmpeg`, não o do Raea: o encoder do Raea escurece as cores. Rodou em 19/12: 498 quadros (16,6 s, 30 fps, 1080 × 1920) em cerca de 19 s no Raea, encode em cerca de 3 s. O aviso "No audio device found" não atrapalha. A prévia do navegador continua em `raea-previa/` (`bun install`, `bash raea-previa/junta.sh`, `python raea-previa/render.py video`).

## Histórico: por que a v1 tinha cara de IA (diagnóstico do Claude, de antes da aprovação)

- Letras que aparecem uma a uma, subindo e clareando.
- Mola que passa do ponto e volta.
- Redemoinho que suga o texto no fim de toda cena.
- Círculo que abre para trocar a cor em toda cena.
- Tudo na mesma velocidade, sem pausa nem contraste.

A v2 tirou tudo isso de uma vez e piorou. Se for mexer de novo, mude uma coisa por vez, em trecho curto.
