---
name: rosto
description: Cria vídeos verticais 9:16 com uma pessoa falando para a câmera. Escolhe entre 5 modelos (Tela dividida, Explicador, Estúdio, Documentário e Editorial) pelo que o roteiro tem para mostrar, e monta o vídeo no Raea com fotos CC0. Use quando pedirem vídeo com rosto, avatar ou apresentador, tela dividida com prova, explicador com interface, palavra gigante na cabeça, documentário narrado ou vídeo com cara de revista.
---

# Vídeo com rosto

Regras comuns (roteiro, aprovação, uptime, som, voz): `video/COMUM.md`.

Esta skill guarda a **lógica** da família. O roteiro vem sempre da skill `gestao-de-conteudo`. Pessoa, provas, cores, fontes e ritmo mudam a cada vídeo. Nunca entregue uma amostra com outro texto.

## 1. Escolha o modelo

Leia `CONCEITOS.md`. Ele traz a tabela de escolha e as 9 regras que valem para todos os modelos. Em resumo:

| O roteiro tem... | Modelo | Pasta |
|---|---|---|
| Uma coisa concreta para provar (produto, lugar, número, tela) | Tela dividida | `tela-dividida/` |
| Um passo a passo, uma lista | Explicador | `explicador/` |
| Só a fala, sem imagem própria | Estúdio | `estudio/` |
| Um caso apurado, com material de verdade | Documentário | `documentario/` |
| Uma análise com lições, apoio e um lugar próprio | Editorial | `editorial/` |

O Estúdio é o modelo de reserva: ele só precisa da pessoa e da fala.

Leia antes de montar, na pasta do modelo:
- `TEMPLATE.md`: elementos obrigatórios, variáveis, regras de relação, formato, quando não usar e como conferir. É a fonte da lógica.
- `MEDIDAS.md`: como a amostra resolveu cada variável. É exemplo, não molde.
- Tela dividida: `trecho-civitasly/` é o exemplo aprovado (ritmo aprovado pelo Gustavo em 18/12/2026). Copie a estrutura, não o conteúdo.

## 2. Passo a passo

1. **Roteiro:** receba-o pronto. Marque, frase por frase, a coisa que cada frase nomeia. É ela que vai para a tela.
2. **Variáveis:** escolha cada variável da tabela do `TEMPLATE.md` e escreva a escolha e o motivo num `ESCOLHAS.md` na pasta do vídeo. Mude pelo menos 4 variáveis em relação à amostra. As 4 mudanças vêm do roteiro e da marca (cor, fonte, provas, assunto); a estrutura e o ritmo seguem o TEMPLATE.
   - Cores e fonte: só da marca do projeto. Civitasly: tokens do app em `~/WORK/deedscope/apps/mobile/lib/theme.ts` (leia, não edite) e DM Sans (`loadFont("DM Sans")` no Raea).
3. **Rosto:** Civitasly usa a Marina (HeyGen) com a voz Roberta. Sem take novo, a cena bruta `marina-cliente-parado/marina-raw-leve.mp4` (bucket `civitasly-media`) serve só de ilustração: ela fala outro texto. Recorte com ffmpeg, sem som.
4. **Provas (fotos):** só CC0 ou domínio público.
   - Openverse (`api.openverse.org`, `license=cc0`), com a credencial em `~/.config/openverse/registro.json`. Nunca imprima a credencial.
   - Se o Openverse estiver no limite: Wikimedia Commons, filtrando com `haswbstatement:P275=Q6938433` (CC0). Mande poucas buscas, com pausa entre elas.
   - Pexels, se existir a chave em `~/.config/pexels/key`.
   - Veja cada foto antes de usar. Prova é a coisa nomeada, não ilustração de conceito. Anote origem e licença num `LICENCAS.md`.
   - Dado (dia, número, nome) vira painel na cor da marca, não foto.
