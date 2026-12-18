---
name: anuncio
description: Use quando o Gustavo pedir um anúncio pago em vídeo (Meta, Instagram, Facebook, TikTok Ads) para qualquer projeto, pedir ganchos ou variações de anúncio, ou quiser estudar anúncios de concorrentes na Biblioteca de Anúncios. Não use para Reel orgânico: esse é da gestao-de-conteudo.
---

# Anúncio em vídeo

Esta skill guarda a **lógica** do anúncio pago. Anúncio não é Reel orgânico com botão no fim. Ele para o polegar de quem não conhece a marca, mostra o produto funcionando e termina numa oferta.

**Estado (18/12/2026):** lógica definida a partir de 7 anúncios da Biblioteca. Nenhum formato visual aprovado ainda. O primeiro anúncio de cada família passa pela amostra do portão 2 antes de qualquer gasto.

## Regra que vale mais que todas

**Nenhum crédito antes do storyboard aprovado.** Voz, imagem por IA e render só começam depois dos portões 1 e 2. Pressa ("quero ver hoje", "tem crédito sobrando") não pula portão. Só pula quando o Gustavo diz, com essas palavras, que dispensa o storyboard ou a amostra. Reaproveitar um layout orgânico (Chapado, Maquete, Colagem, Rosto) não é um formato de anúncio. Motores podem ser reaproveitados (voz, legenda, render, avatar). O layout sai do storyboard.

## O caminho

| Etapa | O que sai | Portão |
|---|---|---|
| 1. Entrada | ficha do projeto, oferta e botão da página de destino | a página confirma a oferta |
| 2. Pesquisa | `BIBLIOTECA.md` do público, com 5 a 10 anúncios | anúncios ativos e ordenados por impressões |
| 3. Ângulos | 3 a 5 ângulos, uma linha cada | verificador de claims do projeto |
| 4. Roteiro | texto do ângulo escolhido | revisor da gestao-de-conteudo, objetivo Anúncio |
| 5. Storyboard | ângulos + `STORYBOARD.md` do ângulo recomendado | **portão 1: OK do Gustavo** |
| 6. Amostra | quadros-chave e os 3 primeiros segundos em movimento, mudos | **portão 2: OK do Gustavo** |
| 7. Produção | voz, vídeo, legenda, 9:16 e 4:5 | OK do Gustavo para gastar crédito |
| 8. Variações | 3 ganchos do mesmo conceito | só os 3 primeiros segundos mudam |
| 9. Entrega | vídeos e texto do anúncio | publicar só com OK do Gustavo |

### 1. Entrada

Leia a ficha do projeto em `conteudo/gestao-de-conteudo/fichas/<projeto>.md`. Abra a página de destino e copie:

- o texto exato do botão (exemplo: "Baixar o Civitasly");
- a oferta concreta que a página confirma: preço, plano, "1º mês", teste.

Confirme que a função mostrada está no ar hoje (changelog ou app do projeto). Se a ficha proíbe uma palavra perto do tema (exemplo: "grátis" perto de aluguel), a ficha vence a página: a oferta fica fora. Dado que falta na ficha (página, avatar, gravações): pergunte uma vez ao Gustavo e anote na ficha.

Sem oferta confirmada na página, o anúncio fecha no botão e no benefício. Nunca invente desconto, prazo ou preço. Sem acesso à página, marque botão e oferta como "a confirmar" no storyboard.

### 2. Pesquisa

Siga `BIBLIOTECA.md`. Reaproveite um estudo do mesmo público com menos de 30 dias. Anote só o que se repete em mais de um anúncio.

### 3. Ângulos

Escreva 3 a 5 ângulos. Cada um tem uma linha: **quem** (o público chamado no gancho), **a dor** (cena do dia a dia), **a promessa** (o que o produto faz e a página confirma).

Ângulos diferentes mudam a dor ou o público. Trocar só a frase de abertura é variação de gancho, não ângulo novo. Rode o verificador de claims do projeto, quando a ficha tiver um, no canal de anúncio. Se o verificador não tiver esse canal, avise o Gustavo e siga a lista "Não dizer" da ficha.

### 4. Roteiro

Use a `gestao-de-conteudo` com o objetivo **Anúncio** e as regras de `objetivos.md`. Além delas:

