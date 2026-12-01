from django.core.management import call_command
from django.test import TestCase

from apps.portfolio import content
from apps.portfolio.models import Experience, Project, ProjectMedia, Skill


def run(*args):
    call_command("sync_portfolio", *args, stdout=open("/dev/null", "w"))


class SyncTests(TestCase):
    def test_creates_everything(self):
        run()
        self.assertEqual(Project.objects.count(), len(content.PROJECTS))
        self.assertEqual(Experience.objects.count(), len(content.EXPERIENCES))
        self.assertEqual(Skill.objects.count(), len(content.SKILLS))
        self.assertTrue(Project.objects.get(slug="navalha").media.exists())

    def test_idempotent(self):
        run()
        run()
        self.assertEqual(Project.objects.count(), len(content.PROJECTS))
        navalha = next(p for p in content.PROJECTS if p["slug"] == "navalha")
        self.assertEqual(ProjectMedia.objects.filter(project__slug="navalha").count(), len(navalha["media"]))

    def test_prune_removes_projects_not_in_content(self):
        Project.objects.create(short_code="OLD", title="Antigo", slug="antigo", description="x", stack_tags="x")
        run("--prune")
        self.assertFalse(Project.objects.filter(slug="antigo").exists())

    def test_without_prune_keeps_extra_projects(self):
        Project.objects.create(short_code="OLD", title="Antigo", slug="antigo", description="x", stack_tags="x")
        run()
        self.assertTrue(Project.objects.filter(slug="antigo").exists())

    def test_sync_removes_media_dropped_from_content(self):
        run()
        nav = Project.objects.get(slug="navalha")
        ProjectMedia.objects.create(project=nav, kind="image", path="media/projects/navalha/velho.webp", order=9)
        run()
        self.assertFalse(nav.media.filter(path="media/projects/navalha/velho.webp").exists())

    def test_every_featured_project_has_showcase(self):
        run()
        for p in Project.objects.filter(is_featured=True):
            self.assertTrue(p.has_showcase(), p.slug)

    def test_all_media_files_exist(self):
        run()
        for m in ProjectMedia.objects.all():
            self.assertTrue(m.file_exists(), m.path)

    def test_guialm_experience_links_guialm_projects(self):
        run()
        guialm = Experience.objects.get(org="Guialm Software")
        self.assertIn("loja-lince", list(guialm.projects.values_list("slug", flat=True)))

    def test_halcyon_absent(self):
        self.assertNotIn("halcyon-shaders", [p["slug"] for p in content.PROJECTS])

    def test_featured_order(self):
        run()
        featured = list(Project.objects.filter(is_featured=True).values_list("slug", flat=True))
        self.assertEqual(featured, ["navalha", "loja-lince", "sexto-homem", "vitrine", "eyeguideai", "sonar", "carteira"])


class SyncIfEmptyTests(TestCase):
    def test_if_empty_loads_when_no_experience(self):
        run("--prune", "--if-empty")
        self.assertEqual(Project.objects.count(), len(content.PROJECTS))

    def test_if_empty_skips_when_content_already_loaded(self):
        run()
        nav = Project.objects.get(slug="navalha")
        nav.description = "editado no admin"
        nav.save()
        run("--prune", "--if-empty")
        nav.refresh_from_db()
        self.assertEqual(nav.description, "editado no admin")
