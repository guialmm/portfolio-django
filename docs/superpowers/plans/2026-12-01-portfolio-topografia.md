# Portfólio "Topografia" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Redesenhar o portfólio Django na direção "Topografia": escuro, shader GLSL no hero, projetos em painéis com vídeo, prints, números e diagrama interativo. Todo o conteúdo editável no admin e atualizado pelo currículo 2026.

**Architecture:** Os modelos `Project`, `ProjectMedia` e `Experience` alimentam templates Django com CSS e JS escritos à mão, sem build. As mídias são arquivos estáticos versionados, porque a Vercel não persiste uploads. O conteúdo entra por um comando idempotente, `sync_portfolio`, que lê `apps/portfolio/content.py`.

**Tech Stack:** Django 5.1+, Python 3.12, whitenoise (`CompressedManifestStaticFilesStorage`), Postgres (Aiven) em produção e SQLite em dev, WebGL 1, CSS com `animation-timeline`.

**Spec:** `docs/superpowers/specs/2026-12-01-portfolio-topografia-design.md` (ler inteiro antes de começar). O protótipo de referência visual é `.superpowers/brainstorm/67222-1796098535/content/proto-a.html`.

## Global Constraints

- Site só escuro. Nenhum `[data-theme="light"]`, nenhum botão de tema.
- Proibido: gradiente decorativo, halo radial, glow ou `box-shadow` colorida, `backdrop-filter`, texto em gradiente, ponto pulsante, pílula acima do título, grade de cards idênticos, faixa de stats inventados.
- Proibido usar as fontes Inter, Geist, Space Grotesk, Instrument Serif, Syne e Fraunces. Usar Schibsted Grotesk (variável 400–900) e IBM Plex Mono, auto-hospedadas em `static/fonts/` em woff2. Nada de Google Fonts em produção.
- Cores só por tokens OKLCH em `:root`: `--bg`, `--bg-2`, `--line`, `--text`, `--dim`, `--accent`. O acento é o ferrugem da logo Guialm. `--dim`, e `--accent` quando usado como texto, precisam de contraste ≥ 4,5:1 sobre `--bg` e `--bg-2`.
- O conteúdo começa visível. Animação de entrada só sob `html.js`, e tudo anulado em `prefers-reduced-motion: reduce`.
- Hover e foco: ≤ 300 ms, ease-out, só `transform`, `opacity` ou peso de fonte. Uma única sequência de entrada, no hero.
- Sem dependências novas de front-end nem em `requirements.txt`. Ferramentas de mídia (ffmpeg, cwebp, Chrome headless, PyMuPDF) rodam só localmente, fora do projeto.
- Mídia de projeto mora em `static/media/projects/<slug>/`. Vídeo MP4 H.264 sem áudio, até ~4 MB, com `poster` WebP.
- `order` e campos numéricos usam `Positive*Field`, porque o Postgres rejeita negativos.
- Nenhum número que não venha do currículo ou de dado real.
- Manter as 5 correções de acessibilidade: menu de segunda linha no celular, sem estilo inline na grade, `:focus-visible`, contraste e conteúdo visível sem JS.
- Texto do site em português do Brasil.

## Review Focus

1. **Projeto marcado `is_featured` sem mídia e sem diagrama:** deve ir para o arquivo, não virar um painel vazio. O teste fica na Task 6.
2. **`ProjectMedia.path` apontando para um arquivo que não está no manifest:** com `ManifestStaticFilesStorage`, `{% static %}` lança `ValueError`. A página deve ignorar essa mídia e responder 200. Os testes ficam nas Tasks 6 e 7.
3. **`architecture` malformado vindo do admin** (dict em vez de lista, item sem `label`, string solta): o diagrama não aparece e a página não quebra. O teste fica na Task 2.
4. **Título ou rótulo longo no celular (375 px):** sem rolagem horizontal na página. A verificação visual fica na Task 9.
5. **Navegador sem WebGL ou com movimento reduzido:** o hero continua legível, com nome e texto visíveis, e o shader não roda em loop. A verificação fica na Task 9 e o teste de template na Task 6.

---

### Task 0: Linha de base

**Files:**
- Modify: `templates/base.html` (remover `<script src="{% static 'js/liquid-reveal.js' %}" defer>`)
- Modify: `static/css/styles.css` (remover o bloco `/* ── Cursor liquid reveal ── */` e as duas regras `[data-theme="light"] .liquid-reveal`)
- Delete: `static/js/liquid-reveal.js`
- Modify: `.gitignore` (garantir `.superpowers/`, `research_notes/`)

- [ ] **Step 1:** Fazer as remoções acima.
- [ ] **Step 2:** Rodar `grep -rn "liquid" templates static`. Esperado: nenhuma saída.
- [ ] **Step 3:** Rodar `.venv/bin/python manage.py check`. Esperado: `System check identified no issues`.
- [ ] **Step 4:** Commit.

