# Redesign do portfólio: direção "Topografia"

Data: 2026-12-01 · Status: aprovado por Guilherme em 2026-12-01

## Intenção e porquê

O portfólio (Django 5, deploy na Vercel + Aiven Postgres) está desatualizado e com cara de site gerado por IA. Ele mostra projetos antigos, esconde os três produtos em produção e não tem experiência. O visual é fundo navy com halos azuis, cards iguais com glow, glassmorphism na barra e um ponto verde pulsante.

O público são recrutadores e tech leads que avaliam Guilherme para estágio ou vaga júnior em back-end Python + IA aplicada. Pela pesquisa (`reports/Vícios de design de IA.md`), eles olham o site por segundos e depois vão para GitHub, demo e README. O site precisa:

1. provar em segundos que ele põe sistemas em produção;
2. mostrar técnica de web design sofisticada, porque o próprio site é uma peça do portfólio;
3. não ter nenhum dos vícios de design de IA catalogados no relatório.

Guilherme escolheu a direção **A — Topografia** entre os protótipos (`.superpowers/brainstorm/*/content/proto-a.html`). Ele pediu o site "bem completo, com vídeos, prints e tudo mais".

## Objetivos

- Home com hero de shader GLSL próprio, projetos em destaque em painéis que empilham, arquivo de projetos, experiência e contato.
- Cada projeto em destaque com vídeo de demo, prints, números e diagrama de arquitetura interativo.
- Todo o conteúdo editável pelo admin do Django: projetos, mídias, números, diagrama, experiência e skills.
- Conteúdo atualizado a partir do currículo 2026 e do GitHub (`guialmm`).
- Guialm Software apresentada como o guarda-chuva de todos os projetos atuais.
- Manter as funcionalidades atuais: admin, listagem e detalhe de projetos, página de stack, formulário de contato que salva em `Message`.

## Não-objetivos

- Tema claro. O site é só escuro, decisão do Guilherme. O botão de tema e todo o CSS `[data-theme="light"]` saem.
- Blog. O app `apps.blog` segue instalado e sem rotas, sem mudanças.
- Envio de e-mail no contato (hoje o backend é console). Fica como está.
- Internacionalização. O site é só em português.

## Anti-objetivos

Se qualquer um destes acontecer, o redesign falhou, mesmo funcionando:

- Gradiente decorativo de fundo, halo radial, glow ou sombra colorida, glassmorphism, texto em gradiente, ponto pulsante, badge em pílula acima do título, grade de cards idênticos com ícone, faixa de "stats" inventados.
- Conteúdo invisível sem JavaScript, ou animação que ignore `prefers-reduced-motion`.
- Fontes da lista "de LLM" (Inter, Geist, Space Grotesk, Instrument Serif, Syne, Fraunces).
- Números que não vêm do currículo ou de dado real. Se não houver número, não há número.
- Site lento: o shader não pode travar a rolagem nem rodar fora da tela.

## Restrições

- **Vercel:** uploads do admin (`ImageField`, `MEDIA_ROOT`) não persistem entre deploys. Toda mídia de projeto (vídeo e print) é arquivo estático versionado em `static/media/projects/<slug>/`, servido pelo whitenoise/rota `/static/`. O admin guarda o **caminho** do arquivo, não um upload.
- **Tamanho:** vídeos em MP4 H.264 sem áudio, até ~4 MB cada, com `poster` (primeiro quadro em WebP). Os atuais: `navalha-demo.mp4` (3,4 MB) e `vitrine-demo.mp4` (1,0 MB), em `~/VSCODEPROJECTS/linkedin/`.
- **Sem dependências novas de front-end.** CSS e JS escritos à mão, sem framework e sem build de JS. Python: só o que o Django já tem.
- **Banco de produção é Postgres:** `order` usa `PositiveIntegerField` (já houve bug com `-1`), migrations precisam rodar no Postgres.
- As 5 correções de acessibilidade já aplicadas (menu no celular, largura da home, conteúdo visível sem JS, `:focus-visible`, contraste) continuam valendo no novo CSS.

