# Retrato traçado

Transforma uma arte low-poly em peças 3D com esqueleto: cada polígono da arte vira polígono de verdade. O rosto fica bem mais detalhado que no Mundo 3D, mas o personagem só gira alguns graus.

**Prontos em `personagens-tracados/`:** `marcos` (à mesa, preocupado), `marcos2` (de pé, ao telefone, palma aberta), `helena` (na poltrona, desconfiada), `helena2` (aliviada, com celular). Reaproveite antes de pensar em arte nova.

1. Arte com fundo liso, corpo inteiro no quadro, mãos visíveis.
2. `tracado/liso.py` recorta pelo fundo e traça; `elenco.py` mostra as peças, os ossos e os pesos de duas artes.
3. `motor-tracado.js` anima: `Cena(CENAS.nome)` e `corpo(t)` com os ossos.

Aprendido:
- O osso só vai até onde a roupa pintada permite. Abrir o cotovelo além do desenho parece braço quebrado: apoie o cotovelo e gire o antebraço.
- Gesto muito diferente pede outra pose, ou seja, outra arte.
- Canais separados e suaves para tronco, peito, cabeça e mãos, com pequenos atrasos entre eles.
- Aproxime pela janela da câmera (`setViewOffset`), para os polígonos continuarem nítidos.

Filme completo nesse estilo: `exemplos/civitasly-marcos/`.

Os scripts de `tracado/` são os usados nas quatro artes, com caminhos e recortes daquelas imagens. Sirva-se deles como modelo: troque o arquivo de entrada e os contornos das peças. As artes de origem estão em `personagens-tracados/arte/` (a do `marcos` à mesa não foi guardada).