```bash
rm -f static/js/liquid-reveal.js   # nunca foi commitado
git add templates/base.html templates/portfolio/hub.html static/css/styles.css .gitignore docs/superpowers reports
git commit -m "fix(a11y): menu no celular, grade da home, foco visível, contraste e conteúdo sem JS"
```

---

### Task 1: Modelos `Project` (novos campos), `ProjectMedia` e `Experience`

**Files:**
- Modify: `apps/portfolio/models.py`
- Create: `apps/portfolio/migrations/0003_topografia.py` (via `makemigrations`)
- Modify: `apps/portfolio/admin.py`
- Create: `apps/portfolio/tests/__init__.py`, `apps/portfolio/tests/test_models.py`, `apps/portfolio/tests/test_admin.py`

**Interfaces:**
- Produces:
  - `Project.year: PositiveSmallIntegerField(null=True, blank=True)`
  - `Project.org: CharField(choices=ORG_CHOICES, default="guialm")`, com `ORG_CHOICES = [("guialm","Guialm Software"),("inatel","INATEL"),("pessoal","Pessoal")]`
  - `Project.badge: CharField(max_length=40, blank=True)`, para a etiqueta livre: "cliente", "em equipe" ou "código privado"
  - `Project.metrics: JSONField(default=list, blank=True)`
  - `Project.architecture: JSONField(default=list, blank=True)`
  - `Project.visible_media() -> list[ProjectMedia]`: mídias em `order` cujo arquivo existe
  - `Project.has_showcase() -> bool`: `True` se `visible_media()` ou `architecture_nodes()` não estiverem vazios
  - `Project.architecture_nodes() -> list[dict]`: só itens `dict` com `label` string; tudo o que for malformado vira `[]`
  - `Project.metric_items() -> list[dict]`: só itens com `label` e `value`, no máximo 3
  - `ProjectMedia(project FK related_name="media", kind in {"video","image"}, path CharField(255), poster CharField(255, blank), caption CharField(200, blank), order PositiveIntegerField(0))`, com `Meta.ordering=["order"]`, `unique_together=("project","path")` e `file_exists() -> bool`
  - `Experience(org, role, start: DateField, end: DateField|None, summary TextField, order PositiveIntegerField, projects M2M Project blank related_name="experiences")`, com `Meta.ordering=["order","-start"]` e `is_current -> bool`

- [ ] **Step 1: Escrever os testes que falham** (`test_models.py`)

```python
class ProjectHelpersTests(TestCase):
    def setUp(self):
        self.p = Project.objects.create(short_code="NV", title="Navalha", description="x", stack_tags="Python")

    def test_architecture_nodes_ignores_malformed(self):
        for bad in [{"label": "x"}, "texto", [{"detail": "sem label"}], [1, 2], None]:
            self.p.architecture = bad
            self.assertEqual(self.p.architecture_nodes(), [])

    def test_architecture_nodes_keeps_valid(self):
        self.p.architecture = [{"label": "FastAPI", "detail": "tool calls"}, {"label": "Postgres"}]
        self.assertEqual([n["label"] for n in self.p.architecture_nodes()], ["FastAPI", "Postgres"])

    def test_metric_items_caps_at_three_and_drops_incomplete(self):
        self.p.metrics = [{"label": "a", "value": "1"}, {"label": "b"}, {"label": "c", "value": "3"},
                          {"label": "d", "value": "4"}, {"label": "e", "value": "5"}]
        self.assertEqual([m["label"] for m in self.p.metric_items()], ["a", "c", "d"])

    def test_has_showcase_false_without_media_or_diagram(self):
        self.assertFalse(self.p.has_showcase())

    def test_visible_media_skips_missing_file(self):
        ProjectMedia.objects.create(project=self.p, kind="image", path="media/projects/nao-existe.webp")
        self.assertEqual(self.p.visible_media(), [])

    def test_experience_is_current(self):
        e = Experience.objects.create(org="Guialm Software", role="Fundador", start=date(2026, 1, 1), summary="x")
        self.assertTrue(e.is_current)
```

- [ ] **Step 2:** Rodar `.venv/bin/python manage.py test apps.portfolio.tests.test_models -v 2`. Esperado: falha com `ImportError` ou `AttributeError`.
- [ ] **Step 3: Implementar os campos e métodos em `models.py`.** `ProjectMedia.file_exists()` usa `django.contrib.staticfiles.finders.find(self.path)` e, se não achar, `staticfiles_storage.exists(self.path)`. Envolver em `try/except Exception` e devolver `False` em erro. Rodar `.venv/bin/python manage.py makemigrations portfolio -n topografia`.
- [ ] **Step 4: Escrever os testes do admin** (`test_admin.py`). Logar como superusuário, fazer POST no change form de `Project` com uma linha inline de `ProjectMedia` cujo `path` não existe e conferir três coisas:
  - a resposta redireciona (o objeto foi salvo);
  - `ProjectMedia.objects.count() == 1`;
  - a página seguinte contém a mensagem `"Arquivo não encontrado em static/: media/projects/x.webp"`.
