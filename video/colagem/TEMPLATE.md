# Colagem: o layout, tirado da réplica

Um modelo só para os antigos 23 **Colagem** e 31 **Colagem simples**. Os dois vieram do mesmo arquivo de amostra (`assets/combo/motion2/colagem.mp4`, em duas páginas do combo). Duas sessões o mediram em separado, e os números batem.

**Isto é layout, não roteiro.** O roteiro vem sempre da skill `gestao-de-conteudo` (objetivo, formato, fala, tabela Fala | Cena). Este arquivo diz só como transformar esse roteiro em tela.

Fontes dos números (medidos na amostra, quadro a quadro):
- réplica desta pasta, `replica/` (Raea, HTML): 29,8 dB PSNR, SSIM 0,964;
- réplica da Colagem simples, `video/colagem-simples/replica/` na branch `claude/video-tipografia-f8beeb` (Raea, TSX): 34,3 dB, SSIM 0,974. É a melhor das duas; use-a como base de código.

## Unidades

- Posições e tamanhos em pixels da amostra (288 × 512). No canvas 1080 × 1920, multiplique por 3,75.
- Tempo em quadros a partir de 0, a 24 qps. Quadro 24 = 1 s.

## Em quais formatos entra

| Formato (skill de conteúdo) | Fala | Como a Colagem serve |
|---|---|---|
| Motion de texto (15–20 s, 5–7 frases) | não | uma frase do roteiro = uma folha; o texto entra no ritmo de leitura |
| Animação narrada (60–90 s) | sim | um trecho da fala = uma folha; cada palavra entra no quadro em que é dita |

## A gramática visual (como montar)

1. **Folha.** Cada cena é uma folha de papel: placa de cor chapada + cantoneiras de corte + o que está em cima. A folha inteira entra e sai junta, cantoneiras incluídas.
2. **Duas vozes de texto.**
   - Grito: grotesca condensada pesada, caixa-alta, empilhada, alinhada à esquerda. Leva as palavras que a fala acentua.
   - Sussurro: serifa itálica fina, minúscula, menor. Leva os conectivos e as palavras de ligação.
   O olho lê só o grito e já entende a frase.
3. **Um destaque de cor por folha.** Uma palavra troca de cor: destaque sobre papel claro, creme sobre a cor da marca. Nunca duas.
4. **Recorte P&B sobre cor chapada.** Foto ou gravura sem fundo, em preto e branco. A cor vem do disco ou bloco atrás dela, nunca da imagem.
5. **Carimbo.** Etiqueta pequena com contorno, texto mono espaçado, girada ~−5°. Mostra em concreto uma palavra vaga da mesma folha. Bate na folha com escala que passa do ponto e volta.
6. **Tarja.** Bloco da cor de destaque que abre da esquerda para a direita e recebe uma palavra curta dentro. É o maior peso visual do vídeo: use uma vez por bloco de ideia, na palavra que fecha esse bloco.
7. **Entrada letra a letra.** Cada letra sobe, desborra e assenta em 4–5 quadros, com 1 a 2 quadros entre letras. Palavra por palavra, com pausas entre elas.
8. **Parado de verdade.** Depois que o último elemento assenta, nada se mexe até a folha sair.
9. **Troca de folha = empurrão.** A folha sai para a esquerda acelerando, corte seco para a placa nova, a folha nova entra da direita freando. Nada de fade, giro ou zoom.
10. **Quarto de baixo limpo.** Nada abaixo de y ≈ 390 (76 % da altura): ali fica a interface do Reels.

## Como o roteiro vira folhas (regras de encaixe)

- **Tudo o que está na tela vem do roteiro.** Grito, sussurro, carimbo e tarja usam palavras da fala ou da frase aprovada. Não se acrescenta texto.
- **Qual palavra é grito:** a que a voz acentua (narrado) ou a que carrega o sentido da frase (sem fala). O resto é sussurro ou fica fora da tela.
- **Carimbo só se a frase nomeia coisas concretas.** Ele mostra 1 a 3 itens que a própria fala diz. Se a fala não diz, não há carimbo. (A skill de conteúdo proíbe listas de três palavras no texto; o carimbo não pode virar uma.)
- **Onde o produto aparece** decide o objetivo do roteiro, não o layout. A tarja só leva a marca se o roteiro põe a marca ali. Em engajamento, a marca pode ficar só no @ e no texto do post.
- **Tempo de cada folha:**
  - narrado: a folha dura o trecho de fala. A última palavra assenta e a folha fica parada ~0,8 s antes de sair;
  - sem fala: a frase fica na tela o tempo de ler duas vezes (regra do Motion de texto). Na amostra, a folha B monta em 69 quadros, fica 19 parada e sai em 6.
