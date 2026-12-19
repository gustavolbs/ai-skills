---
name: legenda
description: Põe legenda queimada (texto na imagem do vídeo), palavra por palavra, em vídeo com fala (Chapado, Viagem, tela do app, anúncio). Use quando pedirem legenda no vídeo. Não use para a legenda (caption) do post: isso é `ig-caption`. Os vídeos low-poly já saem legendados e não precisam dela.
---

# Legenda no vídeo

Uma a quatro palavras por vez, a palavra falada em destaque. Vertical, quadrado ou deitado.

```bash
# instalar ou baixar modelo: diga o que, a fonte e o tamanho, e espere o OK do Gustavo
pip install faster-whisper numpy soundfile         # precisa também de ffmpeg com libass
# a transcrição vem de video/transcricao/ (faster-whisper large-v3-turbo, baixa o modelo na primeira vez)
python3 video/legenda/scripts/legenda.py entrada.mp4 saida.mp4 --texto fala.txt
```

1. **Passe sempre a fala escrita em `--texto`.** A transcrição só dá o tempo; nomes, números e acentos saem como no roteiro. Sem o texto, rode antes com `--so-texto` e corrija.
2. **Leia as linhas `CONFERIR`.** Mostram onde o escrito difere do ouvido: ou a pessoa improvisou (ajuste o texto) ou a transcrição errou (ignore).
3. **Posição:** `--y 0.73` é o padrão para vertical avulso. Use os valores da tabela abaixo nos modelos da fábrica. Nunca sobre a boca, nem abaixo de `0.8`, onde ficam os botões e o texto do Instagram.
4. **Cor do destaque:** `--cor` com a cor do projeto, se tiver contraste em fundo claro e escuro.
5. **Estilo:** `--estilo pilula` é a caixa arredondada que cresce a cada palavra (marque `*palavra*` no texto para a cor de destaque). `simples` é o padrão antigo. Por modelo:

| Modelo | Legenda |
|---|---|
| Chapado | este script: `--estilo pilula --y 0.76` (logo abaixo da mesa) |
| Viagem | este script: `--estilo pilula --y 0.47` (céu, entre o título e o sol) |
| Tela dividida, Rosto, Colagem, Colagem animada, Tipográfico, low-poly | na cena: não rode este script (legenda dupla) |
6. **Olhe o resultado** numa folha de quadros antes de entregar.

Usa `voz.py` da skill `low-poly`: mantenha as duas pastas lado a lado. Fonte Poppins (licença OFL).
