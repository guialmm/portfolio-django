from django.core.management import call_command
from django.test import TestCase

from apps.portfolio.models import Project, ProjectMedia


class ProjectPagesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def test_list_only_shows_categories_with_projects(self):
        r = self.client.get("/projetos/")
        self.assertEqual(r.status_code, 200)
        cats = [c for c, _ in r.context["categories"]]
        self.assertTrue(cats)
        for c in cats:
            self.assertTrue(Project.objects.filter(category=c).exists(), c)
        self.assertNotIn("other", cats)

    def test_list_filter(self):
        r = self.client.get("/projetos/?cat=backend")
        self.assertEqual({p.category for p in r.context["projects"]}, {"backend"})

    def test_list_unknown_filter_shows_empty_state(self):
        r = self.client.get("/projetos/?cat=nada")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "Nenhum projeto nesta categoria")

    def test_detail_404_for_unknown_slug(self):
        self.assertEqual(self.client.get("/projetos/nao-existe/").status_code, 404)

    def test_detail_prev_next(self):
        first = Project.objects.first()
        r = self.client.get(f"/projetos/{first.slug}/")
        self.assertIsNone(r.context["prev_project"])
        self.assertIsNotNone(r.context["next_project"])
        last = Project.objects.last()
        r = self.client.get(f"/projetos/{last.slug}/")
        self.assertIsNone(r.context["next_project"])

    def test_detail_skips_missing_media(self):
        p = Project.objects.get(slug="vitrine")
        ProjectMedia.objects.create(project=p, kind="image", path="media/projects/vitrine/sumiu.webp", order=5)
        r = self.client.get("/projetos/vitrine/")
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("sumiu.webp", r.content.decode())

    def test_private_project_has_no_code_link(self):
        html = self.client.get("/projetos/loja-lince/").content.decode()
        self.assertNotIn("github.com/guialmm/lince-loja", html)
        self.assertIn("lince-loja.vercel.app", html)
        self.assertIn("código privado", html)

    def test_detail_gallery_and_diagram(self):
        html = self.client.get("/projetos/navalha/").content.decode()
        self.assertIn("navalha/demo.mp4", html)
        self.assertIn("navalha/print-1.webp", html)
        self.assertIn('class="arch-node"', html)
        self.assertIn("<dialog", html)
        self.assertIn("js/lightbox.js", html)

    def test_detail_paper_link(self):
        self.assertContains(self.client.get("/projetos/eyeguideai/"), "Gaze_Tracking.pdf")
