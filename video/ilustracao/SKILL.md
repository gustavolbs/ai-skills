---
name: ilustracao
description: Cria vídeos verticais 9:16 da família Ilustração plana (vetor chapado, sem foto). Escolhe entre Viagem (o herói parado, o mundo passa e uma barra conta até a chegada) e Chapado (a câmera mergulha numa janela e a tela real do produto se enche), e monta o vídeo no Raea. Use quando pedirem ilustração plana, vetor chapado, vídeo de jornada, mergulho na janela ou tela do app montada por peças.
---

# Vídeo em ilustração plana

Esta skill guarda a **lógica visual** da família. O roteiro vem sempre da skill `gestao-de-conteudo`. Lugar, pessoa, veículo, tela e cores mudam a cada vídeo. Nunca entregue a amostra com outro texto.

## 1. Escolha o layout

| Layout | Quando usar | Onde está |
|---|---|---|
| **Viagem** | O roteiro é uma jornada de A a B ("do anúncio ao contrato"). Tem uma promessa e um resultado que vira destino. | `video/viagem/` |
| **Chapado** | O roteiro mostra o produto fazendo uma tarefa ("o assistente monta o rascunho"). Há uma tela real do app para encher. | `video/chapado/` |

- Sem tela do produto para mostrar: use a Viagem.
- Sem jornada nem resultado claro: use o Chapado.
- Os dois foram aprovados pelo Gustavo em 18/12/2026, com o roteiro Civitasly "A boa notícia da Patrícia".

Leia antes de montar, na pasta do layout:
- `TEMPLATE.md`: elementos obrigatórios, variáveis, regras, formato, ritmo e checagem. É a fonte da lógica.
- `civitasly/`: o exemplo aprovado (`viagem.tsx` ou `chapado.tsx`). Copie a estrutura, não o conteúdo.
- `MEDIDAS.md` e `REFERENCIA.md`: números da amostra, só como proporção.

## 2. Passo a passo

1. **Roteiro:** receba-o pronto. Marque o gancho, o que o produto faz e o resultado. Encaixe cada parte pela tabela "Como o roteiro encaixa" do `TEMPLATE.md`.
2. **Variáveis:** escolha cada variável da tabela do `TEMPLATE.md` e escreva as escolhas num comentário no topo do `.tsx`.
   - Cores: só os tokens da marca. Civitasly: forest `#1F3A2E`, slate `#425D54`, sage `#DDEAE2`, paper `#F7F4ED`, cream `#F3F1EA`, gold `#C6A77B`, ink `#1D2623`, night `#101312`.
   - Fonte: a da marca (Civitasly: DM Sans; o arquivo `sans600.woff2` está em `video/low-poly/exemplos/civitasly-marcos/`). Fonte nova pede OK antes de baixar.
3. **Tela do app (Chapado):** redesenhe a tela atual do produto a partir do código do app, com dados fictícios. Leia o código só para consulta, sem editar (Civitasly: repo `~/WORK/deedscope`, tela `apps/mobile/app/rentals/new.tsx`, campos em `apps/mobile/components/rentals/form/option-rows.ts`, tema em `apps/mobile/lib/theme.ts`). Nada de bolhas de chat genéricas.
4. **Código:** copie a pasta `civitasly/` do layout para uma pasta nova (`<layout>/<projeto>/`). Ela traz o `.tsx`, `roda.sh`, `gera-fontes.py`, `package.json` e `.gitignore`. Troque textos, cores, adereços e tempos.
5. **Duração:** a amostra tem 5 s. Para seguir a fala, estique só as partes que o `TEMPLATE.md` permite. No Chapado, o mapa `WARP` faz isso: fora e mergulho mantêm a velocidade, "dentro, parado" e as peças esticam.
6. **Render:** `./roda.sh <tag>` na pasta do vídeo. O script espera o load cair abaixo de 12, gera as fontes, renderiza os PNG no Raea e codifica `saida/<tag>.mp4`. Um render por vez.
7. **Confira:** monte uma folha com 1 quadro por segundo e responda a checagem do `TEMPLATE.md`:
   ```bash
   ffmpeg -v error -y -i saida/<tag>.mp4 -vf "select='not(mod(n\,24))',scale=180:-1,tile=5x2" -frames:v 1 review/<tag>-folha.png
   ```
8. **Mostre ao Gustavo** e espere o veredito. Nunca diga que ficou bom antes disso. A cada versão: nova tag (`c1`, `c2`...), commit, `pm.sh log change` e nota no `HANDOFF.md` do layout.

## 3. Legenda

A legenda **não vai no vídeo**. Depois que o vídeo tem voz, a skill `video/legenda` (whisper) põe a legenda. O layout só define o estilo:

| Layout | Comando |
|---|---|
| Chapado | `legenda.py entrada.mp4 saida.mp4 --texto fala.txt --estilo pilula --y 0.76 --cor <destaque>` (logo abaixo da mesa) |
| Viagem | `legenda.py ... --estilo pilula --y 0.47 --cor <destaque>` (céu, entre o título e o sol) |

Na Viagem, o título e o carimbo são desenho, não legenda: eles ficam no vídeo.

## 4. Raea (Windows, chamado do WSL)

- Espaço de desenho 288 × 512 num `<svg viewBox="0 0 288 512">` de 1080 × 1920, a 24 qps.
- Fontes entram como data URL (`fontes.gen.ts`, gerado por `gera-fontes.py`). Caminho de arquivo num caminho UNC do WSL quebra.
- Codifique a partir dos PNG com ffmpeg (bt709, crf 14). O encoder do Raea escurece as cores.

## 5. Regras aprendidas

- **Título palavra por palavra sem medir a fonte:** use `tspan` com `dy` relativo. Cada palavra sobe de trás de uma linha invisível.
- **Letra mais pesada:** só existe DM Sans 600 no repo. Um contorno da mesma cor (`stroke` ≈ 4,5% do tamanho) engrossa o traço.
- **Herói da Viagem de frente para onde vai:** o carro anda para a direita, com o capô à direita. O Gustavo achou o carro "ao contrário" no c1.
- **Cor dominante:** o verde da marca em faixas grandes deixou o vídeo "muito verde". Use o tom forte em faixas finas e deixe o claro dominar.
- **Mergulho sem corte (Chapado):** desenhe o interior dentro da janela-alvo, com `clipPath`, e cresça a câmera até a janela encher a tela. Depois troque para o interior desenhado direto.
- **Peças da tela:** cada peça entra girada e assenta com `outBack`. O texto aparece depois, quando todas já entraram.

## 6. Custo

10 s (240 quadros, 1080 × 1920) renderizam e codificam em cerca de 1 min.

## 7. Limites

- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`). Sem crédito na tela.
- A réplica e os quadros da referência (`viagem/replica/`, `<layout>/quadros/`) são estudo interno. Nunca publique nem copie marca, pessoa ou imagem da referência.
- A tela do Chapado é redesenho do código, não print. Se o app mudar, confira a tela de novo.
- Civitasly: o aluguel é plano pago, nunca diga "grátis". Sem vermelho, rosa ou terracota.
