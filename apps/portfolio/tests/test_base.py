from datetime import date

from django.test import TestCase, override_settings


class BaseTemplateTests(TestCase):
    def test_no_theme_toggle_or_google_fonts(self):
        html = self.client.get("/").content.decode()
        for banned in ["themeToggle", "fonts.googleapis.com", "data-theme", "liquid-reveal", "bg-decor"]:
            self.assertNotIn(banned, html, banned)

    def test_js_class_set_before_css(self):
        html = self.client.get("/").content.decode()
        self.assertLess(html.index("classList.add('js')"), html.index("stylesheet"))

    def test_footer_year_is_current(self):
        self.assertIn(str(date.today().year), self.client.get("/").content.decode())

    def test_local_fonts_preloaded(self):
        self.assertIn("fonts/SchibstedGrotesk-Variable.woff2", self.client.get("/").content.decode())

    def test_favicon(self):
        self.assertIn("img/favicon.png", self.client.get("/").content.decode())

    @override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"])
    def test_custom_404(self):
        r = self.client.get("/nao-existe/")
        self.assertEqual(r.status_code, 404)
        self.assertIn("Página não encontrada", r.content.decode())
        self.assertIn("Guilherme Almeida", r.content.decode())
