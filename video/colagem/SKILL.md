---
name: colagem
description: Cria vídeos verticais 9:16 em que cada ideia do roteiro vira uma folha montada à mão, com texto em duas vozes, recorte de gravura ou foto e uma ênfase por folha, trocada por um movimento físico. Use quando pedirem layout Colagem, colagem ilustrada, recorte e papel, ou um Motion de texto ou Animação narrada com cara de feito à mão.
---

# Vídeo Colagem

Esta skill guarda a **lógica visual**. O roteiro vem sempre da skill de conteúdo (`conteudo/gestao-de-conteudo`).
Paleta, superfície, sinal de montagem, fontes, recortes, composição e ritmo mudam a cada vídeo.

Leia antes de montar:
- `TEMPLATE.md`: 8 elementos obrigatórios, variáveis, regras de relação, formato e checagem.
- `teste-seu-jorge/folhas.html` e `LEIA.md`: um vídeo de 20 s montado por essa lógica (aprovado em 18/12/2026). Copie a estrutura do código, não as escolhas.
- `MEDIDAS.md`: como a amostra fez, com números. Só exemplo.
- Variante com movimento contínuo: `video/colagem-animada/TEMPLATE.md`.

## Passo a passo

1. **Roteiro:** receba-o pronto. Confira o formato: Colagem serve a **Motion de texto** (15–20 s, sem fala) e **Animação narrada** (60–90 s). Demonstração do app não usa Colagem.
2. **Folhas:** divida o roteiro em ideias. Uma ideia, uma folha. Em cada folha, marque as palavras da voz pesada (quem lê só elas entende a ideia) e a ênfase dominante.
3. **Variáveis:** escreva num `LEIA.md` da pasta a escolha de cada variável do `TEMPLATE.md` e o motivo tirado do roteiro. Pelo menos 4 diferem de `MEDIDAS.md`.
   - Paleta: parte das cores da marca do projeto. Se não bastam, some cores que combinem, com 2 a 4 no total.
   - Um tipo de ênfase por folha (cor, marca-texto, recorte, carimbo, anotação). Folhas seguidas contrastam em pelo menos 2 pontos.
4. **Recortes:** gravura ou foto de licença livre (domínio público, CC0). Baixar só com OK do Gustavo: diga arquivo, fonte e tamanho. Recorte o fundo com `scripts/recorta.py` e registre a origem em `CREDITOS.md`.
5. **Fontes:** use as de `fontes/` (OFL) ou a fonte da marca. Fonte nova também pede OK antes de baixar.
6. **Voz:** sem fala no Motion de texto. Na Animação narrada, os tempos de cada palavra vêm do alinhamento da voz (`video/transcricao`, `alinha`). Gerar voz gasta crédito: peça OK antes.
7. **Escreva `<pasta>/folhas.html`** a partir de `teste-seu-jorge/folhas.html`. Copie também `roda.sh` e troque nele a pasta de trabalho, os recortes e o nome do MP4.
   - `LINES`: `[folha, voz, tamanho ou largura-alvo, x, y, cor, texto]`. A voz pesada recebe largura-alvo e `fitLines()` acha o tamanho da fonte.
   - Os tempos saem do texto: cada palavra chega no tempo da leitura (ou da fala), com pausa maior depois de vírgula e de ponto.
   - A troca de folha é um movimento com direção (a nova sobe e cobre a anterior). Nunca dissolve, gira ou dá zoom.
8. **Confira parado:** `./roda.sh 0,120,240,...` renderiza só esses quadros. Veja pelo menos um quadro por folha, depois da última peça assentar.
9. **Render final:** veja o `uptime` (com load acima de 12, espere). `./roda.sh` sem argumento renderiza tudo e gera o MP4. Um render por vez.
10. **Confira o MP4:** monte uma folha de quadros (`ffmpeg ... tile`) do início ao fim e responda as 6 perguntas de "Como conferir" do `TEMPLATE.md`. Mostre ao Gustavo e espere o veredito.

## Regras aprendidas (Raea, motor HTML)

- `performance.now()` é virtual: dirija a linha do tempo por um laço de `requestAnimationFrame`.
- O Raea arredonda texto para pixel inteiro. `rotate(0.01deg)` no `transform` desliga o arredondamento.
- Conteúdo posto por `innerHTML` não tem layout antes de um quadro: meça dentro do laço, em fases (`phase`).
- `display:none` zera a medida. Esconda folha com `opacity:0`.
- Uma linha `position:absolute` não encolhe ao texto: meça os `span` das palavras com `getBoundingClientRect`.
- Mover nó no DOM trava o render e `<img>` criada por script falha. Deixe o esqueleto fixo no HTML.
- Texto do carimbo: `white-space: nowrap` e caixa larga o bastante, senão a última palavra cai para fora.
- Acento de palavra grande (Â, É) sobe acima da caixa: deixe folga para a linha de cima.
- Área segura: nada abaixo de 76 % da altura (1459 px).

## Custo

Raea no Windows a partir do WSL: 20 s (480 quadros em 1080 × 1920) levam cerca de 3 min, com o encode.

## Limites

- Falta som: não ponha efeito qualquer. O som segue `video/som` quando ela estiver pronta para este layout.
- A amostra de referência (`replica/`) é estudo interno: nunca publique nem copie marca, personagem ou imagem dela.
