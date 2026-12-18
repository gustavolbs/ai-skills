# Isométrico (modelo 22): referência desmontada

Fonte: `motion2/iso-mg.mp4` da página combo.brandsdecoded.com.br/combo-claude-ads (rótulo "Isométrico"). 5 s, 288×512, 24 qps, sem som. Vista em 18/12/2026. Nada copiado.

## O que define o modelo

| Item | Como é |
|---|---|
| Câmera | Vista isométrica (quase sem perspectiva), de cima. Um plano só, girando devagar (uns 15° em 5 s) e chegando um pouco mais perto. |
| Cenário | Um tabuleiro quadrado em grade, flutuando, com espessura visível. Prédios brancos crescem em volta. No centro, um quadrado vazio (um buraco) e um pino vermelho. Nuvens e pássaros pequenos. |
| Cor | Quase monocromático: bege e cinza quente. **Uma** cor de destaque, vermelho-laranja, no pino e nos números. |
| Luz | Luz de estúdio difusa, sombra de contato forte entre os prédios (cara de "argila"). |
| Material | Fosco, como argila ou papel. |
| Texto | Cartões brancos que saltam no cenário, com número grande que conta (+1.163, +2.600, 325 mil, 2 anos) e um gráfico pequeno. Legenda em caixa-alta, grossa, abaixo do tabuleiro, palavra por palavra; números e palavra-chave na cor de destaque. |
| Ritmo | Um número novo a cada 1 a 1,5 s; a cidade cresce sem parar. |
| Transição | Nenhuma: o tabuleiro é o vídeo todo; trocam só os cartões. |

## Reaproveitar do low-poly
- Motor, `Forma.caixa` (prédio), `placa`/`tela` (cartão com número que conta), legenda no tempo da fala.

## O que falta
- Câmera ortográfica: existe no Three.js, mas o `quadro()` do motor usa uma câmera de perspectiva fixa. Dá para imitar com lente bem longa (f 8 a 12) e câmera longe, sem tocar no motor.
- Acabamento liso e sombra de contato (mesmo ponto da Maquete). Nada a instalar.