## Abordagens consideradas

1. **Tudo editável no admin (escolhida).** `Project` ganha campos de números, diagrama (JSON), ano e organização. Novo modelo `ProjectMedia` (vídeo/print) em inline no admin e novo modelo `Experience`. O SVG do diagrama é gerado a partir do JSON.
   - Ganho: projeto novo entra pelo admin, completo, sem mexer em código. O site segue sendo um CMS de verdade.
   - Custo: migrations e edição de JSON no admin.
2. **Conteúdo rico escrito nos templates.** É mais rápido e dá controle total do desenho, mas o admin deixa de servir para os projetos principais. Descartada porque contraria "ter todas as funcionalidades".
3. **Meio-termo:** dados no banco, diagramas em SVG à mão por slug. Descartada porque projeto novo ficaria sem diagrama até alguém codar um.

Guilherme pediu a recomendação e aceitou a 1, com o acréscimo de `ProjectMedia` para vídeos e prints.

## Decisões do Guilherme

- Direção visual A (Topografia), só escura.
- Acento proposto: o laranja-ferrugem do ponto da logo Guialm (proposta do Claude, não houve objeção).
- A Guialm Software é o guarda-chuva de todos os projetos atuais, inclusive os de portfólio sem receita.
- Vídeos, prints e o máximo de material real.
- O efeito de cursor líquido (`static/js/liquid-reveal.js`, não commitado) sai; o shader toma o lugar.

## Design

### Identidade visual

- **Cores (tokens OKLCH em `:root`):**
  - `--bg`: grafite quente, perto do fundo da logo Guialm (ex.: `oklch(17% 0.006 60)`).
  - `--bg-2`: um passo mais claro, para os painéis.
  - `--line`: linhas finas de 1 px.
  - `--text`: off-white quente da logo.
  - `--dim`: secundário, com contraste ≥ 4,5:1 sobre `--bg` e `--bg-2`.
  - `--accent`: o ferrugem do ponto da logo, ajustado para ter ≥ 4,5:1 quando usado em texto.
  - Nenhuma outra cor.
- **Tipografia:** Schibsted Grotesk (variável 400–900) para texto e títulos e IBM Plex Mono para metadados. As duas são auto-hospedadas em `static/fonts/` (woff2, licença OFL), sem Google Fonts em produção. Escala fluida com `clamp()`, `text-wrap: balance` nos títulos e `pretty` nos parágrafos, e medida máxima de ~60ch.
- **Marca:** o "g." da Guialm aparece discreto: favicon, rodapé e uma etiqueta `guialm.` nos painéis de projetos com `org = guialm`. O nome do site continua "Guilherme Almeida".

### Páginas

**`/` — Home** (substitui o "hub" de 3 cards):

1. **Barra fixa:** nome à esquerda; Trabalho · Experiência · Contato à direita. No celular, a mesma solução de segunda linha que já existe. Sem botão de tema.
2. **Hero, com 100 vh no desktop:**
   - Canvas com o shader de curvas de nível (ver "Shader"), coordenadas de Santa Rita do Sapucaí e o nome em duas linhas com revelação por linha.
   - Um parágrafo de apresentação (back-end Python + IA em produção, INATEL, ex-Huawei, procurando estágio).
   - Links GitHub · LinkedIn · currículo.
3. **Trabalho selecionado:** um painel por projeto com `is_featured = True`, ordenados por `order`. Cada painel tem:
   - Lado de texto: índice, ano e tipo; título; descrição; até 3 números (`metrics`); links código, demo, artigo e "ver projeto".
   - Lado visual: a primeira mídia do projeto (vídeo em loop mudo com `poster`, ou print). Abaixo dela, o diagrama interativo, se houver.
   - Os painéis são `position: sticky` e recuam ao sair da tela com `animation-timeline: view()` dentro de `@supports`. Sem suporte, rolam normalmente.
   - Abaixo de 820 px os painéis deixam de ser sticky e viram blocos em coluna.