- [ ] **Step 5: Implementar o admin.** `ProjectMediaInline(admin.TabularInline)` com `extra=1`. `ProjectAdmin.inlines = [ProjectMediaInline]`, com `list_display` acrescido de `year`, `org` e `badge`. `ProjectAdmin.save_formset` chama `messages.warning(request, f"Arquivo não encontrado em static/: {m.path}")` para cada mídia salva em que `not m.file_exists()`. Registrar `ExperienceAdmin` com `list_display=("org","role","start","end","order")`, `list_editable=("order",)` e `filter_horizontal=("projects",)`.
- [ ] **Step 6:** Rodar `.venv/bin/python manage.py test apps.portfolio -v 2`. Esperado: tudo PASS.
- [ ] **Step 7:** Commit com a mensagem `feat(models): campos de vitrine no Project, ProjectMedia e Experience`.

---

### Task 2: Template tags `arch_diagram` e `metrics`

**Files:**
- Create: `apps/portfolio/templatetags/__init__.py`, `apps/portfolio/templatetags/portfolio_tags.py`
- Create: `templates/portfolio/_arch_diagram.html`, `templates/portfolio/_metrics.html`
- Create: `apps/portfolio/tests/test_tags.py`

**Interfaces:**
- Consumes: `Project.architecture_nodes()`, `Project.metric_items()` (Task 1)
- Produces:
  - `{% load portfolio_tags %}`
  - `{% arch_diagram project size="compact"|"large" %}`, uma inclusion tag que renderiza `_arch_diagram.html` com `nodes`, `uid` (`f"arch-{project.pk}"`), `size`, `width` (`len(nodes)*140 - 40`) e `edges` (lista de `(x1, x2)`)
  - `{% metrics project %}`, que renderiza um `<dl class="metrics">`
  - Marcação que o JS da Task 6 consome:
    - `<svg class="arch" data-arch data-tip="{{uid}}-tip">`
    - cada bloco é `<g class="arch-node" data-reach="{{i}}" data-detail="{{detail}}" tabindex="0" aria-label="{{label}}: {{detail}}">`
    - cada seta é `<path class="arch-flow" data-path="{{i}}">`
    - a saída é `<output id="{{uid}}-tip">`

- [ ] **Step 1: Escrever os testes que falham**

```python
def render(tpl, **ctx):
    return Template("{% load portfolio_tags %}" + tpl).render(Context(ctx))

class ArchDiagramTests(TestCase):
    def test_renders_one_node_per_item(self):
        p = Project(pk=7, title="N", architecture=[{"label": "A", "detail": "a"}, {"label": "B"}, {"label": "C"}])
        html = render("{% arch_diagram p %}", p=p)
        self.assertEqual(html.count('class="arch-node"'), 3)
        self.assertEqual(html.count('class="arch-flow"'), 2)
        self.assertIn('id="arch-7-tip"', html)

    def test_empty_or_malformed_renders_nothing(self):
        for bad in [[], {"label": "x"}, "x"]:
            self.assertEqual(render("{% arch_diagram p %}", p=Project(pk=1, architecture=bad)).strip(), "")

    def test_labels_are_escaped(self):
        p = Project(pk=2, architecture=[{"label": "<script>x</script>"}])
        self.assertNotIn("<script>x", render("{% arch_diagram p %}", p=p))

class MetricsTagTests(TestCase):
    def test_renders_label_value_pairs(self):
        p = Project(metrics=[{"label": "latência/resposta", "value": "~1,3 s"}])
        html = render("{% metrics p %}", p=p)
        self.assertIn("latência/resposta", html); self.assertIn("~1,3 s", html)
```

- [ ] **Step 2:** Rodar os testes. Esperado: FAIL com `TemplateSyntaxError: 'portfolio_tags' is not a registered tag library`.
- [ ] **Step 3: Implementar as tags e os parciais.** Os blocos têm 100×40, com passo de 140 no eixo x e `viewBox="0 0 {{width}} 70"`. Usar a geometria e o JS do `proto-a.html` (seção `svg.arch`), renomeando `.node` para `.arch-node` e `.flow` para `.arch-flow`. Com `size="large"`, os blocos quebram em duas linhas de até 3 quando há 4 ou mais.
- [ ] **Step 4:** Rodar `.venv/bin/python manage.py test apps.portfolio.tests.test_tags -v 2`. Esperado: PASS.
- [ ] **Step 5:** Commit com a mensagem `feat(tags): diagrama de arquitetura e métricas a partir do JSON do projeto`.