- **Narrado:** o início de cada palavra vem do tempo da fala (`video/transcricao`). A letra começa 1 a 2 quadros antes da palavra ser dita.
- **Motion de texto pede "um elemento só, sempre no mesmo lugar".** Na Colagem, esse elemento é escolhido pelo roteiro (o recorte, a tarja ou o carimbo). Ele fica no mesmo lugar em todas as folhas.

## Camadas (de baixo para cima)

1. **Placa de papel.** Cor chapada com grão leve. Alterna papel claro e cor da marca a cada folha. Troca por corte seco.
2. **Guias.** Uma linha horizontal clara em y 232–234,4 e uma vertical em x 144–146, bem apagadas, cada uma com uma sombra escura muito fraca do lado. São da placa: não se movem.
3. **Folha** (move junta):
   - cantoneiras em L nos cantos do retângulo (30,6; 83,9) a (257,8; 380,4), braço de 12 px e traço de 3 px no canvas 1080, cor da tinta, braços para fora;
   - disco ou tarja de cor;
   - recorte P&B;
   - texto;
   - carimbo.

## Paleta (medida)

| Papel | Cor |
|---|---|
| Placa clara (creme) | `#dfd6c9` |
| Placa da marca (laranja) | `#ef5d24` |
| Destaque (palavra, tarja, disco) | `#fa581f` |
| Tinta | `#0b0905` |
| Creme da palavra sobre a cor da marca | `#ebe2d2` |
| Guia clara / escura | branco 18–25 % / preto 4–7,5 % |

O destaque é um pouco mais vivo que a placa da marca. Assim a tarja aparece até sobre ela.
Para trocar de marca: placa clara, cor da marca (placa e destaque, este um pouco mais saturado) e tinta quase preta.

## Fontes e tamanhos

| Voz | Fonte (OFL, em `fontes/`) | Tamanho |
|---|---|---|
| Grito | Anton, caixa-alta | 68,2 px em linhas empilhadas (até ~7 letras por linha); 53–53,5 px na linha que ocupa a largura (até ~11 letras); 99 px dentro da tarja (até ~5 letras) |
| Sussurro | Instrument Serif Italic, minúscula | 27,5 px em frase; 38 px em palavra solta; 62 px quando abre a folha |
| Carimbo | IBM Plex Mono Medium, caixa-alta | 10 px, espaço entre letras 0,6 px, itens separados por " · " |

- Margem esquerda do texto: x 15 a 21. A linha de destaque enche a largura (x 16 a 272).
- Entre linhas de grito, o topo da letra avança 0,92 do tamanho da fonte.
- A letra da amostra é um pouco mais estreita e pesada que a Anton. A Anton é a mais próxima com licença livre.

## Composições da amostra (três folhas, servem de modelo)

- **Imagem em cima, frase embaixo (A).** Disco de cor com recorte, no alto à esquerda (x 18–180, y 86–236). Embaixo: sussurro em y 252, grito em y 280 e y 333.
- **Frase que monta com carimbo (B).** Grito em duas linhas (y 87 e 150). Sussurro curto à esquerda (y 224). Carimbo no vão à direita do sussurro: 152 × 25 px, centro (164,5; 239,5), girado −4,9°. Linha de destaque embaixo (y 266).
- **Abertura e tarja (C).** Sussurro grande no alto (y 146), subindo de trás de uma linha invisível em y 206. Tarja de x 15 a 272, y 228 a 342. Palavra na tarja em y 237, x 33. Recorte P&B no alto à direita (x 176–276, y 66–190).

## Curvas

