# Pesquisa na Biblioteca de Anúncios da Meta

O anúncio parte do que já vende para o mesmo público, e não de uma ideia solta.

## Onde buscar

- **Lista e metadados:** o MCP `meta-ads`, ferramenta `ads_library_search`. Ele devolve anunciante, datas e link, mas não mostra o vídeo.
- **Vídeo:** a Biblioteca no Claude in Chrome, nesta URL (troque os termos):

  `https://www.facebook.com/ads/library/?active_status=active&ad_type=all&country=BR&media_type=video&q=<termos>&search_type=keyword_unordered&sort_data[mode]=total_impressions&sort_data[direction]=desc`

  Filtros: Brasil, só ativos, só vídeo, ordem por total de impressões.

## O que conta como "funciona"

A Biblioteca não mostra resultado. Use estes sinais, nesta ordem:

1. **Tempo no ar:** roda há mais de 30 dias. Ninguém paga muito tempo por anúncio ruim.
2. **Várias versões** do mesmo criativo ("X anúncios usam este criativo").
3. **Topo da ordem por impressões.**

## Como ver os quadros sem baixar

1. Abra a busca numa aba nova do Claude in Chrome.
2. Cole `quadros-biblioteca.js` com `javascript_tool`.
3. Rode `await show(<n>, [0, 1.5, 3, 5, 8, 12, 16, 20])` e tire um screenshot.
4. Feche a grade e a aba ao terminar.

Não baixe vídeos sem OK do Gustavo.

## O que anotar

Para 5 a 10 anúncios: anunciante, id, duração, família (A ou B), o que acontece nos segundos 0 a 2, quando o produto aparece, a cada quantos segundos muda o plano, e como termina.

Depois, só os padrões que aparecem em mais de um anúncio. Grave em `projetos/<projeto>/biblioteca-<data>.md`.

Estudo de exemplo: [Civitasly, 18/12/2026](projetos/civitasly/biblioteca-2026-12-18.md).
