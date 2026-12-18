# Maquete: como o visual é montado

Fonte: réplica da referência `bf-isometrico.mp4` (estudo interno, nunca publicar).
O roteiro vem sempre da skill de conteúdo. Este arquivo diz só como montar a imagem.
Medidas em `replica/NOTAS.md`. Código: `motor/maquete.js` (peças) e `replica/replica.js` (cena montada).

## Conceito visual

Um mundo de brinquedo visto de cima, flutuando num fundo ciano.
Uma peça grande e colorida no centro carrega a ideia do roteiro.
Um boneco cabeçudo é o protagonista.
A câmera faz um só plano: começa no mundo inteiro e termina no rosto do boneco.
Texto em duas camadas: legenda palavra por palavra e selos curtos que dão nome às coisas.

## 1. Palco

| Camada | Como é | Valor |
|---|---|---|
| Fundo | Ciano chapado em elipse alta: centro claro, cantos mais escuros. Sem chão e sem horizonte. | centro `#2afbfd`, borda `#37d9d4`, canto `#3bc9c0` (`fundoRef`) |
| Base | Tabuleiro quadrado 10 × 10 em "bolo" de camadas, quinas redondas. | grama `#5ccf3c` 0,42; laranja `#e8862e` 0,2; creme `#fff2d8` 0,38 (6% maior); chapa azul `#2b8fd0` por baixo |
| Ruas | Anel de asfalto perto da borda, faixa central branca tracejada. | asfalto `#4a4f63`, largura 0,95, recuo 0,45 |
| Praça | Disco no centro com xadrez azul-claro e branco. | raio 3,4; 9 casas; `#86c8f0` e `#eaf7ff` |

O tabuleiro ocupa a largura toda do quadro e corta nas laterais. Fica na metade de cima (y 20% a 67%).
Abaixo dele sobra ciano para a legenda.

## 2. Peças (vocabulário de brinquedo)

- Todo objeto é uma caixa, um cilindro ou uma bola com quina redonda (`bloco`, `cil`, `bola`).
- Uma cor pura e saturada por objeto. Nada de textura, só janelas e xadrez.
- Prédio: caixa com grade densa de janelas pequenas e escuras (`cel: [.32, .4]`, janela `#3a1f5c`).
  O telhado tem outra cor: pirâmide vermelha, teto branco com antena e bolinha vermelha, ou teto amarelo.
- Árvore: bola verde `#2fc84a` sobre tronco curto. Carro: miniatura de uma cor.
- 5 prédios nos cantos e nas bordas, 7 árvores entre eles, 3 carros nas ruas. O centro fica livre para a peça-herói.

## 3. Peça-herói e protagonista

- A peça-herói é o objeto do roteiro (na referência, um tubo rosa `#ff2f8f` em anel aberto).
  Ela é a maior coisa da cena e a única nessa cor. Fica no centro, sobre a praça.
  Detalhes repetidos ajudam a ler a forma: anéis brancos e amarelos ao longo do tubo, amarelo nas pontas.
- O boneco tem cabeça grande (1/3 da altura), boné vermelho `#e8231f`, colete azul `#2f63d8`, calça escura e tênis branco.
  Ele fica na escala 1,6× ao lado dos prédios, para ser lido de longe.
- O boneco fica parado. Quem se move é a câmera. A ação (a bala) acontece dentro da peça-herói.

## 4. Material e luz

- Plástico fosco: `MeshStandardMaterial`, rugosidade 0,45 a 0,62. Cores com `convertSRGBToLinear()`.
- Luz de hemisfério clara (1,15) mais um sol (1,2) alto, atrás e à direita (`[9, 16, -6]`).
- Sombras curtas e macias (PCFSoft, mapa 4096). A sombra nunca fica preta.

## 5. Câmera

- Lente longa: campo vertical 22°. A perspectiva quase some e a maquete parece miniatura.
- Quadro 1: azimute 22°, elevação 37°, distância 52, alvo (0,08, −2,27, 0).
- Um plano só, 7 s, sem corte. Gira devagar em volta do centro (cerca de 45° até o meio do vídeo) e aproxima sem parar.
- Termina perto do rosto do boneco, com desfoque de profundidade no que fica longe.
- Regra de montagem: em cada frase do roteiro, a câmera vai na direção do objeto que a frase cita.

Medido: só o quadro 1. A curva da órbita não foi medida: o ajuste automático travou o azimute (ver Limites).

## 6. Texto

### Legenda (fala)

- Poppins Bold (`Lg`), branca, traço escuro `#0d0d14` com 10 px. Tamanho 62 px em 1080.
- A frase é montada inteira e centrada (x 543, y 1236 em 1080 × 1920). As palavras aparecem no lugar delas.
- A palavra nova entra 13% maior por 1 quadro.
- Frase curta: 1 a 3 palavras por vez. A frase troca de uma vez quando a próxima começa.

### Selos (nomes)

- Poppins Bold em itálico (inclinação −0,2), rotação −4°, traço escuro grosso e sombra deslocada para baixo.
- A cor diz a função: amarelo `#ffd60a` nomeia a peça, rosa `#ff3fa0` dá o número, branco faz a pergunta.
- Ficam no alto, perto do objeto citado, sem cobrir o boneco. Largura de 25% a 65% do quadro.
- Entram com mola: escala .45, .72, .9, 1, 1,08 e voltam a 1 em cerca de 9 quadros. Saem num corte seco.
- Um selo por vez, cada um por 1 a 2 s. O último selo do vídeo é a pergunta.

## 7. Ritmo (30 fps)

| Tempo | Câmera | Texto |
|---|---|---|
| 0–2 s | Mundo inteiro, giro começa | Legenda abre a premissa |
| 2–3,5 s | Gira para a peça-herói | Selo com o nome da peça |
| 3,5–5 s | Aproxima do ponto da virada | Selo com o número |
| 5–7 s | Chega ao rosto do boneco | Selo com a pergunta, até o fim |

## 8. Como encaixar um roteiro

1. Leia o roteiro da skill de conteúdo. Separe as falas e as 2 ou 3 palavras-chave.
2. Escolha a peça-herói: o objeto que a ideia precisa mostrar (buraco, faixa, poste, ônibus).
3. Monte o tabuleiro com as peças de `maquete.js`. Ponha a peça-herói no centro e o boneco ao lado dela.
4. Converta cada palavra-chave em selo: nome da peça (amarelo), número (rosa), pergunta final (branco).
5. Marque o quadro de cada palavra da legenda pela voz (`video/transcricao`).
6. Desenhe a câmera: do mundo inteiro até o rosto do boneco, passando pelo objeto de cada fala.

## Limites conhecidos

- Réplica: SSIM 0,744 e PSNR 16,13 dB no quadro 1. Ela não ficou igual. Parou quando o objetivo mudou de clonar para entender.
- O ajuste de câmera (`replica/ajusta.py`) nunca mudou o azimute. A órbita está descrita só pela observação dos quadros.
- Sem medida: o caminho da bala, o brilho na cabeça (quadros 140–150) e a força do desfoque.