5. **Voz:**
   - Fala gravada (HeyGen ou gravação do Gustavo): tire o tempo de cada palavra com `video/transcricao` (Whisper; os inícios saem 0,1 a 0,4 s adiantados).
   - Sem fala gravada: gere uma voz de teste com a Kokoro (`tela-dividida/trecho-civitasly/voz.py`, voz `pf_dora`). Ela grava `voz.wav` e `tempos.json`. Instalação (só com OK): `tela-dividida/trecho-civitasly/README.md`. A Kokoro serve para conferir o ritmo, não para publicar sem OK.
   - Nunca gere voz paga nem gaste crédito sem OK do Gustavo.
6. **Cena:** um `.tsx` do Raea, 1080 × 1920, 30 qps. Cada prova entra até 4 quadros antes da palavra que a nomeia, pelo `tempos.json`. A legenda fica na cena, presa aos mesmos tempos.
7. **Render:** veja `/proc/loadavg` antes (acima de 12, espere). Um render por vez:
   ```bash
   /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -Command "cd C:\Users\gusta\raea-replica\<pasta>; & C:\Users\gusta\.raea\bin\raea.exe render cena.tsx -o out\<tag>.mp4 --quality master"
   ```
   As fotos e o vídeo do rosto ficam em `media\` da pasta do Windows e entram com `staticFile("nome")`. O `raea check` precisa passar: nada nos 220 px de cima nem no quarto de baixo.
8. **Voz no vídeo:** misture com `apad` e `-t`, nunca `-shortest`:
   ```bash
   ffmpeg -y -i out/<tag>.mp4 -i voz.wav -filter_complex "[1:a]apad[a]" -map 0:v -map "[a]" -c:v libx264 -crf 22 -pix_fmt yuv420p -c:a aac -b:a 160k -t <duracao> <saida>.mp4
   ```
9. **Confira:** folha de quadros e a checagem "Como conferir" do `TEMPLATE.md`:
   ```bash
   ffmpeg -v error -y -i <saida>.mp4 -vf "select='not(mod(n\,30))',scale=216:-1,tile=5x2" -frames:v 1 folha.png
   ```
10. **Mostre ao Gustavo** (veredito: `video/COMUM.md`). Arquivo acima de 30 MB não chega ao celular: mande uma cópia com `crf 22`. A cada versão: nova tag, commit, `pm.sh log change` e nota no `HANDOFF.md`.

## 3. Regras aprendidas

- **Ritmo só se julga com voz.** Sem som, 7 provas em 10 s pareceram "muita coisa muito rápido". Com a voz, o Gustavo aprovou o mesmo ritmo.
- **Prova fraca aumenta a pressa.** Mão, chave e celular ilustram palavras, não fatos. Prefira menos provas e mais fortes.
- **Lógica, não clone.** O Gustavo pediu a lógica de cada modelo, não a aparência da amostra. As 5 amostras contam a mesma história em 5 formas.
- **Fundo claro e caixa leve.** Caixa preta atrás de toda frase pesa sobre o rosto (quadros recusados em 18/12).
- **Abertura pelo roteiro.** Se o roteiro abre com uma cena, e não com um dado, o dado entra quando é dito. Não reordene roteiro aprovado.

## 4. Custo

10 s (300 quadros, 1080 × 1920) renderizam no Raea em cerca de 20 s. A Kokoro gera 10 s de fala em menos de 1 min na CPU.

## 5. Limites

- Som: só a narração, sem música nem efeito sonoro.
- As réplicas (`*/replica/`) e os quadros das amostras são estudo interno. Nunca publique nem copie marca, pessoa ou imagem das amostras.
- Não use HyperFrames, Remotion nem `feitangyuan/onetake`.
- Baixar, instalar, publicar ou gastar: só com OK do Gustavo (diga arquivo, fonte e tamanho).
- Só a Tela dividida tem trecho aprovado. Os outros 4 modelos têm lógica, mas nenhum vídeo nosso ainda.
