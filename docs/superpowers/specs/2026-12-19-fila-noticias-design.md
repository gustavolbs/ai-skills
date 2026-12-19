# Fila diária: notícia do dia

Data: 19/12/2026. Complementa `2026-12-19-fila-diaria-design.md` e vale junto com ele.

## Por quê

Os perfis da Civitasly e da Urbanify precisam parecer vivos: quando sai uma notícia que muda algo para o público da marca, o vídeo sobre ela sai no mesmo dia. A pauta semanal (domingo) não alcança isso.

## O que muda para o Gustavo

- Todo dia às 07:00 a rotina procura notícias das últimas 24h, por marca.
- Achou uma notícia forte: ela vira um **post extra** do dia, além dos posts planejados. O roteiro chega às 09:00 e o vídeo às 14:00, nos mesmos horários fixos da fila. O post sai às 21:00.
- Não achou nada forte: nada acontece, nenhuma mensagem.
- No máximo 1 notícia por marca por dia. A mesma notícia nunca volta.

## Decisões do Gustavo (19/12)

- Notícia forte = post extra no dia, não troca post planejado.
- Aprovação nos horários fixos 09:00 (roteiro) e 14:00 (vídeo).
- Busca pelo Google News (RSS) e o Claude julga (abordagem 2 abaixo).
- Temas (lista abaixo), com Civitasly incluindo financiamento, juros e o que importa para corretor, e Urbanify mais ampla que só zeladoria.

## Temas por marca

**Civitasly** (corretores e imobiliárias)
- Locação e venda: lei do inquilinato, contratos, garantias, despejo, temporada e Airbnb.
- Crédito: financiamento, juros, Selic, taxas dos bancos, FGTS, Minha Casa Minha Vida, consórcio.
- Mercado: preço do aluguel e do m² (FipeZap, IGP-M, IPCA), vacância, lançamentos.
- Profissão: CRECI, comissão, impostos e nota fiscal, golpes com imóveis, tecnologia para corretor.

**Urbanify** (morador, prefeitura, revendedor)
- Os 28 tipos de problema da ficha da marca: infraestrutura, meio ambiente, transporte, segurança, comunidade.
- Gestão pública: ouvidoria, 156, zeladoria, cidades inteligentes, govtech, compras públicas de tecnologia.
- Lei e dinheiro: Lei de Acesso à Informação, LGPD no setor público, verbas e programas federais para cidades, eleições municipais.
- Eventos: chuva, alagamento, desastres urbanos.
- Aracaju e Sergipe têm prioridade; depois o Brasil.

Os termos de busca ficam em `publicacao/fila/config.json` (bloco `noticias`), para o Gustavo editar sem mexer em código.

## Regras

1. **Só notícia de hoje.** O código aceita só itens com `pubDate` nas últimas 24h. O Claude não decide a data.
2. **Nunca repetida.** O código guarda cada notícia usada no registro (link, título normalizado e fonte) e descarta repetidas antes de chamar o Claude. Notícias diferentes sobre o mesmo fato também contam como repetidas: o Claude recebe as últimas usadas da marca e recusa o mesmo assunto.
3. **Forte** = muda algo concreto para o público da marca (dinheiro, regra, prazo, risco), com fonte confiável. O Claude abre as melhores candidatas e confere no texto da fonte. Sem nenhuma forte, responde "nenhuma".
4. **Formato:** objetivo "Notícia", Reel de teste, como todo Reel. Segue `conteudo/fabrica` e a ficha da marca (inclusive o "Não dizer").
   - Civitasly: modelo "Tela dividida" (HeyGen, Marina) ou "Colagem, narrada" (ElevenLabs), à escolha do Claude pela notícia (Gustavo, 19/12). O roteiro diz qual modelo e o gasto previsto.
   - Urbanify: modelo "Colagem, narrada" (ElevenLabs). *Decisão minha:* a Tela dividida só tem rosto aprovado para a Civitasly, e a notícia aprovada da Urbanify ("Carta do carteiro") é animação narrada.
