# De onde continuar

Estado em 18/12/2026. Leia este arquivo inteiro antes de agir.

## O objetivo

Um sistema genérico de conteúdo com IA (roteiro, vídeo, carrossel e publicação) para os projetos de software do Gustavo, ajustado depois para cada um. No fim: **uma skill por modelo de vídeo e uma skill que gera o conteúdo para eles**. Projetos de teste: Urbanify e Civitasly.

## Pronto

| O quê | Onde |
|---|---|
| Skill de roteiros: 6 formatos, 11 objetivos, 14 roteiros aprovados, revisor | `conteudo/gestao-de-conteudo/` |
| Vídeo low-poly | `video/low-poly/` |
| Legenda palavra por palavra (visual a refazer pelas referências) | `video/legenda/` |
| 18 modelos de vídeo escolhidos | `referencias/modelos-de-video.md` |
| Reels e páginas estudados, com links | `referencias/reels-estudados.md` |
| Guia do Postiz (não instalado) | `publicacao/postiz/` |

## Onde parou

Em 18/12/2026: voz pronta (`video/voz/`), som fechado (só narração) e modelos prontos (Low-poly, Tipográfico, Colagens, Ilustração plana, Maquete, Isométrico, Rosto).

## Próximos passos, em ordem

1. Legenda refeita pelas referências (`video/legenda/`).
2. Carrossel: 2 ou 3 referências inteiras, 2 ou 3 modelos e capa de Reel.
3. Postiz no WSL, reaproveitando o app da Meta do Civitasly.
4. Um Reel e um carrossel feitos só com as skills, num pacote pronto (`publicacao/PACOTE.md`). Feito em 18/12.

A lista completa está em `referencias/pendencias.md`.

## Ferramentas

| Ferramenta | Link | Para quê |
|---|---|---|
| **Raea** (motor escolhido) | https://github.com/shinyobjectz/raea | renderizar no Windows. Licença FSL-1.1: uso próprio permitido |
| reanimate (MIT) | https://github.com/NiazMorshed2007/reanimate | desmontar uma referência e comparar o movimento |
| motion-design-skill (MIT) | https://github.com/LottieFiles/motion-design-skill | tempos e curvas |
| mg-styles-15 (MIT) | https://github.com/Vincentwei1021/mg-styles-15 | estilos prontos, com código |
| video-director (MIT) | https://github.com/SallyRS/video-director | etapas com aprovação |
| motionmaxxing (Apache 2.0) | https://github.com/Tejashmakwana/motionmaxxing | `references/slop.md` lista os sinais de cara de IA |
| Som | `video/som/README.md` | só narração, sem música nem efeitos |
| 3D | `referencias/reels-estudados.md` | Blender MCP, UniRig, Hunyuan3D-2, MapAnything, Poly Haven |

**Não usar:** `feitangyuan/onetake`, a licença proíbe uso comercial. HyperFrames e Remotion: o Gustavo preferiu o Raea, por ser mais rápido.

## Como trabalhar com o Gustavo

- Português, curto e direto. Faça o que puder sem pedir; depois diga o que fez e por quê.
- Um ou dois vídeos por vez, ajustando até ficar como ele quer. Nada de vídeo ou carrossel sem referência e sem autorização.
- Mostre cedo e em trecho curto. Mude uma coisa por vez.
- Siga as referências e os links que ele manda **antes** de criar solução própria.
- Não diga que ficou bom o que ninguém ouviu ou viu.
- Páginas com tom institucional, sem humor fuleiro. Primeiro envolver, depois vender.
- Voz preferida: Will (ElevenLabs).

## Limites

- Publicar, gastar dinheiro, enviar mensagem ou mexer em produção: só com OK dele, a cada vez.
- Segredo nunca no repositório, em log ou em mensagem.
- Nos repositórios do Urbanify e do Civitasly valem o `CLAUDE.md` e o `AGENTS.md` deles: sem commit nem push por conta própria.
- Não copiar marca, personagem, imagem nem trecho dos vídeos de referência.
