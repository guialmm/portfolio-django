from django.core.management import call_command
from django.test import TestCase

from apps.portfolio.models import Message


class MiscPagesTests(TestCase):
    def test_stack_has_no_fake_stats(self):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))
        r = self.client.get("/stack/")
        self.assertEqual(r.status_code, 200)
        html = r.content.decode().lower()
        for s in ["anos estudados", "projetos reais", "tecnologias</"]:
            self.assertNotIn(s, html)
        self.assertIn("fastapi", html)

    def test_stack_groups_by_category(self):
        call_command("sync_portfolio", stdout=open("/dev/null", "w"))
        html = self.client.get("/stack/").content.decode()
        self.assertIn("Linguagens", html)
        self.assertIn("Banco de Dados", html)

    def test_contact_post_creates_message(self):
        r = self.client.post("/contato/", {"name": "Ana", "email": "ana@ex.com", "subject": "Vaga", "body": "Oi"})
        self.assertRedirects(r, "/contato/")
        self.assertEqual(Message.objects.count(), 1)

    def test_contact_invalid_keeps_input_and_marks_field(self):
        r = self.client.post("/contato/", {"name": "Ana", "email": "invalido", "subject": "Vaga", "body": "Oi"})
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('value="Ana"', html)
        self.assertIn('aria-invalid="true"', html)
        self.assertEqual(Message.objects.count(), 0)

    def test_contact_links(self):
        html = self.client.get("/contato/").content.decode()
        self.assertIn("mailto:guialmctt@gmail.com", html)
        self.assertIn("cv/guilherme-almeida-curriculo.pdf", html)


class ContactEmailTests(TestCase):
    def test_site_shows_new_email_only(self):
        for url in ["/", "/contato/"]:
            html = self.client.get(url).content.decode()
            self.assertIn("mailto:guialmctt@gmail.com", html, url)
            self.assertNotIn("guialm211004", html, url)
