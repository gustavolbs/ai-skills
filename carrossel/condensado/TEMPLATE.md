# Carrossel Condensado

Modelo: carrossel "Máquina" da BrandsDecoded (referências em `win:~/carrossel-ref/`, miolo em `miolo.png`).
O que se copia é a lógica: papel de cada slide, ordem, ritmo e grid. Fonte e cor vêm da marca do projeto (`marca.css`).

## Lógica

1. **Capa promete uma lista e provoca a melhor parte.** Título com número ("3 coisas que..."), subtítulo que puxa o último item ("A terceira parece detalhe. Não é."). Imagem em cima, texto embaixo sobre degradê.
2. **Um slide, uma ideia.** Cada slide tem um título que se entende sozinho e um texto de 1 a 2 frases.
3. **Cada papel tem uma voz de título.**
   - Instrução ou ponto: título sans pesado, caixa alta.
   - Problema ("O erro da maioria"): mesmo título, na cor de acento, em fundo claro e centralizado.
   - Tese: frase em serif grande, caixa normal, como citação. Texto de apoio em sans.
4. **Ritmo escuro/claro.** Alterne fundo escuro e claro para marcar troca de assunto. Imagem só em capa, ponto e CTA.
5. **CTA recapitula.** Título pede uma ação simples (salvar). Embaixo, a lista inteira em setas (→), uma linha por item. Imagem fecha o slide.
6. **Faixa de cabeçalho em todo slide:** @handle, marca e site/©, em letra pequena.

## Papéis (`tipo` em `conteudo.json`)

| tipo | fundo | campos |
|---|---|---|
| `capa` | escuro + imagem (54% de cima) | `titulo`, `sub`, `imagem`, `foco` |
| `ponto` | escuro, imagem nos 42% de baixo | `titulo`, `texto`, `imagem`, `foco` |
| `erro` | claro, centralizado | `titulo`, `texto` (lista de parágrafos) |
| `tese` | escuro | `titulo` (`*trecho*` = acento), `texto` |
| `cta` | claro + faixa + imagem | `titulo`, `itens`, `imagem`, `foco` |

Ordem padrão: capa, ponto, erro, tese, cta. Mais pontos: repita `ponto`/`erro` alternando o fundo. Máximo 10 slides.

## Réplica e grid

`replica/` refaz os 5 slides originais com o mesmo texto e as imagens recortadas do demo. Compare com `./compara.sh <pasta>/replica` (original ampliado | réplica, em `out/compara.png`).
Geometria medida no original (1080x1350): margem 52 px; cabeçalho a 44 px do topo, letra de 15 px; imagem do ponto a partir de 778 px; faixa do CTA de 576 a 804 px, imagem atrás dela até o fim.

Fontes do original: desconhecidas. Papéis: `--f-pesado` (sans condensada black, títulos em caixa alta), `--f-leve` (a mesma família condensada, peso leve: título de ponto e texto da tese), `--f-serif-corpo` (serif de livro), `--f-serif-tese` (serif de texto, grande), `--f-sans` (grotesca: cabeçalho e texto do erro). A réplica usa Barlow Condensed (Google Fonts, OFL; ExtraBold no pesado, Regular no leve), Liberation Serif e Inter. A original é um pouco mais estreita e alta que a Barlow.

## Como gerar

```bash
python3 render.py <pasta-do-projeto>   # gera out/s1..sN.png e out/folha.png
```

A pasta do projeto tem `conteudo.json`, `marca.css` (variáveis: `--w-leve`, `--escuro`, `--claro`, `--texto-escuro`, `--texto-claro`, `--acento-escuro`, `--acento-claro`, `--faixa`, `--f-pesado`, `--w-pesado`, `--ls-pesado`, `--f-leve`, `--f-serif-corpo`, `--f-serif-tese`, `--f-sans`), `fontes/` e as imagens. Precisa de `google-chrome` e `ffmpeg`.

## Regras

- Imagem sempre real, nunca desenhada pelo Claude (no carrossel, as pessoas querem ver coisa de verdade). Ordem:
  1. Foto de banco livre (Openverse CC0, Pexels).
  2. Se o banco não tiver foto boa: imagem gerada por IA, feita para aquela situação.
- Texto passa pelas regras de verdade do projeto (Civitasly: `docs/marketing/mensagens.md` e `marketing/claims/`).
- Confira o render: título não pode cruzar texto da imagem. No `ponto`, título de até 2 linhas e texto de até 3; senão o texto entra na imagem.
- Fundos neutros como no modelo (quase preto e creme). A cor da marca entra só como acento (título do erro e do CTA, trecho da tese).
- Serif da tese mais larga que a do modelo: ajuste `--tam-tese` e `--larg-tese` no `marca.css`.
- Imagem combina com o fundo: tela escura do app sobre fundo escuro de marca fica feio (v1 Civitasly, 18/12). Prefira contraste claro/escuro e telas atuais.

## Pele da marca
- A pele segue o grid atual da marca no Instagram (fontes, cores, cabeçalho, seta). O Condensado dá só a estrutura.
- Antes de criar o `marca.css`, abra o perfil e o sistema de posts da marca no repo dela (Civitasly: `deedscope/marketing/templates/_shared/foto.css`).
- O `marca.css` carrega antes do `base.css`. Para sobrescrever geometria ou caixa alta, use o prefixo `html .s` (ex.: `html .s .pesado { text-transform: none; }`).
- `.seta` (círculo com seta, em todo slide menos o último) fica escondida no `base.css`. A marca liga com `display: grid`.
- Logo no topo: troque o primeiro `span` do `.topo` por imagem de fundo (`font-size: 0`). Em slide claro, `filter: brightness(0)`.
