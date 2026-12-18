# Colagem simples (31) e Colagem animada (32): handoff

18/12/2026. Branch `claude/video-tipografia-f8beeb`.

## Método novo (18/12, Gustavo)

Primeiro réplica pixel a pixel do template, depois desmontar, só então trocar o conteúdo. Cenas paradas e trecho de 10 s ficaram parados.

- Réplica do 31 no Raea: `replica/` (código, scripts, métricas). v15: 34,28 dB PSNR, 0,974 SSIM na média dos 120 quadros. Piores: arquivo 101 (25,9 dB) e 114–120 (~28 dB). Evolução em `replica/progresso.txt`.
- Montagem desmontada: `TEMPLATE.md` (camadas, paleta, fontes, curvas, linha do tempo, parâmetros).
- Pasta de estudo fora do git: `C:\Users\gusta\raea-teste\colagem\` (recortes da referência e Consolas; nunca no repo).
- Próximo: réplica do 32 (`colagem-animada.mp4`) pelo mesmo loop; depois encaixar o roteiro do Civitasly no template do 31.

## Antes do método novo

## Feito

1. Referência desmontada quadro a quadro: `REFERENCIA.md` aqui e em `../colagem-animada/`. Vídeos da BrandsDecoded baixados com OK do Gustavo, só no scratchpad, fora do git.
2. Fontes (OFL) em `fontes/`: Anton e Instrument Serif. Recortes CC0 e domínio público em `recortes/`, com `recortes/LICENCAS.md`. Baixados com OK do Gustavo.
3. Sistema visual em `colagem.py` (HTML + Chrome headless, só biblioteca padrão). Tira o fundo das fotos no próprio Chrome.
4. Roteiro: "A boa notícia da Patrícia" (`conteudo/gestao-de-conteudo/exemplos/civitasly-boa-noticia.md`). Casa com colagem: notícia contada para várias pessoas.
5. Cenas paradas: `cenas/folha.png` (6 telas) e `../colagem-animada/cenas/folha.png` (4 quadros do movimento). Paleta do Civitasly: terracota, creme, verde.

## Onde parou

Esperando o Gustavo aprovar ou recusar as cenas. Nada foi aprovado ainda.

## Próximos passos

1. Ajustar as cenas pelo que o Gustavo disser, uma coisa por vez.
2. Com as cenas aprovadas: trecho de 10 s (cenas 1 e 2) no Raea, sem som, com um take de voz já existente ou mudo.
3. Rascunho de `video/tipografico/SKILL.md` (passo 4 do pedido), só depois do trecho de 10 s.

## Arquivos

- `REFERENCIA.md`, `colagem.py`, `cenas.py`, `cenas/`, `fontes/`, `recortes/`
- `../colagem-animada/REFERENCIA.md`, `../colagem-animada/cenas.py`, `../colagem-animada/cenas/`

## Riscos e dúvidas para o Gustavo

- A palavra entra letra a letra (6 a 8 quadros). A regra do Tipográfico diz frase inteira em ~10 quadros. Decidir no trecho de 10 s.
- Os bustos representam o proprietário, a sócia e o marido. Pode soar frio ou estranho para corretor.
- O recorte da busto-mulher ainda tem um pouco de fundo. O corte é automático por cor; foto com fundo liso corta melhor.
- A cena 5 ("aprendeu a ouvir") não tem recorte. A tela do app que mostra áudio virando rascunho não existe no repo.
- Outra sessão teve quadros recusados como "ai-slop" por cartão pequeno em fundo chapado e adereços falsos. Aqui o texto é grande e as fotos são reais, mas o contador do modelo animado é parecido com o que foi recusado.
- Fontes e recortes estão em `colagem-simples/`; a animada usa os mesmos.

## Para quem cuida de arquivos compartilhados

- `referencias/modelos-de-video.md`: anotar que a fonte do 31 é `motion2/colagem.mp4` e a do 32 é `motion2/colagem-animada.mp4`.