---

### Task 3: Arquivos de mídia e currículo sem telefone

Ferramentas: ffmpeg, cwebp e Chrome headless (todos presentes na máquina). Para o PDF, PyMuPDF instalado num venv do scratchpad, nunca no projeto. **Antes de baixar as fontes (Task 5) ou instalar o PyMuPDF, peça permissão ao Guilherme, dizendo o arquivo e a origem.**

**Files:**
- Create: `static/media/projects/navalha/demo.mp4`, `demo.webp`, `print-1.webp`
- Create: `static/media/projects/vitrine/demo.mp4`, `demo.webp`, `print-1.webp`
- Create: `static/media/projects/lince/print-1.webp`, `print-2.webp`, `print-3.webp`
- Create: `static/media/projects/sexto-homem/print-1.webp`
- Create: `static/media/projects/sonar/print-1.webp`, `print-2.webp`, `print-3.webp` (convertidos de `~/VSCODEPROJECTS/linkedin/sonar/sonar-{1-inicio,2-resultados,3-por-que-encaixa}.png`)
- Create: `static/cv/guilherme-almeida-curriculo.pdf`
- Create: `static/img/favicon.png` (de `~/VSCODEPROJECTS/linkedin/guialm-logo.png`, 64×64)

- [ ] **Step 1: Vídeos.** Rodar `ffmpeg -i <origem> -an -c:v libx264 -crf 28 -preset slow -movflags +faststart -vf "scale='min(1280,iw)':-2" demo.mp4` para `~/VSCODEPROJECTS/linkedin/navalha-demo.mp4` e `vitrine-demo.mp4`. Gerar o poster com `ffmpeg -i demo.mp4 -frames:v 1 -f image2pipe -vcodec png - | cwebp -q 80 -o demo.webp -- -`. Verificar com `ls -l`: cada `demo.mp4` deve ter ≤ 4 MB.
- [ ] **Step 2: Prints das demos.** Para cada URL, rodar `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars --window-size=1440,900 --screenshot=/tmp/x.png <url>` e depois `cwebp -q 82 /tmp/x.png -o print-N.webp`. As URLs são navalha1.vercel.app, vitrine-phi-nine.vercel.app, sextohomem.vercel.app e lince-loja.vercel.app (home, uma categoria e um produto). Conferir cada imagem antes de seguir (abrir com Read). Uma tela vazia ou com erro não entra.
- [ ] **Step 3: Currículo.** Num venv do scratchpad, usar PyMuPDF: `page.search_for("(35) 9 8406-8869")` e `add_redact_annot` com o separador " · " seguinte, depois `apply_redactions()` e salvar em `static/cv/guilherme-almeida-curriculo.pdf`. O original não é tocado.
- [ ] **Step 4: Verificar o currículo.** Extrair o texto com PyMuPDF e buscar `8406`, `98406` e `(35)`. Esperado: 0 ocorrências. Abrir o PDF com Read para conferir que o layout continua ok.
- [ ] **Step 5:** Rodar `.venv/bin/python manage.py collectstatic --noinput --dry-run`. Esperado: sem erro.
- [ ] **Step 6: Mostrar os prints ao Guilherme e pedir aprovação** (spec, "Questões em aberto"). Só depois, commit com a mensagem `chore(media): demos, prints, favicon e currículo sem telefone`.

---

### Task 4: Conteúdo e comando `sync_portfolio`

**Files:**
- Create: `apps/portfolio/content.py`
- Create: `apps/portfolio/management/__init__.py`, `apps/portfolio/management/commands/__init__.py`, `apps/portfolio/management/commands/sync_portfolio.py`
- Create: `apps/portfolio/tests/test_sync.py`
- Delete: `apps/portfolio/fixtures/initial_data.json`
- Modify: `README.md` (seções "Rodando localmente" e "Deploy": trocar `loaddata` por `migrate` + `sync_portfolio`)

**Interfaces:**
- Consumes: os modelos da Task 1 e os caminhos de mídia da Task 3
- Produces:
  - `content.PROJECTS: list[dict]`, com as chaves dos campos do `Project` mais `"media": [ {kind, path, poster, caption} ]`
  - `content.EXPERIENCES: list[dict]`, com as chaves do `Experience` mais `"project_slugs": [...]`
  - `content.SKILLS: list[dict]`
  - `python manage.py sync_portfolio [--prune]`

O conteúdo segue a spec, seção "Conteúdo inicial":

