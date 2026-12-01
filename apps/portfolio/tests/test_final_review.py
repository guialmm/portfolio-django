"""Testes que fecham os achados da revisão final da branch."""
from pathlib import Path

from django.conf import settings
from django.template import Context, Template
from django.test import SimpleTestCase, TestCase

from apps.portfolio.models import Project, ProjectMedia

ROOT = Path(settings.BASE_DIR)


class StaticStorageSettingTests(SimpleTestCase):
    def test_no_dead_staticfiles_storage_setting(self):
        # STATICFILES_STORAGE foi removido no Django 5.1: a linha não tinha efeito nenhum.
        self.assertNotIn("STATICFILES_STORAGE", (ROOT / "core" / "settings.py").read_text())


class MissingMediaIsLoggedTests(TestCase):
    def test_missing_media_logs_warning(self):
        p = Project.objects.create(short_code="X", title="X", slug="x", description="x", stack_tags="x")
        ProjectMedia.objects.create(project=p, kind="image", path="media/projects/x/sumiu.webp")
        with self.assertLogs("apps.portfolio", level="WARNING") as logs:
            self.assertEqual(p.visible_media(), [])
        self.assertIn("media/projects/x/sumiu.webp", logs.output[0])


class LongHeadingCssTests(SimpleTestCase):
    def test_headings_break_long_words(self):
        css = (ROOT / "static" / "css" / "base.css").read_text()
        block = css[css.index("h1, h2, h3, h4 {"):]
        block = block[: block.index("}")]
        self.assertIn("overflow-wrap: anywhere", block)
        self.assertIn("hyphens: auto", block)


class DiagramMinWidthTests(SimpleTestCase):
    def test_svg_exposes_natural_width_for_mobile_scroll(self):
        p = Project(pk=1, architecture=[{"label": "A"}, {"label": "B"}, {"label": "C"}, {"label": "D"}])
        html = Template("{% load portfolio_tags %}{% arch_diagram p %}").render(Context({"p": p}))
        self.assertIn("--arch-w: 520px", html)

    def test_mobile_css_uses_natural_width(self):
        css = (ROOT / "static" / "css" / "home.css").read_text()
        self.assertIn("min-width: calc(var(--arch-w)", css)


class DeployConfigTests(SimpleTestCase):
    def test_deploy_configs_do_not_load_deleted_fixture(self):
        for name in ["Procfile", "railway.toml", "render.yaml"]:
            text = (ROOT / name).read_text()
            self.assertNotIn("initial_data.json", text, name)
            self.assertIn("sync_portfolio", text, name)


class MetricsLayoutCssTests(SimpleTestCase):
    def test_metrics_wrap_instead_of_fixed_columns(self):
        # valores longos ("idempotentes", "Testcontainers + k6") invadiam a coluna vizinha
        css = (ROOT / "static" / "css" / "home.css").read_text()
        rule = css[css.index(".metrics {"):]
        rule = rule[: rule.index("}")]
        self.assertIn("flex-wrap: wrap", rule)
        self.assertNotIn("grid-template-columns", rule)
