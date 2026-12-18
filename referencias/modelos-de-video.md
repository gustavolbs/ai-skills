# Modelos de vídeo: base para os projetos

Escolhidos em 17/12/2026 a partir dos 58 vídeos de amostra de combo.brandsdecoded.com.br/combo-claude-ads e de três Reels (DggMDF1KAsF, Dghw8jDp18B, DgnrPuaBSJI). Servem de **referência de formato**: nada é copiado deles (arquivo, marca, personagem, imagem). Nenhum foi produzido ainda.

## Com rosto

Os números são os do catálogo numerado dos 56 modelos do site.

| Nº | Modelo | Como é | Bom para |
|---|---|---|---|
| 1 | **Tela dividida** | rosto embaixo, provas em cima; cada coisa entra na palavra que a nomeia | problema com provas |
| 2 | **Explicador** | passo a passo em cima, dentro de uma tela; rosto recortado embaixo | ensinar, listas |
| 8 | **Estúdio** | pessoa recortada em fundo claro, palavra forte enorme | opinião, número |
| 13 | **Documentário** | imagens e provas presas num mural, no ritmo da fala | contar um caso |
| 14 | **Editorial** | rosto cheio, tipografia de revista, cortes para imagem | história, lições |

## Motion, sem rosto

| Família | Modelos | Bom para | Ponto de partida livre |
|---|---|---|---|
| Tipografia e recorte | 27 **Tipográfico**, 31 **Colagem simples**, 32 **Colagem animada** | anúncio, frase forte, número | motion-design (MIT) |
| Colagem ilustrada | 23 **Colagem** | explicar por que algo é como é | mg-styles-15 collage (MIT), vox-explainer (Apache 2.0) |
| Ilustração plana | 24 **Viagem**, 25 **Chapado** | jornada, app na mão de alguém | mg-styles-15 flat-vector (MIT) |
| Linha | 26 **Linha**, 30 **Metrô** | processo do início ao fim | mg-styles-15 line-art (MIT) |
| 3D | 21 **Render 3D**, 22 **Isométrico**, 45 **Maquete**, **low-poly (pronto)** | como um sistema funciona, impacto visual | mg-styles-15 3d-render e isometric (MIT), motor low-poly |
| Etapas | **Antes e depois** (Reel Dghw8jDp18B) | da bagunça à tela pronta, sem voz | próprio |

**Fora:** Vidro (44, achou feio), Cards soltos (37), Cards caderno (5, trocado pelo Editorial).

**Por projeto:** Maquete (45) para o Urbanify.

## Ferramentas que entram

- **reanimate** (MIT): desmonta uma referência quadro a quadro e compara a nossa cópia do movimento. É como cada modelo será feito.
- **motion-design** (MIT): tempos e curvas.
- **mg-styles-15** (MIT): estilos prontos, com código.
- **video-director** (MIT): etapas com aprovação e quadros parados antes de animar.
- **sound-effects** (motion-graphics): efeitos no tempo da fala; conferir a licença de cada som.
- **onetake: não usar.** Licença proíbe uso comercial.

## Como um modelo fica pronto
Método decidido pelo Gustavo em 18/12/2026: primeiro copiar o template igual, depois entender, só então trocar o conteúdo. Não adivinhar o estilo.
1. Baixar o vídeo do template (OK do Gustavo: arquivo, fonte e tamanho).
2. Loop de réplica: renderizar no Raea, extrair os quadros dos dois vídeos na mesma resolução e fps, comparar quadro a quadro (diferença por pixel, PSNR, SSIM), corrigir o pior trecho e repetir até ficar igual. Métricas em `video/<modelo>/replica/`.
3. Destrinchar a montagem em `video/<modelo>/TEMPLATE.md`: camadas, tempos, curvas, fontes, cores e o que é parâmetro.
4. Trocar roteiro e conteúdo no template. Trecho de 10 s aprovado, depois vídeo completo aprovado. Só aí vira skill.
A réplica é estudo interno: nunca publicar. O vídeo final usa só o nosso conteúdo, sem marca, pessoa ou imagem da referência.
