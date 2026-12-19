# voz

`python video/voz/voz.py <roteiro.md> <saida> --perfil civitasly`

Gera o roteiro inteiro com ElevenLabs, ate 3 versoes (sementes 1, 2, 3), e para na primeira que passa nos portoes (texto, alinhamento, pico). Cache em `~/WORK/_ferramentas/voz-cache` (env `VOZ_CACHE_DIR` troca), compartilhado entre worktrees; rodar de novo nao paga de novo.

Saida em `<saida>`: `voz.mp3` (-16 LUFS), `palavras.json` (palavra, inicio, fim), `versoes/vN.mp3` (cada take, tambem os reprovados) e `relatorio.json` (por versao: caminho do take, semente, cache, motivo, versao escolhida, caracteres gastos). Saidas antigas sao apagadas no inicio. Codigo 0 se uma versao passou; 2 se nenhuma passou; 1 se uma versao deu erro (relatorio com o erro). Nos dois ultimos nao ha `voz.mp3`.

Perfis: `video/voz/perfis/<nome>.json` (voz, modelo, ajustes, pronuncias), sobrepostos as regras de `perfis/padrao.json`. Limites dos portoes: `video/voz/limites.json`. A chave da API vem de `video/som/voz_elevenlabs.py` e nunca e impressa.
Modelo padrão: `eleven_flash_v2_5`, que custa 0,5 crédito por caractere (metade do `eleven_v4`). Em 19/12/2026 o Gustavo ouviu v4, Flash e Turbo no mesmo trecho e não notou diferença. O Flash não lê tags de entonação, e o `gera.py` já recusa tags.

Banco de voz: perfil com `"banco": true` (hoje só `civitasly`) monta a narração pelo banco. Frases já pagas voltam do banco, e `voz.py` gera só o resto. O relatório lista `trechos_do_banco`, `creditos_economizados`, `takes` e `emendas`. Veja `BANCO.md`.
