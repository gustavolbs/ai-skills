# Modelos de vídeo: base para os projetos

Escolhidos em 17/12/2026 a partir dos 58 vídeos de amostra de combo.brandsdecoded.com.br/combo-claude-ads e de três Reels (DggMDF1KAsF, Dghw8jDp18B, DgnrPuaBSJI). Servem de **referência de formato**: nada é copiado deles (arquivo, marca, personagem, imagem). Nenhum foi produzido ainda.

## Com rosto

| # | Modelo | Como é | Bom para | Amostra | Base livre |
|---|---|---|---|---|---|
| 1 | **Tela dividida** | rosto embaixo, provas em cima; alterna com tela cheia a cada ~5 s; cada objeto entra na palavra que o nomeia | explicar um problema com provas | `ed-dividida`, `ed-podcast`, Reel DggMDF1KAsF | motion-broll (MIT) |
| 2 | **Explicador** | passo a passo em cima, dentro de uma tela; rosto recortado embaixo | ensinar a fazer algo | `template-explicador` | motion-broll, object-separation (MIT) |
| 3 | **Cards** | começa no rosto cheio; o rosto vira uma janela e os cards se preenchem; volta ao rosto no pedido. Três peles: claro, escuro, caderno | erros, comparações, listas curtas | `ed-cards`, `cards-escuro`, `cards-caderno` | motion-broll (MIT) |
| 4 | **Palavra gigante** | pessoa recortada em fundo claro, a palavra forte enorme atrás | opinião, número, abertura forte | `template-estudio` | object-separation (MIT) |
| 5 | **Rosto com imagens** | rosto cheio, cortado por imagens e telas que cobrem a fala | história, caso | `organico-brands`, `organico-revista`, `tela-cheia` | ffmpeg |

## Sem rosto

| # | Modelo | Como é | Bom para | Amostra | Base livre |
|---|---|---|---|---|---|
| 6 | **Interface em movimento** | a tela do produto redesenhada, filmada de perto enquanto é usada | mostrar uma função | `cards`, `vidro`, `chapado` | explainer-default (MIT) |
| 7 | **Lista só com voz** | uma tela só, itens entram e são riscados no ritmo da narração | erros, checklists; é o mais barato | `template-lista-audio` | próprio |
| 8 | **Antes e depois por etapas** | os dois lados no primeiro quadro; depois 5 a 8 etapas de ~2 s no mesmo enquadramento, com progresso; volta ao início | transformação: da bagunça à tela pronta. Funciona sem voz | Reel Dghw8jDp18B | próprio |
| 9 | **Colagem explicativa** | recortes de papel, foto em preto e branco, marca-texto | "por que isso é assim", história de um assunto | `colagem-mg`, `colagem` | vox-explainer (Apache 2.0) |
| 10 | **Maquete 3D** | um mundo pequeno visto de cima que cresce e muda | como um sistema funciona | `bf-isometrico`, `iso-mg` | mg-styles-15 e papercraft (MIT), low-poly nosso |
| 11 | **Caminho** | uma linha percorre as etapas sem corte | processo, jornada | `metro`, `linha` | explainer-engaging (MIT) |

**Reserva:** tipográfico, morph, adesivos, recibo, painel de aeroporto, planta técnica.
**Fora, pelo tom das páginas:** pixel, synthwave, retrô, desenho animado, boneco, FUI.

**Ordem:** 1, 3, 6, 8, 9. Depois 7, 2, 4, 5, 10, 11.

## Ferramentas que entram

- **reanimate** (MIT): desmonta uma referência quadro a quadro e compara a nossa cópia do movimento. É como cada modelo será feito.
- **motion-design** (MIT): tempos e curvas.
- **mg-styles-15** (MIT): estilos prontos, com código.
- **video-director** (MIT): etapas com aprovação e quadros parados antes de animar.
- **sound-effects** (motion-graphics): efeitos no tempo da fala; conferir a licença de cada som.
- **onetake: não usar.** Licença proíbe uso comercial.

## Como um modelo fica pronto

1. Referência escolhida e desmontada.
2. Roteiro aprovado.
3. Cenas paradas aprovadas.
4. Trecho de 10 s aprovado.
5. Vídeo completo aprovado. Só aí vira skill.
