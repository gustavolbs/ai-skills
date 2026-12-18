---
name: tipografico
description: Cria vídeos verticais 9:16 da família Tipografia e recorte, em que o texto do roteiro é a imagem principal, com recortes de objeto e sem personagem. Escolhe entre Colagem, Colagem animada e Tipográfico puro, e monta a Colagem animada. Use quando pedirem vídeo tipográfico, motion de texto, colagem animada, página de documento que vira, ou número que conta até a prova.
---

# Vídeo tipográfico (aprovado pelo Gustavo em 18/12/2026)

Esta skill guarda a **lógica visual** da família. O roteiro vem sempre da skill `gestao-de-conteudo`. Cores, fontes, objetos, assunto e números mudam a cada vídeo. Nunca entregue a amostra com outro texto.

## 1. Escolha o layout

| Layout | Quando usar | Onde está | Estado |
|---|---|---|---|
| **Colagem** | Cada ideia vira uma folha montada à mão; a folha nova cobre a anterior | `video/colagem/SKILL.md` (branch `claude/video-colagem-fa5ab7`) | lógica aprovada 18/12 |
| **Colagem animada** | O roteiro tem uma afirmação e um **número verdadeiro**; a página de documento fica e o conteúdo troca até a prova | esta skill, seção 2, e `video/colagem-animada/TEMPLATE.md` | lógica e teste aprovados 18/12 |
| **Tipográfico puro** | Letra grande e pesada em fundo chapado, um elemento fixo, narrado | `README.md` desta pasta e `buraco-na-frase/` | só as telas paradas aprovadas; o movimento não |

- Sem número verdadeiro no roteiro: não use a Colagem animada. Use a Colagem.
- Tipográfico puro em movimento ainda não tem versão aprovada. Antes de usar, mostre um trecho curto ao Gustavo.

## 2. Colagem animada, passo a passo

Leia antes: `video/colagem-animada/TEMPLATE.md` (6 obrigatórios, variáveis, 13 regras, checagem). Exemplo aprovado: `video/colagem-animada/exemplo-patricia/` (`video.tsx`, `ESCOLHAS.md`). Números da amostra: `MEDIDAS.md`, só como exemplo.

1. **Roteiro:** receba-o pronto da `gestao-de-conteudo`. Confira que traz um número verdadeiro e a frase que ele prova.
2. **Folhas:** a ordem vem do roteiro. Dê um papel a cada folha (anúncio, afirmação, ponte, prova, nome). A folha antes da prova termina em aberto (dois-pontos).
3. **Escolhas:** escreva `ESCOLHAS.md` na pasta do vídeo, com a escolha de cada variável e o motivo tirado do roteiro. Pelo menos 4 diferem de `MEDIDAS.md`.
   - Cores: só os tokens da marca ou do app (Civitasly: `deedscope/apps/mobile/lib/theme.ts`).
   - Saída: uma interferência diferente por folha (faixas, fatias, salto de quadro, sinal fora do ar, quadro chapado). Quando der, a saída faz o que o texto diz.
4. **Recortes:** objeto comum e atual, que se reconhece em 1 s. Todos com o mesmo tratamento: foto em tons de cinza, como recorte de jornal. Nada de ilustração junto de foto, nem retícula.
   - Fonte: CC0 ou domínio público (Commons com `haswbstatement:P275=Q6938433`, Cleveland Museum Open Access). Baixar só com OK do Gustavo: diga arquivo, fonte e tamanho.
   - Recorte com `video/colagem-animada/exemplo-patricia/recorta.py` (fundo liso) ou `recorta2.py` (`escuro`, `cor`, `caixa`). Registre a origem em `video/colagem-simples/recortes/LICENCAS.md`.
5. **Fontes:** Anton (voz pesada) e Instrument Serif (voz leve e moldura), SIL OFL, em `video/colagem-simples/fontes/`. Fonte nova pede OK antes de baixar.
6. **Código:** copie `exemplo-patricia/video.tsx` para a pasta de trabalho. Troque texto, tempos (`ini`), cores, recortes e o mapa de saídas (`SAIDAS`, `TIPOS`). Fontes e recortes ficam em `media/`.
7. **Confira parado:** renderize um quadro por folha e os 5 quadros de cada saída. Monte uma folha de quadros com `ffmpeg ... xstack` e olhe.
8. **Render final:** veja o `uptime` (load acima de 12, espere). Um render por vez. Renderize em PNG e codifique com ffmpeg a 24 qps.
9. **Confira o MP4:** responda a checagem do `TEMPLATE.md`. Mostre ao Gustavo e espere o veredito. Nunca diga que ficou bom antes disso.

## Raea (Windows, chamado do WSL)

```
powershell.exe -NoProfile -Command "cd C:\...\pasta; & C:\Users\gusta\.raea\bin\raea.exe render video.tsx --at 0,1,...,263 -o q/"
ffmpeg -framerate 24 -i q/frame-%05d.png -vf format=yuv420p -c:v libx264 -crf 18 -movflags +faststart video.mp4
```

- `staticFile("x")` lê de `media/x`.
- Não chame uma família de fonte de "Serif": o Raea reclama. Use um nome próprio (`Rotulo`, `Liga`).
- O Raea arredonda texto para pixel inteiro. `rotate(0.01deg)` desliga o arredondamento.
- Codifique a partir dos PNG. O encoder do Raea escurece as cores.

## Custo

264 quadros (11 s, 1080 × 1920) renderizam em cerca de 12 s, e o encode leva menos de 1 min.

## Limites

- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`). Sem crédito na tela.
- A réplica (`video/colagem-animada/replica/`) é estudo interno. Nunca publique nem copie marca, pessoa ou imagem da referência.
- Civitasly, "Não dizer" (`conteudo/gestao-de-conteudo/fichas/civitasly.md`): o assistente não salva nem cobra sozinho, nada de "grátis" perto de aluguel, nem beta, depoimento ou número de resultado. Não imite o WhatsApp.
