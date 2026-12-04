"""Acabamento: preview social, mídia sem salto de layout, números tabulares,
fallback de fonte com métricas ajustadas, transição entre páginas e copiar e-mail."""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import call_command
from django.test import TestCase

from apps.portfolio.models import Project, ProjectMedia

CSS = Path(settings.BASE_DIR) / "static" / "css"


def css(name):
    return (CSS / name).read_text()


class SocialPreviewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_home_has_absolute_og_image_and_twitter_card(self):
        html = self.client.get("/").content.decode()
        self.assertIn('<meta property="og:image" content="http://testserver/static/img/og/default.png"', html)
        self.assertIn('<meta name="twitter:card" content="summary_large_image">', html)
        self.assertIn('<meta property="og:title" content="Guilherme Almeida">', html)
        self.assertIn('<link rel="canonical" href="http://testserver/">', html)

    def test_project_uses_its_own_card(self):
        html = self.client.get("/projetos/navalha/").content.decode()
        self.assertIn('content="http://testserver/static/img/og/navalha.png"', html)
        self.assertIn('<meta property="og:title" content="Navalha — Guilherme Almeida">', html)

    def test_every_card_file_exists_at_1200x630(self):
        from PIL import Image

        for slug in ["default", *Project.objects.values_list("slug", flat=True)]:
            path = finders.find(f"img/og/{slug}.png")
            self.assertTrue(path, slug)
            self.assertEqual(Image.open(path).size, (1200, 630), slug)


class MediaDimensionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_dimensions_read_from_image_or_poster(self):
        video = ProjectMedia.objects.get(path="media/projects/navalha/demo.mp4")
        image = ProjectMedia.objects.get(path="media/projects/navalha/print-1.webp")
        for m in (video, image):
            w, h = m.dimensions()
            self.assertGreater(w, 0)
            self.assertGreater(h, 0)

    def test_dimensions_none_when_file_missing(self):
        p = Project.objects.first()
        self.assertIsNone(ProjectMedia(project=p, path="media/nao/existe.webp").dimensions())

    def test_rendered_media_has_width_and_height(self):
        html = self.client.get("/projetos/navalha/").content.decode()
        for tag in re.findall(r"<(?:img|video) class=\"media-el\"[^>]*>", html):
            self.assertRegex(tag, r'width="\d+" height="\d+"', tag)


class TypographyTests(TestCase):
    def test_numbers_are_tabular(self):
        self.assertIn("tabular-nums", css("base.css"))

    def test_metric_adjusted_fallback_font(self):
        base = css("base.css")
        self.assertIn('font-family: "Schibsted Fallback"', base)
        self.assertIn("size-adjust", base)
        self.assertIn('"Schibsted Grotesk", "Schibsted Fallback"', base)

    def test_hero_name_is_visible_from_first_paint(self):
        # o nome é o LCP: nada de começar fora da área visível ou transparente
        home = css("home.css")
        self.assertNotIn("translateY(105%)", home)


class ViewTransitionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_cross_document_transitions_enabled(self):
        self.assertIn("@view-transition", css("base.css"))

    def test_project_title_shares_name_between_list_and_detail(self):
        name = "view-transition-name: t-navalha"
        self.assertIn(name, self.client.get("/projetos/").content.decode())
        self.assertIn(name, self.client.get("/projetos/navalha/").content.decode())
        self.assertIn(name, self.client.get("/").content.decode())


class CopyEmailTests(TestCase):
    def test_copy_button_on_contact_and_home(self):
        for url in ["/contato/", "/"]:
            html = self.client.get(url).content.decode()
            self.assertIn('data-copy="guialmctt@gmail.com"', html, url)
            self.assertIn('aria-live="polite"', html, url)

    def test_copy_button_hidden_until_js(self):
        # sem Clipboard API o botão não aparece; o mailto continua
        html = self.client.get("/contato/").content.decode()
        self.assertRegex(html, r"<button[^>]*data-copy=\"[^\"]+\"[^>]*hidden")
        self.assertIn("mailto:guialmctt@gmail.com", html)


class PanelVideoTests(TestCase):
    """Todo vídeo de painel na home precisa tocar: antes só o primeiro tinha autoplay
    e o do Vitrine ficava parado no poster, sem controles."""

    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_every_panel_video_plays_in_view_with_controls_fallback(self):
        html = self.client.get("/").content.decode()
        videos = re.findall(r"<video[^>]*>", html)
        self.assertGreaterEqual(len(videos), 2)
        for tag in videos:
            self.assertIn("data-inview", tag)
            self.assertIn(" controls", tag)  # sem JS ou com menos movimento, dá para tocar
            self.assertNotIn(" autoplay", tag)

    def test_js_plays_on_intersection(self):
        js = (Path(settings.BASE_DIR) / "static" / "js" / "main.js").read_text()
        self.assertIn("video[data-inview]", js)
        self.assertIn("prefers-reduced-motion", js)


class PanelMediaRatioTests(TestCase):
    """A caixa da mídia no painel da home é 16:9 e mostra o print inteiro:
    antes esticava até a altura do painel (quase quadrada) e cortava o print."""

    def test_panel_media_is_16_9_and_not_cropped(self):
        home = css("home.css")
        rule = re.search(r"\.panel-media \{([^}]*)\}", home).group(1)
        self.assertIn("aspect-ratio: 16 / 9", rule)
        el = re.search(r"\.panel-media \.media-el \{([^}]*)\}", home).group(1)
        self.assertIn("object-fit: contain", el)


class BarePanelTests(TestCase):
    """Painel com print e sem diagrama (Loja Lince): imagem centralizada, mesma altura dos outros painéis
    (mais baixo, o painel sticky anterior vaza por baixo dele)."""

    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_panel_without_diagram_is_marked_and_keeps_height(self):
        html = self.client.get("/").content.decode()
        bare = re.findall(r'<article class="panel panel--bare" aria-labelledby="p-([\w-]+)"', html)
        self.assertIn("loja-lince", bare)
        for p in Project.objects.filter(slug__in=bare):
            self.assertFalse(p.architecture_nodes())
        home = css("home.css")
        self.assertIsNone(re.search(r"\.panel--bare \{[^}]*min-height", home))
        vis = re.search(r"\.panel--bare \.panel-vis \{([^}]*)\}", home).group(1)
        self.assertIn("align-content: center", vis)
