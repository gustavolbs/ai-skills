# Handoff: modelos com rosto (18/12/2026)

## Feito
- Rosto decidido: Marina (HeyGen) + voz Roberta; gravação do Gustavo quando os créditos HeyGen acabarem ou se o avatar não ficar bom.
- Cinco referências desmontadas (`*/REFERENCIA.md`); base comum em `README.md`.
- Tela dividida: 7 quadros parados do roteiro "O cliente que sumiu" (`tela-dividida/quadros/q1..q7.png`, `folha.png`, gerador `gera.py`).

## Onde parou
Portão: aprovação dos quadros parados da Tela dividida pelo Gustavo.

## Próximos passos
1. Ajustar os quadros pelo retorno, uma coisa por vez.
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