- **Destaques** (`is_featured=True`, `order` de 0 a 6): Navalha, Loja Lince (`badge="cliente"`, sem `github_url`, `live_url="https://lince-loja.vercel.app"`), Sexto Homem, Vitrine, EyeGuideAI (`org="inatel"`, `paper_url` vindo do fixture atual), Sonar (`live_url="https://sonar-vagas.vercel.app"`) e Carteira.
- **Arquivo:** Olist E-Commerce Analytics, HateBR NLP, DrowsyGuard, TaskFlow, RepQuest (`github_url="https://github.com/C14-INATEL/RepQuest"`, `badge="em equipe"`), RepSquad (`badge="em equipe"`), Pomoflow, VirtualCalculator, Facial Landmark e Portfolio Django.
- **Fora:** HalcyonShaders.
- **Textos e números:** só do currículo (`~/Downloads/Curriculo_Guilherme_Almeida_2026.pdf`) e das descrições ou READMEs do GitHub (`gh repo view guialmm/<repo>`).
- **Diagramas:** Navalha, Sexto Homem e Vitrine com os blocos do `proto-a.html`. Carteira com cliente → Spring API → razão (partidas dobradas) → Postgres. EyeGuideAI com webcam → OpenCV → rede própria (2.300 imgs) → cursor.
- **Experiências:**
  - Guialm Software: "Fundador · desenvolvedor full stack", desde 2026-01, com todos os projetos `org="guialm"` e o summary citando primeiro a loja da cliente.
  - Huawei: "Estagiário", 2025-08 a 2026-01.
  - INATEL: "Bolsista de Iniciação Científica · CS&I Lab / WAI Lab", 2024-08 a 2025-08, com EyeGuideAI.
- **Skills:** as do currículo, seção "Habilidades", nas categorias já existentes.

- [ ] **Step 1: Escrever os testes que falham**

```python
class SyncTests(TestCase):
    def test_creates_everything(self):
        call_command("sync_portfolio")
        self.assertEqual(Project.objects.count(), len(content.PROJECTS))
        self.assertEqual(Experience.objects.count(), len(content.EXPERIENCES))
        self.assertTrue(Project.objects.get(slug="navalha").media.exists())

    def test_idempotent(self):
        call_command("sync_portfolio"); call_command("sync_portfolio")
        self.assertEqual(Project.objects.count(), len(content.PROJECTS))
        self.assertEqual(ProjectMedia.objects.filter(project__slug="navalha").count(),
                         len(next(p for p in content.PROJECTS if p["slug"] == "navalha")["media"]))

    def test_prune_removes_projects_not_in_content(self):
        Project.objects.create(short_code="OLD", title="Antigo", slug="antigo", description="x", stack_tags="x")
        call_command("sync_portfolio", "--prune")
        self.assertFalse(Project.objects.filter(slug="antigo").exists())

    def test_without_prune_keeps_extra_projects(self):
        Project.objects.create(short_code="OLD", title="Antigo", slug="antigo", description="x", stack_tags="x")
        call_command("sync_portfolio")
        self.assertTrue(Project.objects.filter(slug="antigo").exists())

    def test_every_featured_project_has_showcase(self):
        call_command("sync_portfolio")
        for p in Project.objects.filter(is_featured=True):
            self.assertTrue(p.architecture_nodes() or p.media.exists(), p.slug)

    def test_halcyon_absent(self):
        self.assertNotIn("halcyon-shaders", [p["slug"] for p in content.PROJECTS])
```

- [ ] **Step 2:** Rodar `.venv/bin/python manage.py test apps.portfolio.tests.test_sync -v 2`. Esperado: FAIL.
- [ ] **Step 3: Implementar `content.py` e o comando.**
  - Projetos: `update_or_create` por `slug`.
  - Mídias: `update_or_create` por `(project, path)`, apagando as mídias do projeto que não estão no conteúdo.
  - Experiências: `update_or_create` por `(org, role)`, com `projects.set(...)`.
  - Skills: `update_or_create` por `(name, category)`.
  - `--prune`: apaga `Project`, `Experience` e `Skill` cujas chaves não estão no conteúdo.
  - Tudo dentro de `transaction.atomic()`, terminando com o resumo `"projetos: N, mídias: N, experiências: N, skills: N"`.
- [ ] **Step 4:** Rodar os testes. Esperado: PASS. Depois rodar `.venv/bin/python manage.py sync_portfolio --prune` no SQLite local. Esperado: o resumo, sem erro.
- [ ] **Step 5:** Commit com a mensagem `feat(content): conteúdo do currículo 2026 e comando sync_portfolio`.

---

### Task 5: Sistema visual e `base.html`