4. **Arquivo:** os projetos não destacados, numa lista de linhas finas (ano | nome | uma linha | stack), cada um levando ao detalhe.
5. **Experiência:** linha do tempo a partir de `Experience`, com o título da seção fixo à esquerda no desktop. A Guialm vem primeiro, com a lista dos projetos ligados a ela.
6. **Contato curto:** frase, e-mail e link para `/contato/`.

**`/projetos/`:** índice completo em tabela/lista com filtro por categoria. Só aparecem categorias que têm projeto, o que corrige o filtro "Outro" vazio. Sem cards.

**`/projetos/<slug>/` — estudo de caso:**
- Topo: título, uma linha, ano, organização, status, botões (código, demo, artigo) e stack em texto mono.
- Galeria de mídias em ordem, cada uma com legenda. Vídeos com controles; prints clicáveis para ver ampliados num `<dialog>` nativo.
- Números e diagrama interativo.
- Texto longo (`long_description`), renderizado com `linebreaks`.
- Navegação "← anterior · próximo →" com nomes, no lugar das siglas ET/OL/DG.

**`/stack/`:** skills agrupadas por categoria em listas simples. Sai a faixa "19+ / 3+ / 5+".

**`/contato/`:** mesmo formulário e mesma `Message`, com o novo visual.

**404:** template `404.html` no estilo do site. Hoje aparece a página crua do servidor.

### Shader

- Vem do `proto-a.html`, extraído para `static/js/topo.js`: WebGL 1, fbm com distorção de domínio, linhas de nível com `fwidth` (extensão `OES_standard_derivatives`) e curva "mestra" a cada 5 no acento, mais forte perto do cursor.
- Desempenho:
  - DPR limitado a 1,5;
  - renderiza só quando o canvas está visível (IntersectionObserver);
  - pausa com `visibilitychange`;
  - cursor suavizado (lerp).
- Com `prefers-reduced-motion`, desenha um único quadro estático.
- Sem WebGL, o hero fica com o fundo liso `--bg`. O conteúdo nunca depende do canvas.

### Diagrama interativo

- `Project.architecture` é um JSON: lista ordenada de blocos `{"label": "FastAPI", "detail": "tool calls: agendar · remarcar · cancelar"}`.
- Uma template tag (`{% arch_diagram project %}`) gera o SVG: blocos em linha, setas entre eles e um `<output>` que mostra o `detail` do bloco ativo.
- Passar o mouse ou dar foco (Tab) num bloco acende o caminho até ele, com tracejado animado. Cada bloco tem `tabindex="0"` e `aria-label`.
- No celular, os blocos quebram em duas linhas ou o SVG ganha rolagem horizontal; a decisão fica com o construtor.

### Modelo de dados

Mudanças em `apps/portfolio/models.py`:

- **`Project`** ganha:
  - `year` (`PositiveSmallIntegerField`);
  - `org` (choices: `guialm`, `inatel`, `pessoal`; padrão `guialm`);
  - `metrics` (`JSONField`, default `list`, formato `[{"label": "latência/resposta", "value": "~1,3 s"}]`, no máximo 3 exibidos);
  - `architecture` (`JSONField`, default `list`, formato acima).
- O campo `image` fica sem uso no template (não persiste na Vercel). Remover só se nada depender dele.
- **`ProjectMedia`** (novo):
  - `project` (FK, `related_name="media"`);
  - `kind` (`video` | `image`);
  - `path` (CharField, caminho relativo a `static/`, ex.: `media/projects/navalha/demo.mp4`);
  - `poster` (CharField opcional);
  - `caption`;
  - `order`.
  - Inline tabular no admin de `Project`.
  - Validação: o arquivo precisa existir via `finders.find(path)`, com mensagem clara se não existir.
