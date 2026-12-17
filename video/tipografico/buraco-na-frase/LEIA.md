# Tem um buraco nesta frase: vídeo

Primeira versão em movimento, 17/12/2026. **Ainda sem a aprovação do Gustavo.** 20,7 s, 1080 x 1920, 30 quadros por segundo.

- `buraco.tsx`: a composição, escrita para o **Raea** (React e TypeScript).
- `formas.json`: letras e buraco como formas SVG, gerados por `formas.py`. Por isso o vídeo não depende de fonte instalada.
- `som.py`: todo o som, sintetizado. Nenhum arquivo de terceiros.

## Renderizar no Windows, com o Raea

O destino final é o PC do Gustavo (RTX 3060). Instalação no PowerShell: `irm https://raea.io/install.ps1 | iex`.

```
raea render buraco.tsx --at 0,30,150,260,360,450,590 -o quadros/
raea render buraco.tsx -o mudo.mp4
python som.py
ffmpeg -i mudo.mp4 -i som.wav -af loudnorm=I=-14:TP=-1.2:LRA=7 -c:v copy -c:a aac -b:a 256k final.mp4
```

**Ainda não foi renderizado no Raea.** A prévia saiu pelo navegador, com `raea-previa/`, que imita só o necessário (`bun install`, `bash raea-previa/junta.sh`, `python raea-previa/render.py video`). Na primeira vez, compare os quadros do Raea com a prévia.
