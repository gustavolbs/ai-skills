# voz

`python video/voz/voz.py <roteiro.md> <saida> --perfil civitasly`

Gera o roteiro inteiro com ElevenLabs, ate 3 versoes (sementes 1, 2, 3), e para na primeira que passa nos portoes (texto, alinhamento, pico). Cache em `video/voz/cache` (rodar de novo nao paga de novo).

Saida em `<saida>`: `voz.mp3` (-16 LUFS), `palavras.json` (palavra, inicio, fim), `relatorio.json` (por versao: semente, cache, motivo, versao escolhida, caracteres gastos). Codigo 0 se uma versao passou; 2 se nenhuma passou (so `relatorio.json`, sem `voz.mp3`).

Perfis: `video/voz/perfis/<nome>.json` (voz, modelo, ajustes, pronuncias), sobrepostos as regras de `perfis/padrao.json`. Limites dos portoes: `video/voz/limites.json`. A chave da API vem de `video/som/voz_elevenlabs.py` e nunca e impressa.