- **Abertura:** chama o público ou faz a pergunta que ele responde "sim" em 1 segundo ("Ei, corretor.", "Ainda redige tudo do zero?"). No anúncio, esta regra vence a do revisor sobre pergunta na abertura. Continua valendo: a primeira frase não cita o produto. Os exemplos vêm da Biblioteca: use o padrão, nunca a frase de um concorrente palavra por palavra.
- **Revisor:** "quem é a pessoa" é o público chamado no gancho. A nota História vira: o público se reconhece nos 3 primeiros segundos? Família A segue também "Primeiro envolver" de `objetivos.md`; a família B troca a história pela dor em peças rápidas. Abertura já aprovada pelo Gustavo fica palavra por palavra.
- **Duração:** conte 2,5 palavras por segundo. Família B, 15 a 25 s (35 a 60 palavras). Família A, 25 a 45 s no primeiro teste. Só passe de 45 s quando a versão curta já vender.
- **O produto entra até o segundo 6 a 10,** com a ação que o texto diz.

### 5. Storyboard (portão 1)

Escolha a família em `FAMILIAS.md`. Preencha `STORYBOARD.md` para o ângulo recomendado, com uma linha por plano. Rode o checklist do fim daquele arquivo. Mostre no chat os ângulos (uma linha cada, com a recomendação) e o storyboard. Espere o OK: o Gustavo pode trocar o ângulo aqui.

### 6. Amostra (portão 2)

Antes de gastar crédito, mostre:

1. os quadros-chave dos segundos 0, 2, 6, 10 e do fim, em uma folha só;
2. os 3 primeiros segundos em movimento, mudos, com o texto na tela.

Faça a amostra com motion, código e imagens que já existem. Folha de quadros: `video/chapado/quadros.py`. Sem gravação do app ainda, mostre os planos que existem e marque os outros como "falta gravação". Se ela pedir imagem ou vídeo gerado por IA pago, peça o OK antes. O gancho precisa funcionar sem som. Nunca diga que a amostra ficou boa: quem aprova é o Gustavo.

### 7. Produção

Peça o OK para gastar crédito de voz e de IA. Depois:

- **Voz:** `video/voz/README.md`, com os portões dela. Sem música nem efeito, salvo pedido do Gustavo.
- **Legenda:** `video/legenda/SKILL.md`, grande, no centro da zona segura, com a palavra-chave destacada.
- **Imagem e vídeo por IA:** veja a família em `FAMILIAS.md`.
- **Tela do produto:** gravação real do app atual, com dados fictícios. Siga a ficha (o Civitasly não imita o WhatsApp). Sem gravação disponível, peça ao Gustavo. Nunca desenhe nem gere a tela do app.
- **Formatos:** 9:16 é o mestre. O 4:5 é um recorte do mestre, e o texto precisa caber nele. Zona segura do Reels, como referência: 14% livres em cima, 35% embaixo, 6% nas laterais. Confira o guia atual da Meta antes do render.

Rode o checklist de `STORYBOARD.md` de novo no vídeo final, quadro a quadro.

### 8. Variações

Ordem de teste: **conceito, depois gancho, depois visual.**

1. Primeiro, 2 ou 3 ângulos diferentes (conceitos).
2. No conceito que vencer, 3 ganchos: só os 3 primeiros segundos mudam; o resto é o mesmo arquivo.
3. Por último, cor, fundo e ritmo.

Nome do arquivo: `<projeto>-<angulo>-g<n>-<9x16|4x5>.mp4`.

### 9. Entrega

Entregue cada vídeo com o texto do anúncio: texto principal (até 125 caracteres antes do "ver mais"), título (até 40), botão da Meta e link. Mesmas regras de claims do vídeo.

Publicar, criar campanha ou rascunho na conta de anúncios, impulsionar post ou gastar verba: só com OK explícito do Gustavo.

Depois de rodar, anote em `projetos/<projeto>/resultados.md` a taxa de gancho (visualizações de 3 s por impressão), a retenção, o CTR e o custo por resultado. O ângulo que vence alimenta os próximos.

## Erros já cometidos

| Erro | Correção |
|---|---|
| Reaproveitou o layout Chapado de Reel orgânico | Layout novo, saído do storyboard |
| Abriu numa cidade parada, sem falar com ninguém | Segundos 0 a 2: chamar o público ou perguntar, em letra grande |
| O texto falava de áudio e a tela mostrava uma lista | A tela mostra a ação que a fala diz, no mesmo segundo |
| 32 s de cenas longas e paradas | Nada parado mais de 3 s |
| Fim sem oferta e tela final sem sentido | Oferta da página e botão com o texto exato da página |
| Gastou voz antes de aprovar o formato | Portões 1 e 2 antes de qualquer crédito |

## Onde ficam as coisas

- Esta lógica: `conteudo/anuncio/`.
- Estudo e storyboards aprovados de cada projeto: `conteudo/anuncio/projetos/<projeto>/`.
- Renders e arquivos pesados: `~/WORK/_ferramentas/anuncios/<projeto>/`, fora do git.
