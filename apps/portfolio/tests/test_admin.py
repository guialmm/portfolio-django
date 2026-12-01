from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.portfolio.models import Project, ProjectMedia


class ProjectAdminMediaTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_superuser("admin", "a@a.com", "x")
        self.client.force_login(self.user)
        self.p = Project.objects.create(
            short_code="NV", title="Navalha", slug="navalha", description="x", stack_tags="Python"
        )

    def _payload(self, path):
        return {
            "short_code": "NV", "title": "Navalha", "slug": "navalha", "description": "x",
            "long_description": "", "stack_tags": "Python", "github_url": "", "live_url": "", "paper_url": "",
            "category": "other", "status": "completed", "order": 0, "year": "", "org": "guialm", "badge": "",
            "metrics": "[]", "architecture": "[]",
            "media-TOTAL_FORMS": "1", "media-INITIAL_FORMS": "0", "media-MIN_NUM_FORMS": "0", "media-MAX_NUM_FORMS": "1000",
            "media-0-kind": "image", "media-0-path": path, "media-0-poster": "", "media-0-caption": "", "media-0-order": "0",
            "_save": "Salvar",
        }

    def test_missing_media_file_warns_but_saves(self):
        url = reverse("admin:portfolio_project_change", args=[self.p.pk])
        r = self.client.post(url, self._payload("media/projects/x.webp"), follow=True)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(ProjectMedia.objects.count(), 1)
        self.assertContains(r, "Arquivo não encontrado em static/: media/projects/x.webp")

    def test_existing_media_file_no_warning(self):
        url = reverse("admin:portfolio_project_change", args=[self.p.pk])
        r = self.client.post(url, self._payload("css/styles.css"), follow=True)
        self.assertEqual(ProjectMedia.objects.count(), 1)
        self.assertNotContains(r, "Arquivo não encontrado")

    def test_experience_admin_registered(self):
        self.assertEqual(self.client.get(reverse("admin:portfolio_experience_changelist")).status_code, 200)