**Files:**
- Rewrite: `static/css/styles.css`. Pode ser dividido em `static/css/base.css` (tokens, reset, tipografia, barra, rodapé), `home.css` e `pages.css`, carregados por `{% block extra_css %}`. Sem build.
- Create: `static/fonts/SchibstedGrotesk-Variable.woff2`, `static/fonts/IBMPlexMono-Regular.woff2`, `IBMPlexMono-Medium.woff2`, `static/fonts/OFL.txt`
- Modify: `templates/base.html`
- Create: `templates/404.html`
- Modify: `static/js/main.js` (remover o bloco de tema; manter o reveal e o link ativo)
- Create: `apps/portfolio/tests/test_base.py`

**Interfaces:**
- Produces:
  - Tokens CSS: `--bg`, `--bg-2`, `--line`, `--text`, `--dim`, `--accent`, `--mono`, `--sans`, `--ease`
  - `--step--1` a `--step-5` (escala fluida com `clamp`)
  - Classes de layout: `.wrap` (largura máxima mais o padding lateral atual de 32/20 px), `.mono`, `.sec-head`
  - Blocos de template mantidos: `title`, `meta_description`, `extra_css`, `content`, `extra_js`, mais `{% block body_class %}`

- [ ] **Step 1: Escrever os testes que falham**

```python
class BaseTemplateTests(TestCase):
    def test_no_theme_toggle_or_google_fonts(self):
        html = self.client.get("/").content.decode()
        for banned in ["themeToggle", "fonts.googleapis.com", "data-theme", "liquid-reveal", "bg-decor"]:
            self.assertNotIn(banned, html)

    def test_js_class_set_before_css(self):
        html = self.client.get("/").content.decode()
        self.assertLess(html.index("classList.add('js')"), html.index("stylesheet"))

    def test_footer_year_is_current(self):
        self.assertIn(str(date.today().year), self.client.get("/").content.decode())

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
    def test_custom_404(self):
        r = self.client.get("/nao-existe/")
        self.assertEqual(r.status_code, 404)
        self.assertIn("Guilherme Almeida", r.content.decode())
```

- [ ] **Step 2:** Rodar os testes. Esperado: FAIL.
- [ ] **Step 3: Baixar as fontes** com a permissão do Guilherme: Schibsted Grotesk e IBM Plex Mono do repositório oficial no GitHub (`google/fonts`, pastas `ofl/schibstedgrotesk` e `ofl/ibmplexmono`). Converter para woff2 se vierem em TTF (`woff2_compress`, ou via `fonttools` no venv do scratchpad). Copiar `OFL.txt`.
- [ ] **Step 4: Escrever o CSS e o `base.html`.**
  - Escolher os valores OKLCH a partir da logo (fundo `#1C1917`-ish, texto off-white, ponto ferrugem) e medir os contrastes com um script.
  - Barra: sem blur, fundo `--bg` sólido e linha de 1 px.
  - Rodapé: `{% now "Y" %}` e o "g." da Guialm.
  - Favicon em `static/img/favicon.png`.
  - Portar do CSS atual as 5 correções de acessibilidade: o menu em segunda linha ≤ 860 px, `:focus-visible`, o bloco reduced-motion e `.js .reveal`.
  - `404.html` estende `base.html`, diz "Página não encontrada" e tem link para `/`.
- [ ] **Step 5:** Rodar `.venv/bin/python manage.py test apps.portfolio -v 2`. Esperado: PASS. As páginas antigas podem ficar sem estilo até as Tasks 6 a 8.
- [ ] **Step 6:** Commit com a mensagem `feat(ui): sistema visual escuro, fontes locais, sem tema claro`.

---

### Task 6: Home (hero com shader, destaques, arquivo, experiência e contato)

**Files:**
- Modify: `apps/portfolio/views.py` (`hub` → `home`; nome de URL `home` mantido)
- Rewrite: `templates/portfolio/hub.html` → renomear para `templates/portfolio/home.html`
- Create: `templates/portfolio/_panel.html`, `templates/portfolio/_media.html`
- Create: `static/js/topo.js` (o shader do `proto-a.html` com os ajustes abaixo), `static/js/arch.js` (o JS dos diagramas do `proto-a.html`, usando os seletores da Task 2)
- Create: `apps/portfolio/tests/test_views_home.py`

**Interfaces:**
- Consumes:
  - `Project.has_showcase()`, `visible_media()`, `metric_items()` (Task 1)
  - `{% arch_diagram %}`, `{% metrics %}` (Task 2)
- Produces:
  - Contexto de `home`: `featured: list[Project]` (`is_featured` e `has_showcase()`, em `order`), `archive: list[Project]` (o restante, por `-year`, `order`), `experiences: QuerySet[Experience]`
  - `_media.html` recebe `media` e `autoplay: bool`, e renderiza `<video muted loop playsinline preload="metadata" poster>` (com `autoplay` só se pedido) ou `<img loading="lazy" decoding="async" alt="{{caption}}">`

- [ ] **Step 1: Escrever os testes que falham**

