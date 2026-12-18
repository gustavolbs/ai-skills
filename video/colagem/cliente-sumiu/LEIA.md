# O cliente que sumiu: Colagem (cenas paradas)

Roteiro: `conteudo/gestao-de-conteudo/exemplos/civitasly-cliente-sumiu.md`. Escolhido porque explica **por que** o cliente some (a mensagem só cobra uma decisão), que é o que a Colagem faz bem.

- `cenas.html`: as 6 cenas, 1080×1920. Abra com `#1` a `#6` no fim do endereço.
- Gerar os PNG: `bash ../scripts/quadros.sh .` (Chrome headless). Saída em `quadros/`, folha em `quadros/folha.png`.
- Recortes em `recortes/`, feitos com `../scripts/recorta.py`. Origem em `../CREDITOS.md`.

| Cena | Fala | Imagem |
|---|---|---|
| 1 | prometeu responder, e sumiu. | homem ao telefone (gravura de 1880) num disco verde |
| 2 | "E aí, conseguiu pensar?" | só tipo; carimbo "visto · sem resposta" |
| 3 | o problema é que ela só cobra uma decisão. | mão que aponta; carimbo "quem tem dúvida não responde" |
| 4 | não cobre. volte a um detalhe | tarja creme com "detalhe", letras desalinhadas; mão aponta |
| 5 | medi a sala, e a sua mesa cabe. | mesa de jantar (gravura) num disco verde; carimbo com medida |
| 6 | só que são 20 clientes ao mesmo tempo. | só tipo |

**Falta:** a cena do app (anotação da visita e agenda com o atrasado no topo) precisa de print real do app, com dados fictícios. Não existe ainda.
