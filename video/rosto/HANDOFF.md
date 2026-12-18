# Handoff: modelos com rosto (18/12/2026)

## Feito
- Rosto decidido: Marina (HeyGen) + voz Roberta; gravação do Gustavo quando os créditos HeyGen acabarem ou se o avatar não ficar bom.
- Cinco referências desmontadas (`*/REFERENCIA.md`); base comum em `README.md`.
- Tela dividida: 7 quadros parados do roteiro "O cliente que sumiu" (`tela-dividida/quadros/q1..q7.png`, `folha.png`, gerador `gera.py`).

## Onde parou
Quadros da Tela dividida **recusados** em 18/12: "AI-slop. Fugiu totalmente da qualidade apresentada nos vídeos modelo".

Leitura da diferença (minha, a confirmar com o Gustavo):
- Na referência a prova ocupa a metade de cima inteira, sangrando até a borda, e é foto ou vídeo real. Aqui são cartões pequenos num campo escuro vazio (sinal já recusado no Civitasly: "objetos pequenos num campo vazio").
- Fundo escuro com brilho verde: cara de "modo escuro premium".
- Conversa, planta e agenda desenhadas com o mesmo cartão: parece modelo pronto, não prova.
- Caixa preta atrás de toda frase pesa sobre a Marina.

## Próximos passos
1. Refazer só a metade de cima com prova real em tela cheia (fonte das imagens a decidir com o Gustavo) e mostrar 1 quadro antes dos 7.
2. Com os quadros aprovados, trecho de 10 s (Raea), com a fala da Marina já gravada ou sem som.
3. Com o trecho aprovado, rascunhar `video/rosto/SKILL.md`.

## Arquivos
- Rosto provisório: cena bruta `marina-cliente-parado/marina-raw-leve.mp4` do bucket `civitasly-media` (público). Quadros em 4, 9, 14, 22 e 33 s, gerados no scratchpad (fora do git). Para refazer: baixar a cena, extrair `m4.jpg ...` com ffmpeg e rodar `python3 gera.py <pasta>`.
- Fontes: `video/low-poly/exemplos/civitasly-marcos/sans600.woff2` e `serif.woff2` (DM Sans 600 e DM Serif Display).

## Riscos
- A assinatura HeyGen foi cancelada em 12/12. Vídeo novo da Marina exige reassinar (Creator ~US$ 29/mês, 600 créditos; uso comercial do Creator a conferir nos termos).
- A Agenda do app foi desenhada a partir do código (`AgendaScreen.tsx`: "Atrasado há N dias", "Follow-up · Lead · etapa"). No vídeo, trocar pela captura real.
- Só DM Sans 600 está no repositório; o layout antigo da Marina usava peso 800.
- Proposta para arquivo compartilhado: nenhuma por enquanto.

## Atualização 18/12: método réplica (Tela dividida)

- Método mudou: primeiro replicar o template pixel a pixel, depois destrinchar, depois trocar conteúdo.
- Feito: `tela-dividida/replica/` com `le.py`, `compara.py` (PSNR e SSIM por quadro e região), `replica.tsx` (Raea) e `medidas.md`.
- Réplica v3: PSNR de cima 35,2 dB; painéis refeitos 23,6 dB; trechos copiados do template 41,1 dB (teto do recodificar). Números em `tela-dividida/replica/metricas/`.
- Render: `C:\Users\gusta\raea-replica\rosto` (template em `media/`, saídas em `out/`). Estudo interno, nunca publicar.
- Fotos de conteúdo: Openverse CC0 ou Pexels. App Openverse registrado; credencial em `~/.config/openverse/registro.json`; falta o Gustavo clicar no link de verificação. Pexels: falta a chave em `~/.config/pexels/key`.
- Feito depois: `tela-dividida/TEMPLATE.md` (camadas, paleta, fontes, curvas, linha do tempo, regras e parâmetros). Gustavo escolheu seguir sem afinar mais o painel.
- Próximo: trocar conteúdo (roteiro Civitasly + fotos Openverse CC0/Pexels) no template.
