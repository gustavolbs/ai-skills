# Chapado (modelo 25): referência desmontada

Fonte: `chapado.mp4` da página combo.brandsdecoded.com.br (pasta `assets/combo/motion2/`), 5 s, 288 x 512, 24 quadros por segundo. Visto quadro a quadro em 18/12/2026, sem som. O arquivo ficou fora do repositório. Ponto de partida de código: `demos/01-flat-vector` do mg-styles-15 (MIT), que faz o mesmo mergulho pela janela. **Nada da referência é copiado:** personagem, cidade, telas e texto são nossos.

## O que define o modelo

**A câmera mergulha numa janela da cidade e cai dentro da vida de uma pessoa com uma tela.** Uma cidade chapada abre o vídeo; uma janela acesa puxa o olho; a câmera entra por ela; lá dentro, alguém trabalha e uma tela grande mostra o produto acontecendo. Legenda em pílula embaixo, no ritmo da fala.

## Composição (1080 x 1920)

| Cena | O que tem |
|---|---|
| Cidade | céu escuro chapado, sol simples, nuvens claras; prédios claros com janelas em bolinhas na cor de destaque; **uma** janela acesa e diferente das outras (é o alvo); calçada clara embaixo |
| Interior | parede na cor de destaque, mesa escura na metade de baixo; pessoa de frente atrás do notebook; tela grande acima dela (uns 45% da largura); quadro na parede, luminária, xícara e planta como apoio |
| Legenda | pílula arredondada, centrada em y ≈ 1440; texto pequeno e pesado; palavra-chave na cor de destaque |

## Ritmo e movimento (quadros a 24 por segundo)

1. **Cidade (q0 a q14):** quase parada. Só o sol e a fumaça se mexem. A legenda já corre.
2. **Mergulho (q14 a q27, cerca de 0,55 s):** a câmera cresce em escala até a janela encher a tela. Acelera no caminho (começa devagar e chega rápido) e assenta sem sobra visível. Linhas de velocidade saem do centro só durante o mergulho. As janelas vizinhas passam enormes pelas bordas. No código de base, a escala é interpolada em logaritmo, com entrada `pow 2.2` até o vidro.
3. **Interior parado (q28 a q72):** só pequenos movimentos: vapor da xícara, olhos piscam, luminária balança. A legenda troca palavra a palavra.
4. **O produto acontece (q76 a q100):** cartões entram na tela grande, um de cada vez, girados, e assentam retos (encaixe por item, uns 4 quadros cada).
5. **Fechamento (q100 a q116):** um círculo marca um ponto da tela, um anel pulsa como notificação, linhas de tremor dos lados. Corte seco para escuro no fim.

## Traço e cor

- Vetor chapado, sem contorno, sem degradê. Personagem redondo e simples: cabeça circular, olhos com óculos, cabelo em uma forma só.
- Três cores e meia: escuro quase preto, creme, laranja vivo e um cinza-creme para variar os prédios. A cor de destaque toma a parede inteira do interior.
- Leve granulado.

## Legenda

Pílula na cor oposta ao fundo, palavra por palavra, que **cresce** quando entra (pop curto). Isso difere da regra de leitura do Tipográfico (frase inteira na tela). Proposta para nós: frase curta inteira na pílula, com a palavra falada destacada. A decidir com o Gustavo.

## Para o Civitasly

- Cores da marca (brand v2, `~/WORK/deedscope/packages/design-tokens/src/index.ts`): papel, verde-floresta, ardósia, sálvia, dourado e tinta. Sem vermelho, rosa ou terracota.
- Letra: DM Serif Display e DM Sans.
- Tela do app: a real e atual, com dados fictícios (regra do formato demonstração do app).
