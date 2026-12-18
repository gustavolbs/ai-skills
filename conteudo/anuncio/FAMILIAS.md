# As duas famílias

As duas famílias são feitas 100% com IA, código e gravação de tela. Nenhuma pede filmagem.

| | A. Pessoa com o produto | B. Motion de texto e tela |
|---|---|---|
| Quando usar | a dor é uma cena do dia a dia (rua, carro, visita) | a dor cabe numa pergunta ou num número |
| Duração | 25 a 45 s no primeiro teste | 15 a 25 s |
| Prova na Biblioteca | ALICIA roda há 6 meses com esse formato | Jusfy e ActaUp, entre os mais vistos |
| Custo | maior: pessoa por IA e voz | menor: motion, tela e voz curta |

Na dúvida, comece pela B: é mais barata e testa o ângulo mais rápido.

## A. Pessoa com o produto

Uma pessoa do público usa o produto no meio do dia. A tela real aparece por cima dela.

| Segundo | O que acontece |
|---|---|
| 0 a 2 | A pessoa em movimento, num lugar da dor, fala com o público. Texto grande com a fala. |
| 2 a 6 | A dor em uma cena: o que ela teria de fazer sem o produto. |
| 6 a 10 | Ela pega o celular. A tela real ocupa o quadro e mostra a ação que ela diz. |
| 10 até o fim menos 5 | A ação vira resultado, em 2 ou 3 telas. A pessoa reage entre elas. |
| últimos 5 | Oferta, botão com o texto da página e a marca. |

**Como fazer com IA:**

- **Pessoa:** o avatar do projeto. O avatar fica no repositório do projeto, não na fábrica. Procure o caminho na ficha. Sem caminho na ficha, pergunte ao Gustavo e anote na ficha.
- **Cenas da pessoa:** imagem por IA do avatar no lugar da dor, animada por imagem para vídeo, em planos de 2 a 3 s. Câmera na mão, luz do dia ou da rua.
- **Tela:** gravação real do app, composta por cima da cena ou em tela cheia. Nunca uma tela gerada por IA.
- **Fala:** voz do projeto pelo `video/voz`, com a boca sincronizada só nos planos em que a pessoa fala para a câmera.

## B. Motion de texto e tela

Texto grande e a tela real do produto. Sem pessoa.

| Segundo | O que acontece |
|---|---|
| 0 a 2 | Pergunta ou número gigante, que o público reconhece. |
| 2 a 5 | A dor em 2 ou 3 peças rápidas: mensagem, papel, notificação. |
| 5 a 8 | A tela real entra e enche o quadro. |
| 8 até o fim menos 4 | O produto faz a ação, com 1 frase curta por tela ("Você revisa."). |
| últimos 4 | Oferta, botão com o texto da página e a marca. |

**Como fazer com IA:**

- **Motion:** o mesmo motor `.tsx` do `video/chapado`, com componentes novos que saem do storyboard. Não parta de `chapado.tsx` nem de `chapado/civitasly/anuncio*.tsx`: são o layout orgânico e o anúncio reprovado. Crie os componentes em `video/anuncio/` no primeiro uso.
- **Tela:** gravação real do app, com zoom no ponto da ação.
- **Peças da dor:** recorte ou imagem por IA de objetos do dia a dia. Nada que imite a marca de outra empresa.
- **Voz:** padrão com narração curta. Sem voz só se o Gustavo pedir; aí o texto da tela conta tudo.

## O que as duas têm em comum

1. Gancho nos segundos 0 a 2, com texto grande.
2. Tela real do produto até o segundo 6 a 10, ocupando o quadro.
3. Troca a cada 1,5 a 3 s: corte, peça nova, zoom ou fundo.
4. Legenda grande no centro, com a palavra-chave destacada.
5. Fim com oferta concreta e botão com a marca.
