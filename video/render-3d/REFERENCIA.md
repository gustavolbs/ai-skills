# Render 3D (modelo 21): referência desmontada

Fonte: `motion2/render3d.mp4` da página combo.brandsdecoded.com.br/combo-claude-ads (rótulo "Render 3D"). 5 s, 288×512, 24 qps, sem som. Vista em 18/12/2026. Nada copiado.

## O que define o modelo

| Item | Como é |
|---|---|
| Câmera | Perspectiva, rente ao chão, avançando devagar. Um corte seco em 3,25 s. |
| Cenário | Um chão infinito de milhares de esferas iguais, sumindo na névoa. Fundo creme em degradê. Depois do corte, o chão vira cápsulas pretas e brancas. |
| Luz | Estúdio macio, de cima. Sombra de contato entre as esferas, brilho especular forte. |
| Material | Plástico brilhante (laranja, branco), uma bola cromada que reflete o cenário, cápsulas lisas. |
| Movimento | Onda de cor que atravessa o chão de esferas; cápsulas que explodem como física; letras que caem e quicam. |
| Texto | Palavra em letra 3D inflada (como balão), laranja, que cai do alto e assenta ("macio", "foco"). Legenda pequena, caixa-alta espaçada, no meio da tela, palavra por palavra. |
| Ritmo | Uma ideia por 2,5 s. |
| Transição | Corte seco com troca de cor do chão (claro para escuro). |

## Reaproveitar do low-poly
- Motor, câmera por tomada, `tr`/`suave`/`pop`, legenda no tempo da fala.

## O que falta (é o modelo mais longe do low-poly)
- Milhares de esferas: `InstancedMesh` do Three.js (já incluso).
- Reflexo cromado e brilho: material PBR com mapa de ambiente. Sem instalar, dá para gerar o ambiente com um degradê. Melhor: `RoomEnvironment` (addon do Three.js r149, MIT, ~5 KB) ou um HDRI do Poly Haven (CC0, 1k ≈ 1,5 MB). **Pedir OK antes de baixar.**
- Letra 3D inflada: `TextGeometry` e `FontLoader` (addons do Three.js, MIT, ~10 KB) mais a fonte convertida para typeface.json (Poppins, OFL). **Pedir OK antes de baixar.**
- Física (quique, explosão): imitar com curvas no código; nada a instalar.
