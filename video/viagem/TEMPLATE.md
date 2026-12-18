# Viagem: a lógica do modelo

Este arquivo fixa a **lógica** do modelo. Não fixa valores. Lugar, hora, veículo, paisagem e cores mudam a cada vídeo. As medidas da amostra estudada ficam em `MEDIDAS.md`, só como exemplo de proporção.

Fonte do estudo: réplica quadro a quadro da amostra (`replica/`, uso interno, nunca publicar).

## A ideia em uma frase

Alguém vai de um ponto a outro. O herói fica parado na tela, o mundo passa por trás, uma barra conta quanto falta, e o vídeo termina na chegada.

A jornada é a metáfora do roteiro: "do anúncio ao contrato", "da visita à chave", "do zero ao primeiro aluguel". O destino é o resultado que o roteiro promete.

## Elementos obrigatórios

1. **Herói fixo.** Um veículo (ou quem viaja) num ponto fixo, no terço esquerdo, sobre o chão. Ele nunca sai do lugar. Só tem vida própria: balança, rodas giram, solta fumaça.
2. **Mundo em camadas.** Pelo menos quatro planos de profundidade que passam da direita para a esquerda, cada um numa velocidade. Quanto mais perto, mais rápido.
3. **Chão com ritmo.** Um elemento repetido no plano mais próximo (postes, faixa tracejada) que mostra a velocidade.
4. **Barra de progresso no topo.** Rótulo do que avança à esquerda, número à direita, ícone do herói andando na linha. Ela anda junto com o mundo.
5. **Título de duas linhas.** Linha 1 em cor de tinta, linha 2 na cor de destaque. Entra palavra por palavra e sai antes da chegada.
6. **Sinais de chegada.** Pelo menos dois avisos antes de parar: o destino aparece no horizonte e uma placa com o nome do destino entra.
7. **Frenagem.** O mundo desacelera até parar. O herói reage ao freio (inclina para a frente e volta).
8. **Carimbo final.** Uma palavra curta com ponto ("CHEGAMOS."), que entra grande e assenta, um pouco torta.

## O que é variável

| Variável | Exemplos |
|---|---|
| Herói | van, carro, caminhão, bicicleta, barco, pessoa a pé |
| Paisagem | cidade, campo, praia, serra, bairro |
| Hora | manhã, tarde, noite (muda a paleta, não a lógica) |
| Destino | cidade, prédio, chave, contrato assinado |
| Rótulo da barra | "NA ESTRADA", "DO ANÚNCIO AO CONTRATO" |
| Título | a promessa do roteiro, até 3 palavras por linha |
| Carimbo | a palavra da virada: "CHEGAMOS.", "FECHADO.", "ALUGADO." |
| Adereços | bagagem, passageiros, placas, postes, árvores |
| Paleta | da marca, dentro da regra de cores abaixo |

## Regras

1. **O mundo anda, o herói não.** Nada de câmera seguindo nem herói cruzando a tela.
2. **Velocidade por profundidade.** Fundo quase parado, meio devagar, frente rápida. A razão entre o plano mais lento e o mais rápido é grande (mais de 100 vezes).
3. **Velocidade constante na promessa.** O mundo anda igual enquanto o título está na tela. Só desacelera na chegada.
4. **A barra conta a história.** Ela vai de 0 ao destino junto com a distância. No fim o número vira o nome ou a sigla do destino, na cor de destaque.
5. **Um texto grande por vez.** O título sai antes que a placa e o carimbo apareçam.
6. **Chegada em degraus.** Horizonte muda, placa entra, mundo freia, câmera aproxima um pouco, carimbo entra. Nessa ordem, um logo depois do outro.
7. **O carimbo só depois da parada.** Nunca com o mundo andando.
8. **Mundo infinito com peças finitas.** As fileiras de fundo se repetem: a fileira volta para trás e segue. O corte não pode aparecer.
9. **Quatro cores.** Um fundo claro, uma cor de destaque quente, uma cor forte fria e uma tinta quase preta. O destaque vai só em três ou quatro lugares: herói, sol (ou lua), linha 2 do título e um ou outro adereço.
10. **Vetor chapado.** Sem degradê, sem sombra projetada, formas geométricas simples. Só o herói tem contorno escuro fino. Granulado leve por cima é opcional.

## Formato

- Vertical 9:16, uma cena só, sem corte.
- De cima para baixo: barra, título, céu, faixa do meio, chão do herói, faixa da frente.
- A cena ocupa os 60% de baixo. O topo é do texto.
- Letra do título e do carimbo: pesada, sem serifa, caixa alta. Rótulo da barra e linha pequena da placa: monoespaçada, pequena, espaçada.
- Título e carimbo são desenho, não legenda. A legenda da fala não vai no vídeo: a skill `legenda` (whisper) põe depois, com `--y 0.47` (céu, entre o título e o sol) e `--cor` no destaque da marca. Posição ainda não conferida com voz.

## Ritmo (em fração da duração total)

| Momento | Quando | O que acontece |
|---|---|---|
| Título entra | 0% a 25% | palavra por palavra, cada uma sobe de trás de uma linha invisível |
| Promessa | 25% a 58% | título parado, mundo a velocidade constante, barra subindo |
| Título sai | 58% a 62% | apaga em poucos quadros, com leve borrão |
| Destino surge | 60% a 75% | o horizonte muda (cidade sobe, campo vira porteira) |
| Placa entra | 64% a 95% | desliza com o mundo e para no lugar |
| Frenagem | 71% a 95% | mundo desacelera; herói inclina para a frente e volta até 99% |
| Aproxima | 90% a 97% | câmera chega uns 3% mais perto |
| Barra vira destino | ~95% | número vira nome do destino na cor de destaque |
| Carimbo | 97% ao fim | entra grande, assenta em poucos quadros e fica |

A amostra tem 5 s. Para vídeo mais longo, estique a promessa e repita a lógica em trechos: cada parada é uma "cidade" no caminho, e o mundo muda atrás do herói, sem corte.

## Como o roteiro encaixa

| Parte do roteiro | Onde vai |
|---|---|
| Gancho / promessa | título, duas linhas |
| O que está em curso | rótulo da barra |
| Etapas | paradas no caminho (vídeo longo) ou adereços que passam |
| Resultado | destino na placa e no fim da barra |
| Virada | carimbo |

O roteiro vem da skill `gestao-de-conteudo`. Este modelo só dá a forma.

## Erros a evitar (do que já foi recusado)

- Cena vazia: céu grande sem nada. O quadro precisa de camadas cheias de detalhe.
- Paleta apagada: o modelo vive de contraste forte entre quatro cores.
- Herói tosco: bonecos com cara feia e formas tortas. Formas simples, mas acabadas.
- Tela de celular com bolhas de chat como herói: clichê de vídeo feito por IA.
- Copiar a amostra: mesma van, mesma cidade, mesmo texto. A amostra é só estudo.

## Checagem antes de entregar

- [ ] O herói fica parado na tela do primeiro ao último quadro?
- [ ] Há pelo menos quatro planos com velocidades diferentes?
- [ ] A barra chega ao destino junto com a parada?
- [ ] O título sai antes da placa?
- [ ] O carimbo entra só com o mundo parado?
- [ ] O destaque aparece em no máximo quatro lugares?
- [ ] Nada da amostra (veículo, cidade, texto, marca) foi copiado?
