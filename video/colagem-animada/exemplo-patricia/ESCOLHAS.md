# Teste da lógica: "A boa notícia da Patrícia" (Civitasly)

Vídeo de teste da Colagem animada (`../TEMPLATE.md`), para o Gustavo dizer se a lógica é essa. Roteiro: `conteudo/gestao-de-conteudo/exemplos/civitasly-boa-noticia.md` (aprovado em 17/12). Só frases e fatos desse roteiro.

## Papéis das folhas

| Folha | Papel | Texto | Ênfase dominante | Objeto vivo |
|---|---|---|---|---|
| 1 | Anúncio | "a Patrícia ALUGOU um apartamento vazio havia 3 MESES." | "ALUGOU" em terra | chave cai e balança |
| 2 | Afirmação | "e contou para TODO MUNDO." | "TODO" em mostarda | nenhum |
| 3 | Ponte | "no fim do dia, A MESMA HISTÓRIA já tinha sido contada:" | círculo à mão em "MESMA" | relógio gira devagar |
| 4 | Prova | "4 VEZES: o proprietário, a sócia, o marido e o computador." | o número que conta | computador rola e sobe devagar |
| 5 | Nome | "da próxima vez, conte também para o CIVITASLY" | "CIVITASLY" em mostarda | nenhum |

O número 4 vem do roteiro: ela contou ao proprietário, à sócia, ao marido e digitou no computador.

## Escolhas que diferem da amostra (pelo menos 4)

1. **Paleta:** creme, verde e terra do Civitasly, mais mostarda para o destaque. Motivo: a marca.
2. **Interferência:** faixas que deslizam para lados opostos, sem desfoque. Motivo: testar outra forma da mesma regra.
3. **Ênfase da ponte:** círculo à mão, não sublinhado.
4. **Forma da prova:** contagem pequena (0 a 4) com a lista que cresce junto. Motivo: o número do roteiro é pequeno e concreto.
5. **Movimento vivo:** balançar (chave), girar (relógio), rolar e subir (computador).
6. **Contador da moldura:** "pág. N / 5", as folhas do próprio vídeo (regra 6).
7. **Número de folhas:** 5, com uma folha de nome no fim.

## Como rodar

1. Recortes (CC0, `../../colagem-simples/recortes/`): `recorta.py` (fundo liso) ou `recorta2.py` (sombra ou caixa). Saída em `media/`.
2. Copie Anton e Instrument Serif (itálica e regular) de `../../colagem-simples/fontes/` para `media/`.
3. Renderize: `raea render video.tsx --at 0,...,263 -o q/`. Codifique com ffmpeg a 24 qps.
