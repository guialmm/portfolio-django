import importlib
import os
from unittest import mock

from django.test import SimpleTestCase


def load_settings(**env):
    with mock.patch.dict(os.environ, env, clear=False):
        import core.settings as s
        return importlib.reload(s)


class CustomDomainTests(SimpleTestCase):
    def tearDown(self):
        load_settings()

    def test_guialm_dev_allowed_by_default(self):
        s = load_settings(ALLOWED_HOSTS="")
        self.assertIn("guialm.dev", s.ALLOWED_HOSTS)
        self.assertIn("www.guialm.dev", s.ALLOWED_HOSTS)

    def test_guialm_dev_kept_when_env_overrides_hosts(self):
        s = load_settings(ALLOWED_HOSTS="portfolio-django-opal.vercel.app")
        self.assertIn("portfolio-django-opal.vercel.app", s.ALLOWED_HOSTS)
        self.assertIn("guialm.dev", s.ALLOWED_HOSTS)

    def test_csrf_trusts_custom_domain(self):
        s = load_settings()
        self.assertIn("https://guialm.dev", s.CSRF_TRUSTED_ORIGINS)
        self.assertIn("https://www.guialm.dev", s.CSRF_TRUSTED_ORIGINS)
