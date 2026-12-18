# Colagem (modelo 23): handoff

18/12/2026. Branch `claude/video-colagem-fa5ab7`. Método novo (Gustavo, 18/12): réplica pixel a pixel do template antes de qualquer conteúdo.

## Feito

- Loop de réplica em `replica/`: `roda.sh` renderiza `rep.html` no Raea, codifica igual ao template (x264 crf 26, 288×512, 24 fps) e compara quadro a quadro com `compara.py`.
- Métrica por quadro: `replica/metricas.csv` (codificado) e `replica/metricas-png.csv` (PNG cru). Colunas: PSNR, SSIM, diferença média, pior bloco 16 px.
- Lado a lado interno (template | réplica | diferença ×4): `replica/lado-a-lado.mp4` e `replica/lado-a-lado.png`. Fora do git. Nunca publicar.
- Curvas medidas do template: entrada e saída das cenas, letra por letra, carimbo, "conheça", tarja, busto, NORTE (`letras.json`, `cena_c.json`, `gera_curvas.py`).

## Números atuais (réplica codificada vs template)

| Trecho | PSNR | SSIM |
|---|---|---|
| Média 0–119 | 29.82 dB | 0.964 |
| A 0–7 | 25.54 | 0.939 |
| B vazio 8–12 | 41.48 | 0.998 |
| B letras 13–71 | 30.58 | 0.972 |
| Carimbo 72–95 | 27.82 | 0.955 |
| Saída B 96–101 | 30.32 | 0.965 |
| C 102–119 | 28.52 | 0.953 |

Não está igual. O piso do próprio codec é ~41–48 dB (trecho B vazio).

## Onde parou

Réplica parada em 29,8 dB (Gustavo 18/12: entender a estrutura e extrair conceitos, não clonar). `TEMPLATE.md` = a lógica do layout (elementos obrigatórios, variáveis, regras de relação, formato, checagem). `MEDIDAS.md` = como a amostra fez, só exemplo. 23 e 31 viraram um modelo só. O roteiro vem da skill `gestao-de-conteudo`.

## Próximos passos

1. Feito 18/12: `SKILL.md` testada num roteiro novo ("O saco do pão", Urbanify, 41,5 s) por um agente sem contexto. Gustavo: "passa". As falhas achadas estão em `saco-do-pao/FALHAS-DA-SKILL.md`; as principais já entraram no `SKILL.md` (commit d2db7a3).
2. Na integração: ligar a skill em `~/.claude_personal_home/skills` como as outras de vídeo (só quem cuida da `main`).
3. Falhas menores ainda abertas (pontos B e alguns M de `FALHAS-DA-SKILL.md`): critério de aprovação das 6 perguntas, curvas de peças novas (rasgo, círculo à mão), recorte compartilhado entre pastas.
4. Réplica: parada de propósito.

## Como rodar

```
cd video/colagem/replica
python3 extrai.py <ref.npy>     # assets/ (placas, disco, busto) a partir do template
python3 mede_cena.py <ref.npy>  # assets/marcas.png
./roda.sh <ref.npy>             # render + métricas + lado a lado
```

`ref.npy` = quadros do template (120×512×288×3). Hoje fica no scratchpad da sessão; refaça com ffmpeg a partir de `colagem.mp4`.

## Aprendido

- A espessura do traço NÃO é o problema: a área de tinta da réplica bate com o template (−0,4 a +0,07 px por lado).
- O erro do texto é posição sub-pixel. O Raea arredonda texto para pixel inteiro (no `top` e no `transform`). `rotate(0.01deg)` no `transform` da letra desliga o arredondamento.
- Medida: `replica/subpixel.py` acha o melhor deslocamento sub-pixel de cada letra por FFT; `replica/peso.py` mede a espessura do traço.

## Riscos

- `assets/`, `quadros/` e `lado-a-lado*` vêm do template: fora do git de propósito. Só estudo interno.
- Raea (Blitz) quebra ao mover nó ("invalid SlotMap key"), não aceita `<img>` criado por JS nem `insertAdjacentHTML` em SVG. Mantenha o esqueleto estático em `rep.html`.
- `ajustes.json` recalibrado de um render errado piora o trecho B (IMAGEM5 tem que ser −1).

## Propostas para arquivos compartilhados (não editados)

- `referencias/modelos-de-video.md`: juntar as linhas 23 **Colagem** e 31 **Colagem simples** num modelo só, **Colagem** (mesma amostra `colagem.mp4`).
- Skill `gestao-de-conteudo`, `formatos/motion-de-texto.md` e `formatos/animacao-narrada.md`: trocar "Colagem simples" e "Colagem" por um só nome, **Colagem**.
- `video/colagem-simples/` (branch `claude/video-tipografia-f8beeb`): a réplica TSX de lá (34,3 dB) é a melhor base de código; ao integrar, mover para `video/colagem/` e apagar a pasta duplicada.

- `referencias/modelos-de-video.md`: trocar "vox-explainer (Apache 2.0)" por "per-simmons/vox-explainer-skill (MIT)"; o de Apache não foi achado.
