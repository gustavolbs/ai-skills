# Teste da lógica da Colagem: "O poste do seu Jorge"

Primeiro trecho do roteiro aprovado `urbanify-seu-jorge` (skill `gestao-de-conteudo`, animação narrada), até "não era com eles". Sem som: as palavras entram no ritmo de uma leitura em voz alta (~2,7 palavras/s). Serve para ver a lógica do `../TEMPLATE.md` num vídeo, não é peça final.

- `folhas.html`: as 4 folhas (Raea). `./roda.sh` renderiza e gera `seu-jorge.mp4` (fora do git).
- Recortes: gravuras de domínio público já baixadas (`../CREDITOS.md`): homem com dois telefones, mão que aponta.

## Escolhas das variáveis (e o motivo, tirado do roteiro)

| Variável | Escolha | Motivo | Igual à amostra? |
|---|---|---|---|
| Paleta | azul-marinho, papel de conta, amarelo de lâmpada | marinho é da Urbanify e é a noite; o amarelo é a luz que falta no poste | não |
| Superfície | papel pautado claro, como formulário de conta | a conta de luz é o objeto da história | não |
| Sinal de montagem | fita adesiva | papel colado à mão, sem marca de gráfica | não |
| Vozes de texto | Anton × mono | o mono lembra a impressão da conta | não |
| Recorte | gravuras P&B: homem ao telefone, mão que aponta | as ações do roteiro: ligar, apontar o poste | sim (P&B) |
| Forma atrás do recorte | disco amarelo (só na folha 1) | lâmpada | parecido |
| Ênfase | uma diferente por folha: marca-texto, cor, mão que aponta, carimbo | o marca-texto e o carimbo são coisas de papel de repartição | em parte |
| Chegada | palavra a palavra | fala narrada | não |
| Troca | a folha nova sobe e cobre a anterior | folhas de um bloco | não |

Seis variáveis diferem da amostra (pedido do TEMPLATE: 4).

## Folhas

| Folha | Fala | Composição | Ênfase dominante |
|---|---|---|---|
| 1, clara | seu Jorge passou dois meses ligando para o lugar errado. | recorte no alto à direita, texto embaixo | marca-texto em "ERRADO." |
| 2, escura | Toda sexta-feira, ele pegava a conta de luz, procurava o telefone da companhia | texto enche a folha | "SEXTA-FEIRA," em amarelo |
| 3, clara | e reclamava do poste apagado na frente de casa. | coluna à direita, mão vem da esquerda | a mão que aponta "APAGADO" |
| 4, escura | E toda sexta-feira ouvia que aquela lâmpada não era com eles. | texto no alto, carimbo no meio | carimbo "NÃO ERA COM ELES." (fecha a ideia, maior peso) |

## Aprendido no Raea

- Conteúdo posto com `innerHTML` só tem layout depois de um quadro: meça dentro do laço de quadros.
- Folha escondida com `display:none` não tem layout: esconda com `opacity`.
- O bloco da linha não encolhe para o texto: meça as palavras (`getBoundingClientRect` dos spans).
