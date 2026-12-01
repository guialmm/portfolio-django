from datetime import date

from django.test import TestCase

from apps.portfolio.models import Experience, Project, ProjectMedia


class ProjectHelpersTests(TestCase):
    def setUp(self):
        self.p = Project.objects.create(
            short_code="NV", title="Navalha", description="x", stack_tags="Python"
        )

    def test_architecture_nodes_ignores_malformed(self):
        for bad in [{"label": "x"}, "texto", [{"detail": "sem label"}], [1, 2], None]:
            self.p.architecture = bad
            self.assertEqual(self.p.architecture_nodes(), [], bad)

    def test_architecture_nodes_keeps_valid(self):
        self.p.architecture = [{"label": "FastAPI", "detail": "tool calls"}, {"label": "Postgres"}]
        self.assertEqual([n["label"] for n in self.p.architecture_nodes()], ["FastAPI", "Postgres"])

    def test_metric_items_caps_at_three_and_drops_incomplete(self):
        self.p.metrics = [
            {"label": "a", "value": "1"},
            {"label": "b"},
            {"label": "c", "value": "3"},
            {"label": "d", "value": "4"},
            {"label": "e", "value": "5"},
        ]
        self.assertEqual([m["label"] for m in self.p.metric_items()], ["a", "c", "d"])

    def test_metric_items_malformed_is_empty(self):
        for bad in [{"label": "a", "value": "1"}, "x", None]:
            self.p.metrics = bad
            self.assertEqual(self.p.metric_items(), [])

    def test_has_showcase_false_without_media_or_diagram(self):
        self.assertFalse(self.p.has_showcase())

    def test_has_showcase_true_with_diagram(self):
        self.p.architecture = [{"label": "A"}]
        self.assertTrue(self.p.has_showcase())

    def test_visible_media_skips_missing_file(self):
        ProjectMedia.objects.create(project=self.p, kind="image", path="media/projects/nao-existe.webp")
        self.assertEqual(self.p.visible_media(), [])

    def test_visible_media_keeps_existing_file(self):
        m = ProjectMedia.objects.create(project=self.p, kind="image", path="css/styles.css")
        self.assertEqual(self.p.visible_media(), [m])

    def test_new_fields_defaults(self):
        self.assertEqual(self.p.org, "guialm")
        self.assertEqual(self.p.metrics, [])
        self.assertEqual(self.p.architecture, [])


class ExperienceTests(TestCase):
    def test_is_current(self):
        e = Experience.objects.create(org="Guialm Software", role="Fundador", start=date(2026, 1, 1), summary="x")
        self.assertTrue(e.is_current)

    def test_not_current_with_end(self):
        e = Experience.objects.create(
            org="Huawei", role="Estagiário", start=date(2025, 8, 1), end=date(2026, 1, 31), summary="x"
        )
        self.assertFalse(e.is_current)