- **`Experience`** (novo): `org`, `role`, `start`, `end` (nulo = atual), `summary`, `order` e M2M opcional com `Project` para listar os projetos da Guialm. Admin com `list_editable` em `order`.
- **`Skill`:** sem mudança.

### Conteúdo inicial (fixture)

Atualizar `apps/portfolio/fixtures/initial_data.json` a partir do currículo 2026 e do GitHub:

- **Destaques, nesta ordem:**
  1. Navalha
  2. Loja Lince (cliente)
  3. Sexto Homem
  4. Vitrine
  5. EyeGuideAI (IC, com artigo)
  6. Sonar (finalizado; demo `https://sonar-vagas.vercel.app`, prints em `~/VSCODEPROJECTS/linkedin/sonar/`)
  7. Carteira (Java/Spring)
- **Arquivo:** Olist E-Commerce Analytics, HateBR NLP, DrowsyGuard, TaskFlow, RepQuest, RepSquad, Pomoflow, VirtualCalculator, Facial Landmark e Portfolio Django. As descrições vêm dos READMEs/descrições do GitHub.
- **Experiência:** Guialm Software (fundador/dev full stack, jan/2026–hoje, loja para cliente pagante + produtos próprios), Huawei (estágio, ago/2025–jan/2026), INATEL (IC, ago/2024–ago/2025).
- **Mídias iniciais:** os dois vídeos existentes. Prints de cada projeto em produção serão capturados das demos públicas (navalha1.vercel.app, sextohomem.vercel.app, vitrine-phi-nine.vercel.app) e revisados pelo Guilherme.
- **Diagramas iniciais:** Navalha, Sexto Homem, Vitrine e EyeGuideAI, com os blocos do protótipo e do currículo.

### O que sai

- `.bg-decor`, halos, `--accent-glow`, todas as `box-shadow` com glow, `backdrop-filter` da barra, `.status-dot` pulsante e os cards do hub.
- O botão e o JS de tema, e todo o CSS do tema claro.
- `static/js/liquid-reveal.js` e o `<script>` dele em `base.html`.
- O Google Fonts no `<head>`, trocado por fontes locais.
- O rodapé "© 2025", que passa a mostrar o ano atual via `{% now "Y" %}`.

### Movimento (regras)

- Uma única sequência de entrada no hero. Sem fade-up em toda seção.
- Hover e foco: até 300 ms, ease-out, só `transform`/`opacity`/peso de fonte.
- Tudo dentro de `@media (prefers-reduced-motion: no-preference)` ou anulado no bloco `reduce`, que já existe.
- O conteúdo começa visível. Animação de entrada só é aplicada com a classe `js` no `<html>`, que já existe.

### Testes e verificação

- Testes Django (`apps/portfolio/tests.py`, hoje inexistente):
  - todas as páginas respondem 200;
  - o detalhe dá 404 para slug inexistente;
  - o POST do contato cria `Message`;
  - a tag do diagrama gera SVG com N blocos;
  - `ProjectMedia` rejeita caminho inexistente;
  - a fixture carrega sem erro.
- Rodar as migrations num Postgres local ou de teste, além do SQLite.
- Verificação visual no navegador em 375, 768 e 1440 px, navegação por teclado e reduced-motion. Contraste medido de `--dim` e `--accent` sobre os dois fundos.
- `collectstatic` com `CompressedManifestStaticFilesStorage` precisa passar, incluindo fontes e vídeos.

## Decisões do Claude (após a revisão do construtor)

Guilherme pode corrigir qualquer uma destas.

- **Ponto de partida.** As 5 correções de acessibilidade ainda não estão commitadas e dividem arquivos com o efeito líquido. O primeiro passo do plano é:
  1. tirar o efeito líquido (o `<script>` em `base.html`, o bloco `.liquid-reveal` no CSS e o arquivo `static/js/liquid-reveal.js`);
  2. commitar só as 5 correções, como linha de base, na branch atual (`cursor-liquid-reveal`, conforme Guilherme escolheu);
  3. seguir com o redesign em commits por etapa.
