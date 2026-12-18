# Colagem animada (32): handoff

18/12/2026. Branch `claude/video-tipografia-f8beeb`. Método novo (Gustavo, 18/12): réplica do template antes de qualquer conteúdo. Depois, também do Gustavo: entender a estrutura e extrair conceitos, não clonar.

## Feito

- Réplica no Raea em `replica/` (v1 a v5). Média v5: 28,85 dB PSNR, 0,948 SSIM. Não está igual.
- Transição medida: glitch por fatias horizontais (desfoque, brilho x1,036, um quadro repetido).
- `TEMPLATE.md`: a lógica (papéis das folhas, obrigatórios, variáveis, regras, formato, checagem). Variante da Colagem unificada.
- `MEDIDAS.md`: números da amostra, só como exemplo.

## Onde parou

Gustavo aprovou a lógica (18/12, "É isso") com o vídeo de teste da Patrícia (`exemplo-patricia/`, 11 s, mp4 fora do git em `C:\Users\gusta\raea-teste\patricia32\patricia-v1.mp4`).


Réplica parada em v5 de propósito. Esperando o Gustavo ler o `TEMPLATE.md`.

## Próximos passos

1. Gustavo lê os dois TEMPLATE.md (31 e 32).
2. Encaixar o roteiro do Civitasly no modelo 31 ou 32. O 32 pede um número verdadeiro do roteiro aprovado.
3. A sessão de colagem pode juntar esta variante ao `video/colagem/TEMPLATE.md`. O 31 já aponta para lá.

## Riscos

- `replica.tsx` ainda tem o texto e a marca da referência. É só estudo: nunca use no vídeo final.
- Recortes e `consola.ttf` ficam fora do git (ver `replica/README.md`).
- Para mais dB: `rotate(0.01deg)` na letra desliga o arredondamento de texto do Raea (achado da outra sessão, não testado aqui).