5. **Aprovações:** sempre OK do roteiro e OK do vídeo. Posts de notícia nunca saem soltos e ficam **fora da autonomia**: não contam para soltar um par, e um ajuste neles não zera o contador dos posts planejados. Também ficam fora do equilíbrio de modelos e objetivos da pauta semanal.
6. **Envio (decisão do Gustavo, 19/12):** a primeira mensagem segue os horários fixos (roteiro às 09:00, vídeo às 14:00). Depois de um ajuste, ou se o render terminar depois das 14:00, a peça vai **assim que fica pronta**, desde que antes do prazo.
7. **Prazos:** sem OK do roteiro até 12:00, ou sem OK do vídeo até 20:00, a notícia é **descartada** (aviso curto no WhatsApp). Um render ou uma espera de carga que passa do prazo também descarta. Notícia nunca vai para outro dia nem para o próximo horário livre: se 21:00 já passou ao agendar, descarta.
8. **Carga e teto:** valem as regras da fila (carga > 12 espera; teto ElevenLabs).
9. **Falhas:** RSS fora do ar ou Claude sem resultado válido: um aviso `[fila]` e nenhum post naquele dia. Sem nova tentativa automática.
10. **Uma busca por marca por dia** (*decisão minha*): a rotina grava no registro que a busca daquele dia já rodou, com ou sem notícia. Rodar de novo no mesmo dia não chama o Claude. Depois das 08:30 a busca não roda (o roteiro não chegaria às 09:00 com folga); um atraso do timer apenas perde o dia.
11. **Notícia usada é para sempre** (*decisão minha*): mesmo descartada, ela não volta.
12. Resposta a um código de notícia descartada recebe "descartada" (*decisão minha*).

## Como funciona

- Comando novo `rotina.py noticias`, com timer `fila-noticias` às 07:00 todo dia.
- Por marca: o código lê o RSS do Google News de cada termo (`q=<termo> when:1d`, `hl=pt-BR`, `gl=BR`, `ceid=BR:pt-419`), só biblioteca padrão. Junta, filtra por data, tira repetidas e as já usadas, e corta numa lista curta. Termos com Aracaju/Sergipe entram primeiro na lista da Urbanify.
- O `claude -p` recebe a lista (título, fonte, data, link) e as últimas notícias usadas da marca. Pode abrir links (WebFetch liberado só nesse comando). Escolhe uma ou nenhuma. Se escolher, escreve o roteiro no pacote e grava `fila.json` com `etapa: "aguarda_roteiro"` e o gasto previsto; senão, `etapa: "sem_noticia"`.
- Com notícia: a rotina cria um item extra no registro (código `C<n>`/`U<n>`, data de hoje, 21:00, marcado como notícia, com link, título e fonte para a produção e o ajuste lerem) e registra a notícia como usada. Daí em diante o item segue o fluxo normal da fila: 09:00 roteiro, OK, render, 14:00 vídeo, OK, agendado às 21:00.
- O horário extra das 21:00 não entra no cálculo de horários livres dos posts planejados.

## Abordagens consideradas

1. **Só o Claude busca na web.** Mais simples, mas o código não garante data nem repetição. Rejeitada.
2. **Google News RSS + Claude julga.** O código garante "de hoje" e "nunca repetida"; o Claude só julga e escreve. **Escolhida pelo Gustavo.** Risco: o RSS do Google News fechar ou mudar; aí a busca falha com aviso.
3. **Lista fixa de portais.** Fontes previsíveis, cobertura menor e manutenção da lista. Rejeitada.

## Fora do escopo

- Notícia trocar post planejado, ou post de notícia público.
- Mudar TikTok (segue `SELF_ONLY`).
- Mandar a lista de notícias para o Gustavo escolher.
- Outros formatos para notícia.

## Anti-objetivos

- Notícia velha, repetida ou sem fonte.
- Afirmar algo que a fonte não diz, ou que a ficha da marca proíbe.
- Mensagem no WhatsApp em dia sem notícia.

## Deixado para quem constrói

- Quantos itens por termo e o tamanho da lista enviada ao Claude.
- Como normalizar o título para a repetição.
- Nome dos eventos novos no registro (notícia usada, descartado).