- **Saída da folha (ease-in, para a esquerda).** Deslocamento por quadro: 0,5 → 2,2 → 8 → 20 → 125 → 300 px.
- **Entrada da folha (ease-out, da direita),** logo após o corte: 191 → 108 → 35 → 20 → 11 → 6 → 1 px (ou 110 → 63 → 36 → 20 → 6 → 3 → 1 na terceira folha).
- **Letra de grito.** Com `dt` = quadros desde o início da letra: opacidade `1 − 2^(−2·dt)` e descida `36 · 2^(−2·dt)` px (≈ 0,4 → 0,72 → 0,87 → 0,95 → 1). Borrão vertical leve nos 2 primeiros quadros.
- **Palavra na tarja.** Mesma curva, mais lenta: descida `40 · 2^(−dt)`. Letras desencontradas.
- **Sussurro que sobe (abertura).** Sem fade: descida `40 · 0,55^dt` px, cortado por máscara até a última letra firmar.
- **Sussurro curto.** Fade de 3–4 quadros com subida pequena.
- **Carimbo.** Escala por quadro 1,5 → 1,15 → 0,95 → 0,95 → 1; opacidade 0,2 → 0,7 → 0,83 → 0,9 → 1. Na amostra entra com rastro de movimento.
- **Tarja.** Nasce como fio de 2 px e cresce para a direita, devagar e depois rápido: largura por quadro ≈ 2, 4, 20, 36, 66, 122, 216, 234, 245, 252, 257 px.
- **Recorte.** Aparece em ~7 quadros subindo 12 px (opacidade 0,14 → 0,98).

## Linha do tempo da amostra (quadros)

| Quadro | Evento |
|---|---|
| 0–7 | folha A parada; sai para a esquerda em 2–7 |
| 8 | corte seco para a placa da marca; folha B entra até 14 |
| 13–15 | SUA |
| 19–26 | IMAGEM |
| 27–42 | pausa (0,7 s) |
| 43 | "é" |
| 49–61 | INEGOCIÁVEL, em creme |
| 72–76 | carimbo bate |
| 77–95 | tudo parado (0,8 s) |
| 96–101 | folha B sai |
| 102 | corte seco para a placa clara; folha C entra até 108 |
| 104–112 | "conheça" sobe |
| 108–118 | tarja cresce |
| 112–118 | recorte aparece |
| 112–119 | NORTE, na tarja |

O vídeo é um laço: a folha A do quadro 0 é a última folha da volta anterior.

## Parâmetros para trocar o conteúdo

| Parâmetro | Regra |
|---|---|
| Grito | 1 a 2 linhas, até ~7 letras por linha a 68 px |
| Sussurro | minúsculo, curto, da própria fala |
| Destaque | 1 palavra por folha, até ~11 letras a 53 px |
| Carimbo | 1 a 3 itens que a fala nomeia, separados por " · " |
| Palavra na tarja | até ~5 letras a 99 px |
| Recorte | foto nossa, CC0 ou domínio público, P&B, sem fundo (`CREDITOS.md`) |
| Cores | placa clara, cor da marca, destaque, tinta |
| Início de cada palavra | do tempo da fala (narrado) ou do ritmo de leitura (sem fala) |

Fixos: guias, cantoneiras, curvas, margem esquerda, empurrão para a esquerda, corte seco.

Na réplica desta pasta (`replica/rep.html`): `LINES` (id, folha, voz, tamanho, x, y, cor, texto), `#stamp`, `assets/`, `letras.json`/`cena_c.json` (inícios), `ENTRY_*`/`EXIT_*`/`TARJA`/`BUSTO`/`CARIMBO` (curvas: mude só o quadro de início).

## O que não ficou igual

- Esta réplica: 29,8 dB. Falta o ajuste horizontal sub-pixel por letra (0,25 a 1,75 px), o recorte e o "conheça" da folha C, a entrada do carimbo.
- Réplica da Colagem simples: 34,3 dB. Falta o rastro do carimbo e o peso exato da letra.
- O piso do codec da amostra é ~41 dB. Nenhuma das duas chegou lá. As diferenças ficam abaixo de 2 px ou de 3 quadros e não mudam a gramática acima.
- O grão do papel não foi medido como regra; as réplicas copiam a placa da amostra (só uso interno).
- A amostra não tem som. O ritmo da fala foi deduzido das pausas.
