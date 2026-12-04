"""Contador de visualizações: uma linha por página por dia, sem guardar IP nem cookie."""
import datetime

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from apps.portfolio.models import PageView

BROWSER = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 Safari/605.1.15"


class PageViewCountingTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))

    def get(self, url, ua=BROWSER, **extra):
        return self.client.get(url, HTTP_USER_AGENT=ua, **extra)

    def test_counts_each_view_per_path_and_day(self):
        self.get("/")
        self.get("/")
        self.get("/projetos/navalha/")
        today = timezone.localdate()
        self.assertEqual(PageView.objects.get(path="/", day=today).count, 2)
        self.assertEqual(PageView.objects.get(path="/projetos/navalha/", day=today).count, 1)

    def test_ignores_bots(self):
        for ua in ["Googlebot/2.1", "LinkedInBot/1.0", "facebookexternalhit/1.1", "curl/8.4", ""]:
            self.get("/", ua=ua)
        self.assertFalse(PageView.objects.exists())

    def test_ignores_admin_static_errors_and_non_get(self):
        self.get("/admin/login/")
        self.get("/static/css/base.css")
        self.get("/nao-existe/")
        self.client.head("/", HTTP_USER_AGENT=BROWSER)
        self.assertFalse(PageView.objects.exists())

    def test_ignores_logged_in_staff(self):
        admin = User.objects.create_superuser("gui", "a@b.c", "x")
        self.client.force_login(admin)
        self.get("/")
        self.assertFalse(PageView.objects.exists())

    def test_ignores_prefetch(self):
        self.get("/", HTTP_SEC_PURPOSE="prefetch")
        self.assertFalse(PageView.objects.exists())


class PageViewAdminTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser("gui", "a@b.c", "x"))
        today = timezone.localdate()
        PageView.objects.create(path="/", day=today, count=5)
        PageView.objects.create(path="/projetos/navalha/", day=today, count=2)
        PageView.objects.create(path="/", day=today - datetime.timedelta(days=40), count=100)

    def test_changelist_shows_totals(self):
        html = self.client.get("/admin/portfolio/pageview/").content.decode()
        self.assertIn("Hoje", html)
        self.assertIn('data-total="today">7<', html)
        self.assertIn('data-total="30d">7<', html)
        self.assertIn('data-total="all">107<', html)
        self.assertIn("/projetos/navalha/", html)


class SuperuserFromEnvTests(TestCase):
    def test_build_creates_superuser_only_when_env_set(self):
        script = open("build_files.sh").read()
        self.assertIn("DJANGO_SUPERUSER_PASSWORD", script)
        self.assertIn("createsuperuser --noinput", script)
