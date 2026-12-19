# Som dos vídeos

**Regra (Gustavo, 18/12/2026): todo vídeo da fábrica leva só a narração. Sem música e sem efeitos sonoros.**

Por que:
- Duas rodadas de efeitos sonoros (biblioteca genérica, depois busca por momento no Freesound CC0) foram reprovadas: os sons não casavam com os momentos.
- Duas rodadas de música de fundo da Pixabay (12 faixas genéricas, depois 21 faixas escolhidas pelo clima de cada modelo) também foram reprovadas.
- No Instagram, vídeos nestes estilos (tipográfico, colagem, ilustração plana, 3D, rosto) usam música só quando não têm narração. Os nossos têm narração.
- A postagem sai pelo Postiz, então a música do próprio Instagram não entra.

Não acrescente música nem efeito por conta própria. Só volte ao assunto se o Gustavo pedir.

## Voz (narração)
A voz sai de `video/voz/` (veja `video/voz/README.md`). Não gere voz à mão nem pelo site.
- Comando: `video/voz/voz.py <roteiro.md> <saida> --perfil <projeto>`. Devolve `voz.mp3` (-16 LUFS), `palavras.json` e `relatorio.json`.
- Modelo: sempre o do perfil (`eleven_flash_v2_5`). Antes de gerar, procure a frase pronta em `video/voz/BANCO.md`.
- Voz Will (`CstacWqMhJQlnfLPxRG4`), estabilidade 0.5, similaridade 0.75, estilo 0, sem velocidade, texto puro. A API soou igual ao site no teste cego de 18/12/2026.
- A animação se adapta à fala. A fala nunca muda para caber na animação.
- Teste gasta pouco: use trecho curto (até ~200 caracteres). Volume grande só em produção.

## Histórico: ferramentas de efeitos (não usar agora)

Guardado só como registro, caso o Gustavo peça efeitos um dia.

O Claude errou o som duas vezes por não usar as ferramentas abaixo, que vieram de um Reel que o Gustavo mandou ([artem.novitckii](https://www.instagram.com/reel/Dg5miA1BVhn/)). **Siga esta ordem.** Nada aqui foi instalado nem testado ainda; os comandos são dos manuais oficiais, lidos em 17/12/2026.

### O que deu errado

1. Som sintetizado por código: soou a brinquedo.
2. Efeitos prontos escolhidos só por medida (volume, duração, frequência), sem ninguém nem nada ouvir.

### As três ferramentas

### 1. Openverse: achar o som
- Site: https://openverse.org/audio · Código: https://github.com/WordPress/openverse · API: https://api.openverse.org/v1/
- Sons livres, com filtro de licença. Exemplo no site: `https://openverse.org/search/audio?q=gravel+impact&license=cc0`. A API recusou a minha chamada de teste; veja a documentação dela antes de automatizar.
- Use **CC0** sempre que der. Guarde nome, autor, link e licença de cada som usado.

### 2. Earshot: ouvir e escolher
- https://github.com/Leonxlnx/earshot (MIT) · sons no navegador: https://leonxlnx.github.io/earshot-site/
- Roda no processador do PC, sem placa de vídeo. Python 3.10 ou mais novo.
- O pacote `earshot` do PyPI é **outro projeto**. Instale sempre pelo GitHub.

```
pip install "earshot[listen,mcp] @ git+https://github.com/Leonxlnx/earshot"
claude mcp add earshot --scope user -e EARSHOT_THREADS=3 -- earshot mcp
npx skills add Leonxlnx/earshot
```

| Comando | Para quê |
|---|---|
| `earshot rank "pedra caindo em buraco fundo" pasta/` | ordena os candidatos pelo que combina (descreva em inglês) |
| `earshot match som.wav "..."` | diz se o som é mesmo aquilo |
| `earshot realness som.wav` | aponta se é gravação ou síntese |
| `earshot find longo.wav "..."` | acha o melhor trecho dentro de um áudio longo |
| `earshot timeline final.mp4 --video final.mp4` | confere se cada som cai no quadro certo |
| `earshot critique final.mp4 --video final.mp4` | aponta o que corrigir, com o tempo |

O próprio autor avisa: o modelo não prevê se uma pessoa vai gostar do som. Ele elimina o que está errado; **quem aprova é o Gustavo**.

### 3. Real SFX: encaixar no quadro certo
- https://github.com/Clipwing/skills, pasta `skills/real-sfx` (scripts MIT) · página: https://clipwing.pro/skills/real-sfx/
- Só som gravado, posto no quadro exato, e abaixa os efeitos quando há voz. Devolve o MP4 e a trilha de efeitos separada.
- Precisa de Python 3.9+ e FFmpeg (`winget install Gyan.FFmpeg`). Instale copiando a pasta para `%USERPROFILE%\.claude\skills\real-sfx`.

```
python scripts/setup.py init --library main="D:/Sons/SFX" --index
python scripts/listen.py install --yes
python scripts/listen.py tag-index
python scripts/setup.py check
python scripts/mix.py work/cues.json --out result/film_sfx.mp4 --voice-safe --plan
```

Ele **não traz biblioteca de sons**. Monte uma com Openverse (CC0), [Freesound com filtro CC0](https://freesound.org), [Sonniss GDC](https://sonniss.com/gameaudiogdc) (gravações profissionais, uso comercial sem crédito; vários GB), [Mixkit](https://mixkit.co/free-sound-effects/) e [Pixabay](https://pixabay.com/sound-effects/). Leia a licença de cada uma antes de publicar.

### Passo a passo em cada vídeo

1. **Voz primeiro.** Ela define os tempos da animação.
2. Liste os momentos que pedem som. Poucos: o que bate, cai ou passa.
3. Busque de 5 a 10 candidatos por momento no Openverse ou na biblioteca.
4. Ordene com `earshot rank`, descarte os sintetizados com `earshot realness`.
5. Encaixe com o Real SFX, protegendo a voz (`--voice-safe`).
6. Confira com `earshot timeline` e `earshot critique`.
7. **Mostre ao Gustavo 2 ou 3 opções dos sons principais antes de fechar o vídeo.** Nunca diga que o som está bom sem ele ouvir.
