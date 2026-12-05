# Registro de alterações — site emancipamundos.com e redes

Site pessoal **FPTUTU**. Até 05/12/2026 no WordPress.com (tema Assembler); **desde 05/12/2026 hospedado no GitHub Pages**. Alterações e melhorias combinadas e registradas neste projeto. **Totalmente separado do portal VISAT.**

## Endereços e contas

| Item | Situação | Próxima cobrança |
|---|---|---|
| emancipamundos.com | Endereço principal; DNS no WordPress.com com 4 registros A do GitHub Pages (185.199.108/109/110/111.153) desde 05/12/2026 | 18/10/2027 — R$ 71/ano (renovação automática) |
| tutupereira.com.br | Redireciona para emancipamundos.com | 26/08/2027 — R$ 99/ano (decidir se renova) |
| tutupereira.wpcomstaging.com | Endereço técnico gratuito do WordPress antigo | — |
| contato@emancipamundos.com | Redirecionamento grátis → tuanypereira02@gmail.com (ativo; registro MX mantido na troca do DNS) | depende do domínio |
| saudecultura@tutupereira.com.br | Caixa Professional Email; renovação automática **desligada** | encerra em 26/12/2026 |
| Plano Premium WordPress | **EXPIRADO** em 26/11/2026; não renovar (site migrado) | — |
| Feed RSS | https://emancipamundos.com/feed/ (gerado pelo site estático) | — |
| Repositório GitHub | github.com/tuanypereira02-tech/emancipamundos (público): `site/` publicado, `gerador/` (build.py, site.css, site.js, fontes Inter), workflow de publicação automática | gratuito |
| follow.it | Conta tuanypereira02; feed "Emancipamundosfeed" (emancipamundos.com/feed/). **Reivindicação pendente**: a meta de verificação já está no site; clicar no link do e-mail do follow.it depois que o DNS propagar | gratuito |
| Comentários | giscus → Discussões do repositório (categoria Announcements); app giscus instalado só no repositório emancipamundos | gratuito |
| Apoio | PIX via link de cobrança Nubank (valor livre) na página Apoie | — |

## Alterações feitas em 18/11/2026

- Domínio emancipamundos.com registrado e definido como endereço principal.
- Link do RSS no rodapé corrigido (antes `https:///feed/`, quebrado).
- E-mail do rodapé e do botão "E-mail" da página Sobre trocado para contato@emancipamundos.com.
- Redirecionamento contato@emancipamundos.com criado e verificado.
- Renovação automática da caixa saudecultura@tutupereira.com.br desligada.
- Instagram @tuanyfp: bio atualizada (♾️🧡🧩🌻 / Ma. Saúde Coletiva / Esp. Saúde da Família e UTI / ✉️ contato@emancipamundos.com) e link clicável emancipamundos.com.

## Alterações feitas em 19/11/2026 (impulsionar o site)

- Bloco **"Sobre a autora"** no modelo de post, links para /sobre/ e Instagram.
- Ícone do **Instagram @tuanyfp** no rodapé (junto ao RSS).
- **Meta description** da página inicial: "Ensaios de Tuany Flesch Pereira, enfermeira e mestra em Saúde Coletiva, sobre saúde coletiva, justiça ambiental, território, cuidado e neurodiversidade."
- **H1 da página inicial**: "Escritas em movimento: saúde, território e liberdade".
- **Capa** do post "Entre portas" (duas portas em arco + A circulado com coração terracota).
- Avatar removido da página Sobre; **nome completo** "Tuany Flesch Pereira" em todo o site.

## Alterações feitas em 05/12/2026 — migração para o GitHub Pages

- **Novo ensaio publicado** (post 317, Ensaios): "O rap que ensina: letramento crítico, memória e resistência na formação em saúde". Ainda **sem imagem de capa**.
- Repositório CLINICA-ESTUDOS-POPS-APS (vazio) renomeado para **emancipamundos** e tornado público pela autora.
- **Site estático gerado** a partir da exportação WXR do WordPress (o XML não foi ao repositório, pois contém o e-mail pessoal): Início, Escritas, Sobre, Parcerias, Apoie, 5 posts, categorias, tags, RSS, sitemap, robots.txt, 404 — **mesmos endereços** (/AAAA/MM/DD/slug/). Rascunho "Hip Hop, Educação e Saúde: uma aula" não publicado.
- **33 imagens** baixadas do WordPress pelo Chrome da autora e colocadas em `site/wp-content/uploads/` (mesmos caminhos).
- **Visual**: tema Assembler + CSS personalizado; valores exatos do theme.json (fonte Inter, tamanhos, espaçamentos, larguras 620/1440 px, botões retos). Comparação lado a lado com o original: ajustados botão "Assinar" no menu, altura do cabeçalho e capa 4:3.
- **PIX** na página Apoie (botão para o link de cobrança do Nubank).
- **Comentários** com giscus (Discussões ativadas; app instalado pela autora só neste repositório).
- **Assinatura** ligada ao follow.it. Lista do WordPress exportada: 6 assinantes, 1 com e-mail devolvido (leticiasilva54329) — **importar os 5 válidos** no follow.it após a reivindicação.
- **Domínio trocado (~13h50)**: site gerado sem prefixo + CNAME; domínio personalizado salvo no GitHub Pages; 4 registros A no DNS do WordPress.com (o A padrão do WordPress deixou de ser usado; MX mantido). Propagação pode levar algumas horas.
- Todas as ações no GitHub, WordPress.com e follow.it feitas pelo Claude no Chrome da autora, com autorização dela; criação de contas, instalação do app giscus e reivindicação feitas pela própria autora.

## Migração — passos

1. [x] Repositório público.
2. [x] GitHub Pages com fonte GitHub Actions.
3. [x] Conteúdo, visual e imagens espelhados.
4. [x] PIX, comentários (giscus), assinatura (follow.it) no site.
5. [x] Autora aprovou (05/12/2026).
6. [~] DNS apontado (05/12/2026). **Falta**: confirmar que emancipamundos.com abre o site novo e marcar **"Impor HTTPS"** em Settings → Pages.
7. [ ] follow.it: clicar no link de reivindicação do e-mail; importar os 5 assinantes.
8. [ ] Avisar a pessoa do plano pago do WordPress sobre o PIX.
9. [ ] Cloudflare Web Analytics (opcional).

## Como publicar um texto novo (a partir de agora)

- Enviar o texto aqui no projeto; o Claude acrescenta ao gerador e publica (o GitHub publica sozinho em ~1 minuto).

## Pendências

- [ ] Capa do ensaio "O rap que ensina", no traço fino das demais capas.
- [ ] **Google Search Console**: cadastrar com a conta Google pessoal (nunca a institucional) e enviar o sitemap.
- [ ] **Nome da marca do site** (FPTUTU × Emancipa Mundos): decidir; no site novo o título usado é "Tuany Flesch Pereira".
- [ ] Salvar mensagens importantes da caixa saudecultura@tutupereira.com.br antes de 26/12/2026.
- [ ] Antes de 26/08/2027: decidir se renova tutupereira.com.br.
- [ ] Gravatar da conta (capacete): trocar em gravatar.com, se desejar.
