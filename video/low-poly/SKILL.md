---
name: low-poly
description: Cria vídeos verticais 9:16 em 3D low-poly, narrados e com legenda, usando personagens com esqueleto feitos em código (sem gerar imagem). Use quando pedirem vídeo low-poly, boneco 3D, animação 3D explicativa ou "como funciona X" nesse estilo.
---

# Vídeo low-poly

Regras comuns (roteiro, aprovação, uptime, som, voz): `video/COMUM.md`.

Esta skill guarda a **base visual**: personagem com esqueleto, movimento, luz, textura facetada, legenda e render. Ambiente, cenário, ações, roteiro e personagens mudam a cada vídeo. **Nunca entregue o exemplo com outro texto.**

O roteiro não é assunto desta skill. Receba-o pronto ou escreva-o com a skill de gestão de conteúdo.

## Dois estilos

| Estilo | Quando usar | Onde está |
|---|---|---|
| **Mundo 3D** (padrão) | Explicativo, "como funciona X", muitos cenários, câmera livre, personagem que anda e gesticula | `motor/mundo.js` |
| **Retrato traçado** | História de uma pessoa, close emocional, institucional. Rosto mais detalhado, câmera quase de frente | `personagens-tracados/` e `referencias/retrato-tracado.md` |

## Passo a passo

1. **Prepare o ambiente** (uma vez, instalação só com OK do Gustavo: diga o que, fonte e tamanho; lista em `scripts/README.md`). No WSL: sempre `voz.py` (Flash) + `narra.py --audio`.
2. **Crie a pasta do vídeo** com `roteiro.json` (formato no topo de `scripts/narra.py`).
3. **Grave a voz antes de animar:** `python3 scripts/narra.py <pasta>`. Ela transcreve a própria fala e marca `CONFERIR` onde a palavra não saiu. Número por extenso marcado costuma ser alarme falso.
4. **Escreva `<pasta>/filme.js`** com `function monta(M)`, que devolve a lista de tomadas. API em `referencias/api-do-motor.md`.
5. **Confira parado:** `python3 scripts/render.py <pasta> quadros 1.2 5 9.8 ...`, pelo menos um instante por tomada. Olhe a `folha.jpg` e corrija. Só então renderize.
6. **Som:** só a narração (`video/som/README.md`). Não use o `som.py` do exemplo: efeitos e cama foram reprovados.
7. **Render final:** `python3 scripts/render.py <pasta> video saida.mp4`. Uns 7 minutos por minuto de vídeo em 2 núcleos, sem placa de vídeo.
8. **Confira o MP4 pronto:** folha de quadros e transcrição do áudio final.

## Voz

- **Voz: Will, sempre por `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>`** (modelo `eleven_flash_v2_5`; frases prontas em `video/voz/BANCO.md`). Com o áudio pronto: `narra.py <pasta> --audio <saida>/voz.mp3`. O script acha o tempo de cada palavra, e cenas e legenda se ajustam sozinhas.
- Voz gratuita (`voz: 6`, voz-guia): só onde `sherpa_onnx` já existe. No WSL ela não roda.
- Gere cada bloco inteiro, nunca frase colada com frase: cortar no meio estraga a entonação.
- Palavra dita errada: teste grafias com `voz.py teste "frase"` e guarde a certa em `pronuncia`. Exemplo: `"Pix": "Pícs"`. Confirme nome de marca com o dono, porque a transcrição não prova a sílaba forte.

## Regras visuais aprovadas

- **Tela cheia 9:16, sem margem.** Legenda por cima, 1 a 4 palavras, a falada em amarelo.
- **Sempre algo novo:** cada tomada dura de 1,5 a 3,5 s, ou muda por dentro. Nada fica parado.
- **Movimento natural, sem pressa:** `suave` em tudo que é corpo e câmera. `pop` só para placa e ícone.
- **Corte na palavra.** Use `q(bloco,'palavra')` para o tempo; nunca digite segundos à mão.
- **O quadro é estreito.** Com lente 36-40, cabem só uns 36% da distância em largura. Afaste a câmera antes de encolher o objeto.
- Deixe a faixa de 62% a 80% da altura livre para a legenda.
- Uma paleta por lugar, para o espectador sentir que mudou de cenário.
- Termo técnico vira placa amarela no cenário, no instante em que é falado.
- Sem gerar imagem. Se uma pose de **retrato traçado** exigir arte nova, diga o custo e peça antes.

## Reaproveitar

- **Personagem novo:** mude as opções de `pessoa({...})`: pele, cabelo, corte, barba, óculos, roupa.
- **Cenário novo:** copie a ideia de um dos dez em `exemplos/pix-10-segundos/filme.js` (mapa do Brasil, sala, rua com bancos, estrada, cofre, arquivo, beira de rio, cidade à noite, céu, multidão).
- Tela de aplicativo: use a tela **real e atual**, com dados fictícios. `exemplos/civitasly-marcos/telas-do-app/` mostra como rodar telas Expo no navegador para tirar prints.

## Motor

Hoje é Three.js no Chromium, e está testado. O **Raea** (Rust, GPU) é a troca planejada, para renderizar no PC com Windows, mas ainda não foi testado. Não o anuncie como pronto.
