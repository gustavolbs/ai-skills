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

## Onde parou
- Aguardando o Gustavo ver o trecho e aprovar a lógica.

## Próximos passos
1. Ajustar o que o Gustavo apontar no trecho.
2. Escrever `SKILL.md` do Isométrico, como o da Maquete.
3. Depois: Render 3D pelo mesmo método. Precisa de OK para baixar os addons do Three.js (MIT) e um HDRI (CC0).

## Riscos
- Tempos da fala estimados, sem voz. Trocar pelos tempos de `video/transcricao` quando houver áudio.
- Com a câmera longe, superfícies muito próximas piscam (z-fighting). Deixe pelo menos 0,07 de distância entre elas.
