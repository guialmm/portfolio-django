from django.template import Context, Template
from django.test import SimpleTestCase

from apps.portfolio.models import Project


def render(tpl, **ctx):
    return Template("{% load portfolio_tags %}" + tpl).render(Context(ctx))


class ArchDiagramTests(SimpleTestCase):
    def test_renders_one_node_per_item(self):
        p = Project(pk=7, title="N", architecture=[{"label": "A", "detail": "a"}, {"label": "B"}, {"label": "C"}])
        html = render("{% arch_diagram p %}", p=p)
        self.assertEqual(html.count('class="arch-node"'), 3)
        self.assertEqual(html.count('class="arch-flow"'), 2)
        self.assertIn('id="arch-7-tip"', html)
        self.assertIn('data-tip="arch-7-tip"', html)

    def test_empty_or_malformed_renders_nothing(self):
        for bad in [[], {"label": "x"}, "x"]:
            self.assertEqual(render("{% arch_diagram p %}", p=Project(pk=1, architecture=bad)).strip(), "")

    def test_labels_are_escaped(self):
        p = Project(pk=2, architecture=[{"label": "<script>x</script>"}])
        self.assertNotIn("<script>x", render("{% arch_diagram p %}", p=p))

    def test_large_size_flag(self):
        p = Project(pk=3, architecture=[{"label": "A"}, {"label": "B"}])
        self.assertIn("arch--large", render('{% arch_diagram p size="large" %}', p=p))

    def test_nodes_are_keyboard_focusable(self):
        p = Project(pk=4, architecture=[{"label": "A", "detail": "d"}])
        html = render("{% arch_diagram p %}", p=p)
        self.assertIn('tabindex="0"', html)
        self.assertIn('aria-label="A: d"', html)


class MetricsTagTests(SimpleTestCase):
    def test_renders_label_value_pairs(self):
        p = Project(metrics=[{"label": "latência/resposta", "value": "~1,3 s"}])
        html = render("{% metrics p %}", p=p)
        self.assertIn("latência/resposta", html)
        self.assertIn("~1,3 s", html)

    def test_no_metrics_renders_nothing(self):
        self.assertEqual(render("{% metrics p %}", p=Project(metrics=[])).strip(), "")
