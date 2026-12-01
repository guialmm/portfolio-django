from django.core.management import call_command
from django.test import TestCase

from apps.portfolio.models import Project, ProjectMedia


class HomeViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_ok_and_sections(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        for s in ['id="trabalho"', 'id="experiencia"', 'id="contato"', "Navalha", "Huawei",
                  "/static/cv/guilherme-almeida-curriculo.pdf"]:
            self.assertIn(s, html, s)

    def test_featured_order_and_archive(self):
        r = self.client.get("/")
        self.assertEqual([p.slug for p in r.context["featured"]][:2], ["navalha", "loja-lince"])
        self.assertIn("olist-ecommerce-analytics", [p.slug for p in r.context["archive"]])

    def test_featured_without_showcase_goes_to_archive(self):
        p = Project.objects.create(short_code="Z", title="Zeta", slug="zeta", description="x",
                                   stack_tags="x", is_featured=True)
        r = self.client.get("/")
        self.assertNotIn(p, r.context["featured"])
        self.assertIn(p, r.context["archive"])

    def test_missing_media_file_does_not_break_page(self):
        nav = Project.objects.get(slug="navalha")
        ProjectMedia.objects.create(project=nav, kind="image", path="media/projects/navalha/sumiu.webp", order=0)
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("sumiu.webp", r.content.decode())

    def test_hero_text_present_without_js(self):
        html = self.client.get("/").content.decode()
        self.assertNotIn('style="opacity:0', html.replace(" ", ""))
        self.assertIn("Guilherme", html)
        self.assertIn('aria-hidden="true"', html[html.index("<canvas"):html.index("<canvas") + 120])

    def test_guialm_badge_and_client_badge(self):
        html = self.client.get("/").content.decode()
        self.assertIn('class="guialm"', html)
        self.assertIn("cliente", html)

    def test_no_panel_video_autoplays_on_load(self):
        # nenhum vídeo baixa e toca de cara: o main.js toca só o que está na tela
        html = self.client.get("/").content.decode()
        self.assertEqual(html.count(" autoplay"), 0)

    def test_shader_and_diagram_scripts(self):
        html = self.client.get("/").content.decode()
        self.assertIn("js/topo.js", html)
        self.assertIn("js/arch.js", html)


class HomeTitleTests(TestCase):
    def test_tab_title_is_just_the_name(self):
        html = self.client.get("/").content.decode()
        self.assertIn("<title>Guilherme Almeida</title>", html)


class ShaderColorsTests(TestCase):
    def test_canvas_carries_its_own_colors(self):
        # o shader não pode depender do CSS já estar carregado (senão sai preto no refresh)
        html = self.client.get("/").content.decode()
        canvas = html[html.index("<canvas"):html.index("</canvas>")]
        for attr in ['data-bg="#1C1714"', 'data-ink="#ADA49A"', 'data-accent="#D9774F"']:
            self.assertIn(attr, canvas)

    def test_topo_js_does_not_read_css_variables(self):
        from pathlib import Path
        from django.conf import settings
        js = (Path(settings.BASE_DIR) / "static" / "js" / "topo.js").read_text()
        self.assertNotIn("getComputedStyle", js)

    def test_topo_js_remeasures_when_canvas_size_changes(self):
        # o canvas pode mudar de tamanho depois que o script roda (CSS chegando depois);
        # sem remedir, o shader fica com resolução errada e esticado
        from pathlib import Path
        from django.conf import settings
        js = (Path(settings.BASE_DIR) / "static" / "js" / "topo.js").read_text()
        self.assertIn("new ResizeObserver", js)


class HeroCopyTests(TestCase):
    def test_hero_description_is_short(self):
        html = self.client.get("/").content.decode()
        intro = html[html.index('<div class="hero-intro">'):]
        p = intro[intro.index("<p>") + 3:intro.index("</p>")]
        import re
        words = len(re.sub(r"<[^>]+>", "", p).split())
        self.assertLessEqual(words, 25, words)


class ShaderMobileTests(TestCase):
    def _js(self):
        from pathlib import Path
        from django.conf import settings
        return (Path(settings.BASE_DIR) / "static" / "js" / "topo.js").read_text()

    def test_noise_hash_does_not_use_sine(self):
        # fract(sin(x)*43758) perde precisão em GPU de celular e o ruído vira blocos
        self.assertNotIn("sin(dot(", self._js())

    def test_touch_screens_do_not_move_the_focus(self):
        # no toque, pointermove pula para o dedo a cada rolagem; só mouse move o foco
        self.assertIn("(pointer: fine)", self._js())

    def test_hero_description_has_no_huawei(self):
        html = self.client.get("/").content.decode()
        intro = html[html.index('<div class="hero-intro">'):]
        self.assertNotIn("Huawei", intro[:intro.index("</p>")])