```python
class HomeViewTests(TestCase):
    def setUp(self):
        call_command("sync_portfolio")

    def test_ok_and_sections(self):
        html = self.client.get("/").content.decode()
        for s in ['id="trabalho"', 'id="experiencia"', 'id="contato"', "Navalha", "Huawei", "/static/cv/guilherme-almeida-curriculo.pdf"]:
            self.assertIn(s, html)

    def test_featured_without_showcase_goes_to_archive(self):
        p = Project.objects.create(short_code="Z", title="Zeta", slug="zeta", description="x", stack_tags="x", is_featured=True)
        r = self.client.get("/")
        self.assertNotIn(p, r.context["featured"]); self.assertIn(p, r.context["archive"])

    def test_missing_media_file_does_not_break_page(self):
        nav = Project.objects.get(slug="navalha")
        ProjectMedia.objects.create(project=nav, kind="image", path="media/projects/navalha/sumiu.webp", order=0)
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_hero_text_present_without_js(self):
        html = self.client.get("/").content.decode()
        self.assertNotIn('style="opacity:0', html.replace(" ", ""))
        self.assertIn("Guilherme", html)
```

- [ ] **Step 2:** Rodar os testes. Esperado: FAIL.
- [ ] **Step 3: Implementar a view e os templates.** A estrutura segue a spec, seção "Páginas → `/`". Os painéis usam `position: sticky` e `animation-timeline: view()` dentro de `@supports`, sem sticky ≤ 820 px. A etiqueta `guialm.` aparece nos painéis com `org="guialm"`, e `badge` aparece ao lado do índice. Só a primeira mídia de cada painel recebe `autoplay`. O `<canvas>` vai com `aria-hidden="true"` e `<noscript>` não é necessário (fundo `--bg`).
- [ ] **Step 4: Ajustar o `topo.js` a partir do protótipo:**
  - pausar com `document.visibilitychange`;
  - sem WebGL, `return` sem erro;
  - com reduced-motion, desenhar um único quadro e parar o loop;
  - usar `--accent` lido via `getComputedStyle` e convertido em uniform `vec3`;
  - DPR ≤ 1,5;
  - IntersectionObserver.
- [ ] **Step 5:** Rodar `.venv/bin/python manage.py test apps.portfolio -v 2`. Esperado: PASS.
- [ ] **Step 6:** Commit com a mensagem `feat(home): hero com shader, painéis de destaque, arquivo e experiência`.

---

### Task 7: Lista e detalhe de projetos

**Files:**
- Modify: `apps/portfolio/views.py` (`project_list`, `project_detail`)
- Rewrite: `templates/portfolio/project_list.html`, `templates/portfolio/project_detail.html`
- Create: `static/js/lightbox.js` (abrir um print num `<dialog>` nativo; fechar com Esc, clique fora ou botão)
- Create: `apps/portfolio/tests/test_views_projects.py`

**Interfaces:**
- Consumes: `_media.html` (Task 6), tags da Task 2, `visible_media()`
- Produces:
  - Contexto de `project_list`: `projects`, `categories` (só as choices com ao menos um projeto), `active_cat`
  - Contexto de `project_detail`: `project`, `media` (`visible_media()`), `prev_project`, `next_project` (vizinhos pela ordem de `Project.objects.all()`, `None` nas pontas)

- [ ] **Step 1: Escrever os testes que falham**

```python
class ProjectPagesTests(TestCase):
    def setUp(self):
        call_command("sync_portfolio")

    def test_list_only_shows_categories_with_projects(self):
        cats = [c for c, _ in self.client.get("/projetos/").context["categories"]]
        for c in cats:
            self.assertTrue(Project.objects.filter(category=c).exists())

    def test_detail_404_for_unknown_slug(self):
        self.assertEqual(self.client.get("/projetos/nao-existe/").status_code, 404)

    def test_detail_prev_next(self):
        first = Project.objects.first(); r = self.client.get(f"/projetos/{first.slug}/")
        self.assertIsNone(r.context["prev_project"]); self.assertIsNotNone(r.context["next_project"])

    def test_detail_skips_missing_media(self):
        p = Project.objects.get(slug="vitrine")
        ProjectMedia.objects.create(project=p, kind="image", path="media/projects/vitrine/sumiu.webp")
        r = self.client.get("/projetos/vitrine/")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("sumiu.webp", r.content.decode())

    def test_private_project_has_no_code_link(self):
        html = self.client.get("/projetos/loja-lince/").content.decode()
        self.assertNotIn("github.com/guialmm/lince-loja", html); self.assertIn("lince-loja.vercel.app", html)
```

