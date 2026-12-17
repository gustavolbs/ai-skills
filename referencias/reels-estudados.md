# Reels estudados

O que cada um ensina e o que aproveitamos. Conteúdo visto quadro a quadro pela legenda na tela; o áudio não foi ouvido.

## Som: artem.novitckii (Dg5miA1BVhn, 44 s)

Três ferramentas do GitHub para sonorizar vídeo com o Claude:

1. **Openverse** (`WordPress/openverse`): busca sons, com filtro de licença CC0.
2. **Earshot** (`Leonxlnx/earshot`): roda no computador, ouve cada som e ordena pelo que combina com a descrição. Também cria um som novo.
3. **Real SFX** (`Clipwing/skills`): coloca o efeito no quadro exato e abaixa o volume quando há voz.

**Para nós:** é o caminho obrigatório de som. Links, comandos e ordem de uso em [`video/som`](../video/som/README.md).
**Forma:** rosto embaixo, uma ferramenta por vez em cima, cor própria para cada uma, e o problema de cada etapa ("12 quadros atrasado") abre a próxima.

## Roteiro: many.talks.biz (Dgh0T2_KxNa, 1 min 55)

O "loop" em quatro passos:

1. **O que está em jogo:** alguém por quem torcer, algo a perder e pressa.
2. **A grande pergunta:** contexto suficiente para a dúvida nascer na cabeça de quem assiste.
3. **A finta:** levar a pessoa a esperar A e entregar B.
4. **O novo gancho:** assim que uma pergunta se resolve, abrir a próxima.

**Para nós:** os passos 1 a 3 já estão nas regras. O 4 é novo, e entrou no revisor.
**Forma:** um objeto só (a pista em forma de oito) atravessa o vídeo e reaparece a cada passo; barra de progresso com marcos no rodapé; um mascote guia o olho; uma cor de destaque sobre preto e branco.

## 3D: wolvitystudio (DhBHmK9CkFm, 44 s)

Cinco projetos para montar cenas 3D no Blender com o Claude: **MapAnything** (Meta; fotos viram cena), **Blender MCP**, **Hunyuan3D-2** (Tencent; foto vira modelo), **UniRig** (esqueleto automático) e **Poly Haven** (texturas, modelos e luz, CC0).

**Para nós:** Poly Haven e UniRig servem para o low-poly, a Maquete e o Isométrico. Boneco 3D **sempre** passa pelo UniRig, para o esqueleto vir encaixado em vez de suposto (pedido do Gustavo).

| Ferramenta | Link | Licença | Placa (a dele é uma RTX 3060 de 12 GB) |
|---|---|---|---|
| Blender MCP | https://github.com/ahujasid/blender-mcp | a conferir | não exige |
| UniRig | https://github.com/VAST-AI-Research/UniRig | MIT | 8 GB, serve |
| SkinTokens (sucessor do UniRig) | https://github.com/VAST-AI-Research/SkinTokens | MIT | 14 GB, não cabe |
| Hunyuan3D-2 | https://github.com/Tencent-Hunyuan/Hunyuan3D-2 | própria da Tencent; não vale na União Europeia, no Reino Unido e na Coreia do Sul. Ler antes de usar | 6 GB só a forma; 16 GB com textura |
| MapAnything | https://github.com/facebookresearch/map-anything | código Apache 2.0; use o modelo `facebook/map-anything-apache` | a conferir |
| Poly Haven | https://polyhaven.com | CC0 | não exige |
**Forma:** personagem desenhado embaixo, com poucas poses que trocam na palavra certa. Alternativa barata ao avatar.

## Animação: página da BrandsDecoded

https://combo.brandsdecoded.com.br/combo-claude-ads, indicada pelo Gustavo como referência de qualidade de animação. Vistos quadro a quadro em 17/12/2026, sem som: `tipografico`, `chapado`, `morph` e `colagem` (pasta `assets/combo/motion2/` do site).

- **Tipográfico:** corte seco, uma palavra enorme por tela, que já entra pronta e quase não se mexe. O movimento fica para a primeira e a última tela: texto que sobe de trás de uma linha, risco que se desenha, sublinhado que cresce.
- **Chapado:** a câmera entra pela janela de um prédio e sai na cena seguinte.
- **Morph:** um objeto vira o próximo (imagem, cavalo de xadrez, chama, número).
- **Colagem:** palavra por palavra no ritmo da fala, carimbo por cima, cena que sai de lado.

**Cuidado:** a v2 do buraco tentou aplicar isso de uma vez e foi reprovada. Copie um movimento por vez e mostre.
