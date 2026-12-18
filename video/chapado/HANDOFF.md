# Chapado: handoff (18/12/2026)

## Feito
- Referência desmontada: `REFERENCIA.md` (chapado.mp4 da BrandsDecoded, 5 s, quadro a quadro; e o mergulho pela janela do `demos/01-flat-vector` do mg-styles-15, MIT, só lido).
- Roteiro escolhido: "O cliente que sumiu" (`conteudo/gestao-de-conteudo/exemplos/civitasly-cliente-sumiu.md`).
- Seis quadros-chave: `quadros/C1..C6.png`, folha em `quadros/folha.png`. Código: `quadros.py`.

## Onde parou
Portão: cenas paradas, à espera do Gustavo.

## Decisões de desenho (a confirmar)
- C1 cidade com o aperto de mão na calçada; C2 a câmera no meio do mergulho pela janela; C3 a C6 dentro do escritório do corretor, com o celular grande acima dele.
- C4 sai do escritório para a sala do apartamento: fita métrica e a mesa desenhada no chão.
- Legenda: pílula escura com a frase inteira e a palavra-chave em dourado (a referência troca palavra a palavra; a regra do Tipográfico pede frase inteira).
- Mensageiro genérico, sem imitar o WhatsApp ("lida" escrito, sem tiques).

## Próximos passos
1. Aprovação das cenas.
2. Trecho de 10 s: C1 parado, mergulho de ~0,55 s sem sobra, C3 parado com piscar e vapor.
3. Só depois: `SKILL.md`.

## Riscos
- C5 usa tela de agenda **desenhada e provisória**. Falta o print real da anotação da visita e da agenda com o atrasado no topo.
- Personagem ainda rígido (busto de frente). Para animar, precisa de piscar e de cabeça que inclina.

## 18/12, 11:20: cenas v1 RECUSADAS
Gustavo: "ai-slop. Fugiu totalmente da qualidade dos vídeos modelo."
Diagnóstico (do Claude, a confirmar):
- Paleta apagada (bege, sálvia, verde). A referência vive de contraste forte: laranja vivo, azul cobalto, preto, creme.
- Cena vazia: céu grande sem nada. A referência enche o quadro de camadas e detalhe (janelas, nuvens, árvores, adereços).
- Celular com bolhas de chat e cartões como herói: é o clichê de vídeo feito por IA. A referência mostra a tela abstrata e pequena.
- Letra: serifa com marca-texto parece modelo pronto. A referência usa grotesca pesada condensada em caixa alta.
- Bonecos toscos (busto, cara feia), sem acabamento nem granulado.
- Causa de fundo: formas primitivas desenhadas à mão em SVG pelo modelo não chegam ao nível de ilustrador.

## 18/12, 12:30: lógica fixada (método novo)
- Gustavo: entender a estrutura e fixar a lógica, não clonar. `TEMPLATE.md` = obrigatórios, variáveis, regras, formato, ritmo em fração do tempo, encaixe do roteiro, checagem. `MEDIDAS.md` = números da amostra, só como exemplo.
- Sem réplica pixel a pixel: tempos medidos por diferença entre quadros (cena, tela, legenda).
- Próximo: Gustavo aprovar a lógica; depois encaixar um roteiro do Civitasly e a tela real do app.

## 18/12, 12:50: encaixe Civitasly h1 (aguarda Gustavo)
- `civitasly/chapado.tsx`: roteiro "A boa notícia da Patrícia", parte do assistente. 5 s, ritmo do TEMPLATE.
- Fora: bairro ao entardecer, prédios tinta e ardósia; só a janela-alvo é dourada. Marca escondida: a lua é o "C" do monograma (apps/web/app/icon.svg).
- Mergulho f10 a f26 (curva log), o interior já está desenhado dentro da janela, sem corte.
- Dentro: parede dourada, Patrícia manda o áudio pelo celular; tela-herói = "Novo aluguel" do app (campos reais de `option-rows.ts`: Inquilino, Imóvel, Aluguel, Endereço do boleto; botão "Cadastrar aluguel"; cores de `lib/theme.ts`), dados fictícios. Esqueleto → 4 peças → textos → anel fecha no botão → tela treme → corte escuro.
- Legenda: 5 frases curtas, palavra a palavra, palavra-chave em dourado.
- Riscos: a tela é redesenhada a partir do código do app (deedscope d5ff2c7ce), não é print. Mesa em ardósia pode parecer verde demais. Largura da legenda é estimada por letra.
- 13:00 h2 (Gustavo: layout certo, legenda rápida demais): vídeo vai a 10 s (240 quadros). Fora e mergulho mantêm a velocidade; "dentro, parado" e as peças esticam (tabela WARP). Legenda em quadros de saída: ~2 s por frase, palavra nova a cada 6 quadros.

## 18/12, 14:30: legenda sai do vídeo (h3)

- Gustavo: a legenda não faz parte do vídeo; o whisper (skill `legenda`) põe depois. O modelo só define o estilo.
- `civitasly/chapado.tsx`: removido o componente `Caption`. Duração continua 10 s (perto da fala).
- `TEMPLATE.md`: regra 9 vira "legenda fora do vídeo"; nova seção "Estilo da legenda" (`--y 0.76`, `--cor` destaque da marca).
- `viagem/TEMPLATE.md`: mesma regra, com `--y 0.47` ainda não conferido com voz.
- Próximo: com voz pronta, rodar `legenda.py` e conferir a posição na folha de quadros.
