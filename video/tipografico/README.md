# Tipográfico

Skill aprovada em 18/12: [`SKILL.md`](SKILL.md) (escolhe o layout e monta a Colagem animada). Aqui está a base aprovada pelo Gustavo em 17/12/2026 ("incrível"): as seis telas paradas de "Tem um buraco nesta frase".

- Imagem: `exemplo/telas.png`. Código: `exemplo/telas.py` (rodar dentro da pasta; precisa de Playwright e Chrome).
- Fundo chapado que alterna as cores da marca, letra grande e pesada, um elemento fixo no mesmo ponto.
- Texto entre 250 e 1.650 px de altura, longe dos botões do Instagram.

- Em movimento, com narração: [`buraco-na-frase`](buraco-na-frase/LEIA.md), v6 aprovada em 18/12/2026 (16,6 s, voz Will PT).

Aprovado: o movimento e a voz (só narração, sem música nem efeito). Falta: renderizar no Raea. A skill está em [`SKILL.md`](SKILL.md).

## Regras de leitura

1. A frase entra inteira no começo da cena (cascata curta, cerca de 10 quadros) e fica na tela até a próxima.
   Não amarre cada palavra ao instante em que é falada: fica rápido demais para ler.
2. Um movimento por frase. Depois a frase para, para ser lida. Nada de pulo ou deriva contínua.
3. A troca de cena é curta (cerca de 6 quadros) e acontece logo antes da próxima frase.
4. Desenhe a animação numa fala-guia. Para outra fala, gere o `MAPA` (fala nova para fala-guia, palavra a palavra);
   nas pausas maiores a tela segura parada antes da troca. Exemplo: `buraco-na-frase/buraco.tsx`.
