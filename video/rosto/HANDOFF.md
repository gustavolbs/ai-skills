# Handoff: modelos com rosto (18/12/2026)

## Feito
- Rosto decidido: Marina (HeyGen) + voz Roberta. A gravação do Gustavo entra quando os créditos da HeyGen acabarem ou se o avatar não ficar bom.
- Os 5 modelos têm lógica e exemplo medido. Decisão do Gustavo em 18/12: fixar a **lógica** (elementos obrigatórios, variáveis, regras, formato), não clonar a aparência.
  - `<modelo>/TEMPLATE.md`: a lógica. Elementos obrigatórios, variáveis, regras de relação, formato, quando não usar, como não repetir a amostra, como conferir.
  - `<modelo>/MEDIDAS.md`: como a amostra resolveu cada variável. Exemplo, não molde.
  - Modelos: `tela-dividida/`, `explicador/`, `estudio/`, `documentario/`, `editorial/`.
- `CONCEITOS.md`: o que os 5 têm em comum (9 regras), como escolher o modelo pelo que o roteiro tem para mostrar e o passo a passo de um vídeo novo.
- Descoberta: as 5 amostras contam a mesma história (Liquid Death). O modelo é a forma, não o conteúdo.
- Réplicas (estudo interno, nunca publicar):
  - Tela dividida v3: PSNR da metade de cima 35,2 dB. Render em `C:\Users\gusta\raea-replica\rosto`.
  - Explicador v2: PSNR do painel 23,47 dB, SSIM 0,929. Render em `C:\Users\gusta\raea-replica\rosto-explicador`.
  - Estúdio, Documentário e Editorial: sem réplica, só medidas (decisão de 18/12).
  - Comparador: `tela-dividida/replica/compara.py` (variáveis `CORTE` e `REFEITOS`).

## Onde parou
- Trecho de 10 s da Tela dividida com "O cliente que sumiu" (`tela-dividida/trecho-civitasly/`): ritmo aprovado pelo Gustavo em 18/12, com voz Kokoro de teste.
- `SKILL.md` rascunhado; aguarda o OK do Gustavo.
- Os outros 4 modelos têm lógica, mas nenhum trecho nosso.

## Próximos passos
1. Gustavo aprova o `SKILL.md`.
2. Ligar a skill: `ln -s <checkout principal>/video/rosto ~/.claude_personal_home/skills/rosto` (depois do merge na main).
3. Opcional: um trecho de outro modelo para testar o SKILL.

## Pendências do Gustavo
- Openverse: clicar no link de verificação enviado ao e-mail `+openverse`. Credencial em `~/.config/openverse/registro.json`.
- Pexels: pôr a chave em `~/.config/pexels/key` (o cadastro exige formulário no site).

## Riscos
- A assinatura HeyGen foi cancelada em 12/12. Vídeo novo da Marina exige reassinar (Creator ~US$ 29/mês; uso comercial a conferir nos termos).
- O Explicador da amostra usa texto de 38 px a 1080, abaixo do piso de 40 px. O `TEMPLATE.md` corrige isso.
- Só DM Sans 600 está no repositório (`video/low-poly/exemplos/civitasly-marcos/sans600.woff2`).
- Os quadros antigos da Tela dividida (`tela-dividida/quadros/`) foram recusados em 18/12 ("AI-slop"). Não reaproveite.

## Proposta para arquivo compartilhado
Nenhuma.
