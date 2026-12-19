# Para dar vídeo, carrossel e conteúdo como concluídos

**Pronto quando:** um vídeo e um carrossel feitos só com as skills, aprovados pelo Gustavo, virarem um pacote pronto (`publicacao/PACOTE.md`). Publicar fica fora da fábrica.

## Decidir
- [x] Projeto de teste: Urbanify
- [x] Quem aparece: avatar. Qual avatar e o custo são de cada projeto, fora da fábrica (18/12/2026)
- [x] Voz: Will (ElevenLabs API, `video/voz/`) em todos os modelos, menos o Rosto, que usa outra voz para casar com o rosto
- [x] Gasto: sem imagem de IA por padrão; o Claude desenha. Teto de uso só quando o vídeo exigir, caso a caso
- [ ] Referências de carrossel: 2 ou 3 inteiros

## Fazer
### 1. Conteúdo
- [x] Skill `conteudo/gestao-de-conteudo`, um formato por vez: animação narrada (aprovada), tela dividida (aprovada), demonstração do app (aprovada), motion de texto (aprovado), antes e depois (aprovado), editorial, antes "rosto em tela cheia" (aprovado)
- [x] Ficha do projeto de teste
- [x] Objetivos do vídeo (os 11 têm roteiro aprovado, entre Urbanify e Civitasly)
- [ ] Pauta sem tema e revisor interno: criados em 17/12/2026. O Gustavo vai testar no Claude Code (passos no README). Pronto quando uma semana inteira sair com a maioria aprovada de primeira
- [x] Testar em outro projeto: Civitasly (3 roteiros)

- Ideia guardada, ainda sem aprovação: "Pergunta quem" (poste apagado que todos acham que alguém já avisou), como animação narrada
- O layout Estúdio ainda não tem roteiro próprio
- "A chata da rua": o final novo ainda não foi visto pelo Gustavo
- "A carta do carteiro": publicar até 31/12/2026 ou trocar "dezembro do ano passado"

### 2. Base comum de vídeo
- [ ] Legenda refeita pelas referências
- [x] Som: só narração, sem música nem efeitos (decisão de 18/12/2026, `video/som/README.md`)
- [x] Raea instalado no Windows

### 3. Modelos (roteiro > cenas paradas > trecho de 10 s > ajuste > skill)
- [x] Low-poly
- [x] Tipografia e recorte: Tipográfico, Colagem simples, Colagem animada
- [x] 3D: Maquete, Isométrico (Render 3D descartado em 18/12/2026)
- [x] Com rosto: Tela dividida, Explicador, Estúdio, Documentário, Editorial
- [x] Ilustração plana: Viagem, Chapado
- Linha e Metrô: descartados
- [x] Colagem ilustrada
- Antes e depois: é tipo de conteúdo, não modelo de vídeo

### 4. Carrossel
- [ ] 2 ou 3 modelos e capa de Reel

### 5. Publicação
- [ ] Postiz no WSL. App da Meta: reaproveitar o do Civitasly (o marketing do Civitasly já usa) e conectar as outras contas
- [x] Um Reel de teste e um carrossel de ponta a ponta (pacote `2026-12-18-urbanify-buraco`)

## Depois
Medição, anúncios e ajuste por projeto.
