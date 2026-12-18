# Colagem (modelo 23): referência desmontada

Visto quadro a quadro em 18/12/2026, sem som. Nada daqui é copiado: nem marca, nem frase, nem imagem.

## Fontes lidas

| Fonte | O que é | Licença |
|---|---|---|
| `combo.brandsdecoded.com.br/combo-ultra-black/assets/combo/motion2/colagem.mp4` | a amostra do modelo 23. 288×512, 24 qps, 5 s, 120 quadros | do site; só estudo, fora do git |
| mesma pasta, `colagem-animada.mp4` | a amostra da Colagem animada (32), para comparar | idem |
| github.com/Vincentwei1021/mg-styles-15, `prompts/06-collage.md` e `demos/06-collage/index.html` | colagem de papel em Canvas2D | MIT |
| github.com/per-simmons/vox-explainer-skill, `references/motion.md` | regras de colagem explicativa no estilo Vox | MIT |

O "vox-explainer (Apache 2.0)" citado em `referencias/modelos-de-video.md` não foi achado com esse nome. O mais próximo é o de per-simmons, MIT.

## O que define o modelo (amostra 23)

**Fundo.** Chapado, uma cor por cena, alternando papel creme e a cor da marca (laranja na amostra). Sem gradiente. O papel tem grão leve.

**Moldura fixa.** Quatro cantoneiras de corte (marcas de gráfica) e um grid fino de terços, bem apagado. Ficam paradas em todas as cenas e amarram o vídeo.

**Tipografia em duas vozes.**
- Grito: grotesca condensada, muito pesada, caixa alta, em 2 ou 3 linhas empilhadas, alinhada à esquerda.
- Sussurro: serifa itálica fina, pequena, que liga as palavras fortes ("parece com as outras,", "é", "conheça").
- Uma palavra da frase troca de cor (laranja no creme, creme no laranja). Só uma.

**Imagem.** Recorte em preto e branco (bustos de mármore, moedas antigas), sem contorno, sobre um disco ou bloco chapado da cor da marca. A cor nunca vem da foto; vem do bloco atrás dela.

**Carimbo.** Etiqueta pequena com contorno fino, texto mono espaçado ("LOGO · SITE · RÓTULO"), girada cerca de -4°. Fica ao lado da palavra que explica.

**Bloco de cor como tarja.** Retângulo chapado que abre da esquerda para a direita e recebe a palavra dentro ("NORTE"). As letras dentro da tarja têm base levemente irregular, como letra recortada.

## Ritmo (24 qps)

| Quadros | O que acontece |
|---|---|
| 0–5 | cena anterior parada |
| 6–7 | a cena inteira sai para a esquerda em 2 quadros; corte seco para o fundo novo |
| 8–12 | fundo vazio, cerca de 0,2 s |
| 13–17 | "SUA" entra letra a letra |
| 19–27 | "IMAGEM" entra letra a letra |
| 28–42 | pausa, cerca de 0,6 s |
| 43–45 | "é" (itálico) |
| 49–62 | "INEGOCIÁVEL" letra a letra |
| 63–71 | pausa |
| 72–74 | o carimbo cai: vem maior e borrado e assenta em 3 quadros |
| 75–97 | tudo parado, cerca de 1 s |
| 98–100 | a cena sai para a esquerda; corte seco para o creme |
| 105–112 | "conheça" se escreve da esquerda para a direita (máscara) |
| 108–114 | um fio vertical vira tarja e cresce para a direita |
| 113–114 | o recorte do busto aparece no canto |
| 113–119 | "NORTE" entra letra a letra dentro da tarja |

**Entrada de letra.** Cada letra leva 2 a 3 quadros: começa um pouco abaixo, borrada e transparente, e assenta. Uma letra nova a cada 1 a 1,5 quadro. Palavra de 6 letras: cerca de 9 quadros.

**Entrada por palavra, no ritmo da fala.** A frase não entra inteira: entra palavra por palavra, com pausas entre elas. Isso conflita com a regra 1 do Tipográfico (frase inteira no início da cena). Fica para o Gustavo decidir no trecho de 10 s.

**Saída.** A cena inteira desliza para a esquerda em 2 a 3 quadros, com borrão de movimento. Nada de fade nem redemoinho.

**Parado de verdade.** Depois que a frase assenta, nada se mexe. O movimento é só entrada e saída.

## Colagem animada (32), para não confundir

Mesmo kit (grid, cantoneiras, duas vozes, recorte P&B), mas com mais coisa viva: número que conta (+7 MIL a +120 MIL), sublinhado que cresce, moedas que entram, fundo preto além do creme e do laranja, cabeçalho mono com nome e contador de página ("06 / 22"). A 23 é mais quieta: frase, recorte, carimbo.

## O que os pontos de partida livres somam

- **mg-styles-15 (collage):** sombra quente e curta embaixo do recorte, que encolhe quando o papel encosta; tremor de mão de até 2 px em passos de 1/12 s; papel "batido" na mesa em 3 passos com leve achatamento; transição carregada por elemento, nunca por fade.
- **vox-explainer (per-simmons):** papel que cai em 4 a 8 quadros, sem sobra; nada de escala a partir de zero, giro, flip, glitch ou dobra de página; câmera nunca 100% parada (empurrão de 3 a 10%); um fato novo a cada 3 s no máximo.
- **Conflito:** a amostra 23 é limpa, sem sombra, tremor nem câmera viva. Na primeira rodada sigo a amostra. Sombra, tremor e câmera entram depois, um por vez, se o Gustavo pedir.

## Para o Civitasly

- Cor da marca no lugar do laranja: verde `#007a52`. Tinta `#1c1c1a`. Papel creme `#ece6d9`.
- Fontes com OFL, em `fontes/`: Anton (grito), Instrument Serif Italic (sussurro), IBM Plex Mono Medium (carimbo).
- Recortes: gravuras e ilustrações de domínio público ou CC0, em preto e branco, anotadas em `CREDITOS.md`.
