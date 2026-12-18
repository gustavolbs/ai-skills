# Chapado: a lógica do modelo

Este arquivo fixa a **lógica** do modelo. Não fixa valores. Lugar, hora, pessoa, tela e cores mudam a cada vídeo. As medidas da amostra ficam em `MEDIDAS.md`, só como exemplo de proporção.

## A ideia em uma frase

Do geral ao particular: a câmera parte de um lugar cheio de gente, escolhe uma janela, entra nela e mostra uma pessoa enquanto o produto trabalha numa tela grande atrás dela. O vídeo fecha com o resultado chegando.

O mergulho é a metáfora do roteiro: "entre todos os do bairro, este aqui". A tela é a prova: o produto fazendo a tarefa de verdade.

## Elementos obrigatórios

1. **Lugar coletivo.** Uma cena aberta com muitas unidades iguais (prédios com janelas, casas, lojas, carros). Diz "é para gente como você".
2. **Um alvo diferente.** Uma só unidade se destaca das outras (acesa, de outra cor, com um sinal). O olho vai até ela antes do mergulho.
3. **Marca escondida no mundo.** O símbolo do produto aparece no cenário, sem logo carimbado (na amostra, o sol tem o ícone).
4. **Mergulho.** A câmera cresce até o alvo encher a tela. Começa devagar e acelera. As unidades vizinhas passam enormes pelas bordas.
5. **Interior com pessoa.** Uma pessoa de frente, num lugar de trabalho simples, com três ou quatro objetos de apoio.
6. **Tela-herói.** Uma tela grande acima ou ao lado da pessoa, maior que ela. A tela começa vazia (esqueleto) e se enche com o trabalho do produto.
7. **Montagem por peças.** O conteúdo entra na tela em peças, uma de cada vez, e assenta. Depois vêm os detalhes finos.
8. **Sinal de resultado.** No fim, um aviso visual de que deu certo: anel de notificação, marca de conclusão, tremor.
9. **Espaço da legenda.** A faixa logo abaixo da linha da mesa fica livre. A legenda não vai no vídeo: a skill `legenda` (whisper) põe depois, a partir da voz.

## O que é variável

| Variável | Exemplos |
|---|---|
| Lugar coletivo | cidade, bairro, condomínio, rua de comércio, estacionamento |
| Alvo | janela, porta, varanda, carro, guichê |
| Hora | dia, fim de tarde, noite (muda a paleta) |
| Pessoa | quem é o público: idade, profissão, roupa, cabelo |
| Apoio | xícara, planta, luminária, quadro, chaves, pasta |
| Aparelho | celular gigante, monitor, tablet, notebook |
| Conteúdo da tela | a tela real do produto, com dados fictícios |
| Sinal de resultado | notificação, selo, contrato assinado, pagamento recebido |
| Paleta | da marca, dentro da regra de cores abaixo |

## Regras

1. **Três atos sem corte.** Fora (lugar), mergulho, dentro. O único corte é o final, para o fundo escuro.
2. **Fora é curto e quase parado.** Só pequenos movimentos (sol, fumaça). A fala já começa.
3. **O mergulho é rápido.** Menos de um terço do tempo do vídeo, com curva que acelera e assenta sem sobra.
4. **Dentro, a câmera não se mexe.** A vida vem dos detalhes: vapor, piscar, luminária.
5. **A tela é o herói, não a pessoa.** A tela é maior e fica no centro. A pessoa olha para o próprio aparelho, não para a câmera.
6. **Da tela vazia à tela cheia.** O antes e depois acontece dentro da tela. Esqueleto primeiro, peças depois, detalhes por último.
7. **Uma peça por vez.** Cada peça entra girada e assenta reta, uma depois da outra.
8. **Resultado só no fim.** O sinal de resultado vem depois que a tela está cheia.
9. **Legenda fora do vídeo.** Nada de texto queimado. O modelo só define o estilo da legenda (abaixo).
10. **Três cores e meia.** Um escuro quase preto, um claro, um destaque quente e um tom intermediário para variar as unidades. O destaque toma o interior inteiro (a parede).
11. **Vetor chapado.** Sem contorno, sem degradê, sem sombra. Pessoa redonda e simples, formas acabadas. Granulado leve é opcional.

## Formato

- Vertical 9:16.
- Fora: céu na metade de cima, unidades no meio, chão claro embaixo.
- Dentro: parede nos 70% de cima com a tela-herói no centro do terço de cima; pessoa abaixo dela, atrás do aparelho; mesa escura nos 30% de baixo.
- Faixa livre logo abaixo da linha da mesa, para a legenda.

## Ritmo (em fração da duração total)

| Momento | Quando | O que acontece |
|---|---|---|
| Lugar | 0% a 8% | cena aberta quase parada, fala começa |
| Mergulho | 8% a 22% | câmera cresce até o alvo, acelerando, e assenta |
| Dentro, parado | 22% a 60% | pessoa e tela vazia; fala conduz |
| Peças entram | 60% a 78% | conteúdo entra na tela, uma peça por vez |
| Detalhes | 78% a 92% | linhas, números e imagem preenchem as peças |
| Resultado | 92% a 98% | anel de progresso fecha, aviso pulsa, tela treme |
| Corte | 98% ao fim | fundo escuro; a legenda da última frase fica sozinha |

A amostra tem 5 s. Para vídeo mais longo, estique "dentro, parado" e "peças entram". Se o roteiro tiver mais etapas, cada etapa vira uma rodada de peças na mesma tela, sem novo mergulho.

## Como o roteiro encaixa

| Parte do roteiro | Onde vai |
|---|---|
| Para quem é | lugar coletivo e a primeira frase da fala |
| Gancho | o alvo diferente e o mergulho |
| O problema ou a rotina | dentro, parado |
| O que o produto faz | peças entrando na tela |
| Resultado | sinal de resultado e última frase |

O roteiro vem da skill `gestao-de-conteudo`. Este modelo só dá a forma.

## Estilo da legenda

A legenda entra depois, com a skill `legenda` sobre o vídeo com voz:

```bash
python3 video/legenda/scripts/legenda.py entrada.mp4 saida.mp4 --texto fala.txt --y 0.76 --cor <destaque da marca>
```

- `--y 0.76`: logo abaixo da linha da mesa (y ≈ 0,71), acima do limite de 0,8.
- `--cor`: o destaque quente da marca (Civitasly: `c6a77b`).
- Duração do vídeo = duração da fala. Estique "dentro, parado" e "peças entram" até caber.

## Erros a evitar

- Tela com bolhas de chat genéricas como herói: clichê de vídeo feito por IA. Use a tela real do produto.
- Pessoa grande e tela pequena: inverte o herói.
- Mergulho lento ou com sobra no fim: perde a energia.
- Muita coisa se mexendo dentro: o olho tem que ir só para a tela.
- Copiar a amostra: mesma cidade, mesma pessoa, mesmo cardápio. A amostra é só estudo.

## Checagem antes de entregar

- [ ] Uma só unidade se destaca antes do mergulho?
- [ ] O mergulho dura menos de um terço do vídeo?
- [ ] Dentro, a câmera fica parada?
- [ ] A tela é maior que a pessoa e começa vazia?
- [ ] As peças entram uma de cada vez?
- [ ] O resultado aparece só com a tela cheia?
- [ ] A palavra-chave de cada frase está na cor de destaque?
- [ ] Nada da amostra (lugar, pessoa, tela, texto, marca) foi copiado?