- [ ] **Step 2:** Rodar os testes. Esperado: FAIL.
- [ ] **Step 3: Implementar a lista.** Tabela em `<table>` ou `<ol>` com linhas finas: ano, nome, uma linha, stack em mono e etiquetas.
- [ ] **Step 4: Implementar o detalhe** conforme a spec, seção "Páginas → `/projetos/<slug>/`". `long_description|linebreaks`, e navegação "← anterior · próximo →" com os títulos. Sai o `project-switcher` de siglas.
- [ ] **Step 5:** Rodar os testes. Esperado: PASS.
- [ ] **Step 6:** Commit com a mensagem `feat(projetos): índice em lista e estudo de caso com galeria e diagrama`.

---

### Task 8: Stack e contato

**Files:**
- Modify: `apps/portfolio/views.py` (`stack`: remover `skill_count` se não for usado)
- Rewrite: `templates/portfolio/stack.html`, `templates/portfolio/contact.html`
- Modify: `apps/portfolio/forms.py` (`autocomplete="off"` em `subject`, nada em `body`; manter o restante)
- Create: `apps/portfolio/tests/test_views_misc.py`

- [ ] **Step 1: Escrever os testes que falham**

```python
class MiscPagesTests(TestCase):
    def test_stack_has_no_fake_stats(self):
        call_command("sync_portfolio"); html = self.client.get("/stack/").content.decode()
        for s in ["19+", "anos estudados", "projetos reais"]:
            self.assertNotIn(s, html)

    def test_contact_post_creates_message(self):
        r = self.client.post("/contato/", {"name": "Ana", "email": "ana@ex.com", "subject": "Vaga", "body": "Oi"})
        self.assertRedirects(r, "/contato/"); self.assertEqual(Message.objects.count(), 1)

    def test_contact_invalid_keeps_input(self):
        r = self.client.post("/contato/", {"name": "Ana", "email": "invalido", "subject": "Vaga", "body": "Oi"})
        self.assertEqual(r.status_code, 200); self.assertIn('value="Ana"', r.content.decode())
```

- [ ] **Step 2:** Rodar os testes. Esperado: FAIL no primeiro teste.
- [ ] **Step 3: Implementar.** Stack em listas por categoria, sem faixa de números. Contato com o novo visual, os erros ao lado do campo e links para e-mail, GitHub, LinkedIn e currículo.
- [ ] **Step 4:** Rodar `.venv/bin/python manage.py test apps.portfolio -v 2`. Esperado: tudo PASS.
- [ ] **Step 5:** Commit com a mensagem `feat(paginas): stack e contato no novo visual`.

---

### Task 9: Verificação final

**Files:**
- Modify: o que a verificação apontar
- Remove: o CSS morto do arquivo antigo (hub, chips, theme, `.reveal` sem uso)

- [ ] **Step 1:** Rodar `.venv/bin/python manage.py test apps.portfolio -v 2`. Esperado: tudo PASS.
- [ ] **Step 2: Testar em Postgres.** Rodar `docker run --rm -d -e POSTGRES_PASSWORD=x -p 55432:5432 --name pf-pg postgres:16`, depois `DATABASE_URL=postgres://postgres:x@localhost:55432/postgres .venv/bin/python manage.py migrate && ... sync_portfolio --prune && ... test apps.portfolio`. Esperado: sem erro. Parar o container no fim.
- [ ] **Step 3:** Rodar `DEBUG=False .venv/bin/python manage.py collectstatic --noinput`. Esperado: sem `ValueError` de manifest, com fontes, vídeos e PDF copiados.
- [ ] **Step 4: Verificação no navegador**, com o servidor em `DEBUG=False`, depois do collectstatic, para pegar erros de manifest. Nas páginas `/`, `/projetos/`, `/projetos/navalha/`, `/projetos/loja-lince/`, `/stack/`, `/contato/` e `/nao-existe/`, em 375, 768 e 1440 px:
  - `document.documentElement.scrollWidth === innerWidth` em todas;
  - navegação só com Tab: foco visível e os blocos do diagrama acendem;
  - reduced-motion emulado: hero estático e conteúdo visível;
  - WebGL desligado (`HTMLCanvasElement.prototype.getContext = () => null` antes de carregar): hero legível, sem erro no console;
  - console sem erros.
- [ ] **Step 5: Medir os contrastes.** Rodar um script com os valores finais de `--dim` e `--accent` sobre `--bg` e `--bg-2`. Esperado: ≥ 4,5:1.
- [ ] **Step 6: Checar os anti-objetivos.** `grep -nE "backdrop-filter|radial-gradient|linear-gradient|box-shadow: 0 [0-9]+px [0-9]+px var\(--accent|@keyframes pulse|Inter|Geist" static/css`. Esperado: nada. A exceção aceita é o `linear-gradient` do fade do hero para `--bg`.
- [ ] **Step 7:** Commit com a mensagem `chore: verificação final do redesign Topografia`.
