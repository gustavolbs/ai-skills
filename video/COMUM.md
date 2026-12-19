# Regras comuns dos vídeos

Valem para toda skill de `video/`. Cada skill cita este arquivo em uma linha.

- O roteiro vem sempre de `conteudo/gestao-de-conteudo`. Nunca entregue a amostra com outro texto.
- Mostre ao Gustavo e espere o veredito. Nunca diga que ficou bom antes disso.
- Antes de renderizar, veja o `uptime`. Com load acima de 12, espere. Um render por vez.
- Som: só a narração, sem música nem efeito sonoro (`video/som/README.md`).
- Voz: sempre `python3 video/voz/voz.py <roteiro.md> <saida> --perfil <marca>` (modelo `eleven_flash_v2_5`). Antes de gerar, procure a frase em `video/voz/BANCO.md`. Gerar voz gasta crédito: só com OK.
- Réplicas e quadros de referência (`*/replica/`) são estudo interno: nunca publique nem copie marca, pessoa ou imagem.
- Baixar, instalar, publicar ou gastar: só com OK do Gustavo. Diga o que é, a fonte e o tamanho.
- Notas do Raea (Windows, chamado do WSL): `video/raea.md`.
