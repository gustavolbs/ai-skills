# Teste da lógica: "A boa notícia da Patrícia" (Civitasly)

Vídeo de teste da Colagem animada (`../TEMPLATE.md`), para o Gustavo dizer se a lógica é essa. Roteiro: `conteudo/gestao-de-conteudo/exemplos/civitasly-boa-noticia.md` (aprovado em 17/12). Só frases e fatos desse roteiro.

## Papéis das folhas

| Folha | Papel | Texto | Ênfase dominante | Objeto vivo | Saída |
|---|---|---|---|---|---|
| 1 | Anúncio | "a Patrícia ALUGOU um apartamento vazio havia 3 MESES." | "ALUGOU" em verde | chave cai e gira devagar, como numa fechadura | faixas que deslocam |
| 2 | Afirmação | "e contou para TODO MUNDO." | "TODO" em amarelo | telefone toca em rajadas | sinal fora do ar: "no fim do dia" apaga como TV |
| 3 | Ponte | "no fim do dia, A MESMA HISTÓRIA já tinha sido contada:" | círculo à mão em "MESMA" | nenhum (o círculo se desenha) | salto de quadro: a página passa da linha do quadro |
| 4 | Prova | "4 VEZES: o proprietário, a sócia, o marido e o computador." | o número que conta | computador rola e sobe devagar | fatias verticais que borram |
| 5 | Nome | "da próxima vez, conte também para o CIVITASLY" | "CIVITASLY" em amarelo | nenhum | um quadro amarelo chapado, volta ao começo |

O número 4 vem do roteiro: ela contou ao proprietário, à sócia, ao marido e digitou no computador.

## Escolhas que diferem da amostra (pelo menos 4)

1. **Paleta:** tokens do app Civitasly (`deedscope/apps/mobile/lib/theme.ts`): fundo `#f2f2f0`, tinta `#1c1c1a`, verde `#007a52`, destaque `#f2c14e`, escuro `#181816`. Sem laranja nem terracota. Motivo: a marca.
2. **Interferência:** uma diferente em cada saída (tabela acima). Motivo: o Gustavo viu a mesma saída cinco vezes no v1 e cansou.
3. **Ênfase da ponte:** círculo à mão, não sublinhado.
4. **Forma da prova:** contagem pequena (0 a 4) com a lista que cresce junto. Motivo: o número do roteiro é pequeno e concreto.
5. **Movimento vivo:** girar (chave), tocar (telefone), rolar e subir (computador).
6. **Contador da moldura:** "pág. N / 5", as folhas do próprio vídeo (regra 6).
7. **Número de folhas:** 5, com uma folha de nome no fim.

## Como rodar

1. Recortes (CC0 ou domínio público, `../../colagem-simples/recortes/`, licenças em `LICENCAS.md`): `recorta2.py cor` (chave dourada sobre fundo frio), `recorta2.py escuro` (telefone sobre xadrez falso; limiar 200), `recorta.py` (fundo liso). Depois, `jornal.py IN OUT LARGURA` (largura = 2 × a da tela) põe a retícula de jornal. Saída em `media/`.
2. Copie Anton e Instrument Serif (itálica e regular) de `../../colagem-simples/fontes/` para `media/`.
3. Renderize: `raea render video.tsx --at 0,...,263 -o q/`. Codifique com ffmpeg a 24 qps.

## Versões

- v1 (18/12): lógica aprovada. O Gustavo apontou: chave antiga irreconhecível, cores fora da paleta do app (laranja), todas as saídas iguais.
- v2 (18/12): chave moderna, telefone no lugar do relógio, paleta do app, uma saída por folha. O Gustavo aprovou, mas o P&B tipo jornal do v1 combinava mais.
- v3 (18/12): os três recortes com retícula de jornal (preto `#1c1c1a` sobre papel `#f4f1ea`).
