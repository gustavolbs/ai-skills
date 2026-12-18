# Handoff: Isométrico (modelo 22)

Data: 18/12/2026. Branch: `claude/video-3d-87f73f`.

## Feito
- Referência estudada quadro a quadro (`iso-mg.mp4`, 5 s). Sem réplica: o objetivo é entender a lógica.
- `TEMPLATE.md`: a lógica do modelo. Tem 8 elementos obrigatórios, as variáveis, 8 regras que ligam as partes e o formato fixo.
- `MEDIDAS.md`: cores, tempos dos cartões, avanços da câmera e tempos da legenda da referência. São exemplo, não regra.
- `exemplos/pizzaria/filme.js`: trecho de 11 s de `urbanify-pizzaria.md` (falas 5, 6 e 8), montado pela lógica.
  - Cresce: casas e prédios. Ponto focal: buraco na rua com pino. Família neutra: cinza-azulado. Destaque: laranja.
  - Cartão 1 conta até 137 MIL na fala; cartão 2 ("1 POR ESTADO") aparece pronto.
  - Usa o motor da Maquete (`video/maquete/motor/maquete.js`) com lente de 9° e câmera longe.
- Render: `python3 video/maquete/scripts/render.py video/isometrico/exemplos/pizzaria/filme.js <saida> 1-330 --escala 1080x1920`. O MP4 `trecho-11s.mp4` fica fora do git.

- 18/12: Gustavo aprovou a lógica. Faltou cor e o roteiro era ruim. O elemento 8 do TEMPLATE virou "cores da marca + 1 destaque".
- `SKILL.md`: passo a passo, regras aprendidas, custo e limites.

## Onde parou
- Skill pronta. O trecho com as cores da marca não foi refeito: a cor aparece no primeiro vídeo real.

## Próximos passos
1. Primeiro vídeo real: roteiro bom da skill de conteúdo, cores da marca (Urbanify: destaque `#034EFF`).
2. Render 3D pelo mesmo método. Precisa de OK para baixar os addons do Three.js (MIT) e um HDRI (CC0).

## Riscos
- Tempos da fala estimados, sem voz. Trocar pelos tempos de `video/transcricao` quando houver áudio.
- Com a câmera longe, superfícies muito próximas piscam (z-fighting). Deixe pelo menos 0,07 de distância entre elas.
