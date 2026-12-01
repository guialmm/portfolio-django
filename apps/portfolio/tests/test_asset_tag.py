from django.template import Context, Template
from django.test import SimpleTestCase


def render(tpl):
    return Template("{% load portfolio_tags %}" + tpl).render(Context({}))


class AssetTagTests(SimpleTestCase):
    def test_asset_url_carries_content_version(self):
        # sem versão no endereço, o Safari reaproveita o CSS antigo depois de um deploy
        out = render("{% asset 'css/base.css' %}")
        self.assertTrue(out.startswith("/static/css/base.css?v="), out)
        self.assertEqual(len(out.split("?v=")[1]), 10)

    def test_different_files_have_different_versions(self):
        a = render("{% asset 'css/base.css' %}").split("?v=")[1]
        b = render("{% asset 'css/home.css' %}").split("?v=")[1]
        self.assertNotEqual(a, b)

    def test_missing_file_still_renders_plain_url(self):
        self.assertEqual(render("{% asset 'css/nao-existe.css' %}"), "/static/css/nao-existe.css")

    def test_templates_use_versioned_assets(self):
        from pathlib import Path
        from django.conf import settings
        for path in (Path(settings.BASE_DIR) / "templates").rglob("*.html"):
            text = path.read_text()
            for ext in ("css/", "js/"):
                self.assertNotIn("{% static '" + ext, text, f"{path.name} usa static em vez de asset")

    def test_cv_links_are_versioned(self):
        from pathlib import Path
        from django.conf import settings
        for path in (Path(settings.BASE_DIR) / "templates").rglob("*.html"):
            self.assertNotIn("{% static 'cv/", path.read_text(), path.name)
