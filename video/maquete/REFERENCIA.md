# Maquete (modelo 45): referência desmontada

Fonte: `bf-isometrico.mp4` da página combo.brandsdecoded.com.br/combo-claude-ads (rótulo "Maquete"). 7 s, 540×960, 30 qps, sem som. Vista em 18/12/2026, quadro a quadro (4 por segundo). Nada copiado: nem imagem, nem personagem, nem texto.

## O que define o modelo

| Item | Como é |
|---|---|
| Câmera | Perspectiva de cima, a uns 40°, lente longa. Plano único de 7 s, sem corte. Gira devagar em volta da maquete e se aproxima até o personagem ocupar o quadro no fim. |
| Cenário | Um quarteirão de brinquedo sobre uma base em camadas, como um bolo (grama, terra, base clara). Ruas com faixa em volta, prédios coloridos, árvores redondas, carrinhos. Um objeto central, que é o assunto. |
| Fundo | Uma cor chapada e saturada, mais clara no centro. Nada além da maquete. |
| Luz | Sol suave do alto à esquerda, sombra macia, quase sem contraste. Tudo bem iluminado. |
| Material | Plástico fosco, liso, com quinas bem arredondadas. Cores saturadas. Nada facetado. |
| Personagem | Boneco de brinquedo, cabeça grande, um só, no centro da ação. |
| Texto | Legenda branca com contorno escuro, abaixo da maquete (uns 65% da altura), palavra por palavra. Termo-chave vira **etiqueta** em itálico grosso, amarela ou rosa, com contorno, que pula ao lado do objeto ("CANO CURVO", "180°", "ACERTA?"). |
| Ritmo | Uma ideia a cada 2 ou 3 s. O movimento vem da câmera e do objeto, não de cortes. |
| Transição | Nenhuma no trecho visto. A câmera passeia pela mesma maquete. |

## Reaproveitar do low-poly
- Motor Three.js no Chromium (`video/low-poly/motor/mundo.js`): cena, sol com sombra macia, câmera por tomada, `tr`/`suave`/`pop`, legenda no tempo da fala.
- `pessoa()` com esqueleto, com `cab` maior para virar boneco de brinquedo. `anda`, `atua`.
- `Forma.caixa` com chanfro grande, `anel` para árvore e poste, `placa` para etiqueta.

## O que falta
- Acabamento **liso** (o `Forma` é facetado de propósito). Resolvo no próprio filme com material liso do Three.js, sem mexer no motor compartilhado.
- Fundo chapado sem a vinheta escura do low-poly (a vinheta está no `quadro()` do motor; para o vídeo final, propor uma opção no motor via handoff).
- Nada a instalar. Para quadros parados uso o Chromium que já está em `~/.cache/ms-playwright` (o Playwright de Python não está instalado no WSL).