- **Conteúdo em produção.** O deploy na Vercel roda só `collectstatic`; `migrate` e `loaddata` são feitos à mão contra o Aiven, como diz o README. Para não sobrescrever edições feitas no admin, o conteúdo novo entra por um comando idempotente (`python manage.py sync_portfolio`). Ele faz upsert por `slug` (projetos), `(org, role)` (experiência) e `(project, path)` (mídias). O `loaddata` com pks fixas deixa de ser usado em produção. O README é atualizado com a sequência `migrate` + `sync_portfolio`.
- **Validação de `ProjectMedia.path`.** Usa `django.contrib.staticfiles.finders.find`. Se não encontrar, por exemplo dentro da function da Vercel, onde `static/` pode não estar, o admin mostra um **aviso** em vez de bloquear o salvamento. O template ignora mídias cujo arquivo não existe no manifest (`staticfiles_storage.exists`).
- **Painel de destaque sem mídia.** Um projeto só entra nos destaques se tiver ao menos uma mídia **ou** um diagrama. Sem mídia, o lado visual mostra o diagrama em tamanho grande. Por isso:
  - Carteira ganha um diagrama (cliente → API Spring → livro-razão de partidas dobradas → Postgres, com o detalhe "transferência idempotente sob concorrência");
  - EyeGuideAI fica com o diagrama (webcam → OpenCV → rede própria → cursor) e, se Guilherme tiver, um vídeo da apresentação;
  - Sonar está finalizado (corrigido pelo Guilherme). Entra nos destaques com os 3 prints que já existem (início, resultados, "por que encaixa") e com a demo no ar.
- **Projeto privado no arquivo.** Aparece sem link de código, com a etiqueta "código privado". HalcyonShaders **não** entra no site (decisão do Guilherme). Os repositórios com nome diferente do título são mapeados assim: Eye Tracking/EyeGuideAI → `ic-eyetracking`; Facial Landmark → `FacialLandmark`.
- **RepQuest e RepSquad são projetos diferentes** (confirmado por Guilherme).
  - RepQuest → `github.com/C14-INATEL/RepQuest`: repositório da turma, feito em equipe, um gerenciador de repúblicas estudantis.
  - RepSquad → `github.com/guialmm/repsquad`: app de treino feito em trio, com Expo + FastAPI.
  - Os dois entram no arquivo como itens separados, com a etiqueta "em equipe".

## Respostas do Guilherme às questões em aberto

- **Loja da cliente (Lince):**
  - Entra como projeto em destaque, em segundo lugar logo após o Navalha, com `org = guialm` e a etiqueta "cliente".
  - Não tem link de código (repositório `guialmm/lince-loja` privado). O link de demo é `https://lince-loja.vercel.app`.
  - Guilherme autorizou mostrar prints. Eles são capturados da loja no ar.
  - É a única prova de trabalho pago, então a experiência na Guialm cita a loja primeiro.
- **Currículo:**
  - Criar uma versão do PDF **sem o telefone** e publicar em `static/cv/guilherme-almeida-curriculo.pdf`. O link "currículo" do topo e do contato aponta para ele.
  - O original (`~/Downloads/Curriculo_Guilherme_Almeida_2026.pdf`) fica intocado.
  - A versão nova é conferida (extrair o texto e buscar o número) antes de ir para o repositório.
- **Banco de produção:** não há nada a preservar. O conteúdo pode ser recriado do zero. O `sync_portfolio` continua sendo o caminho para carregar conteúdo, por ser idempotente e servir para atualizações futuras, mas na primeira carga ele pode apagar os projetos antigos que saíram do site.

## O que fica a cargo do construtor

- Valores exatos dos tokens OKLCH, respeitando os contrastes acima.
- Como o diagrama se adapta ao celular.
- Estrutura interna do CSS (um arquivo reescrito ou dividido), desde que sem build.
- Nomes de classes e organização dos templates parciais.
- Texto final de cada descrição, fiel ao currículo e aos READMEs, sem números inventados.
