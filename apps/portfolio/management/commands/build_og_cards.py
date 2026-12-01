"""Gera os cards de compartilhamento (1200×630) em static/img/og/.

Renderiza templates/og/card.html para cada projeto e tira um screenshot com o
Chrome headless, usando as mesmas fontes e cores do site. Rode de novo quando
um projeto mudar de título, descrição ou mídia, e faça commit dos PNGs.
"""
import shutil
import subprocess
import tempfile
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.template.loader import render_to_string

from apps.portfolio.models import Project

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome",
    "chromium",
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if Path(c).exists() or shutil.which(c):
            return c
    return None


def card_context(project=None):
    static_root = (Path(settings.BASE_DIR) / "static").as_uri()
    if project is None:
        return {
            "static_root": static_root,
            "kicker": "22°15′S 45°42′O · Santa Rita do Sapucaí, MG",
            "title": "Guilherme",
            "subtitle": "Almeida",
            "title_size": 150,
            "desc": "Back-end Python e IA que roda em produção.",
        }
    image = ""
    for m in project.visible_media():
        image = m.poster if m.kind == "video" else m.path
        if image:
            break
    kicker = "projetos / " + " · ".join(
        x for x in [str(project.year or ""), project.get_category_display().lower()] if x
    )
    return {
        "static_root": static_root,
        "kicker": kicker,
        "title": project.title,
        "title_size": 96 if len(project.title) <= 12 else 72,
        "desc": project.description,
        "image": image,
    }


class Command(BaseCommand):
    help = "Gera static/img/og/<slug>.png (e default.png) com o Chrome headless."

    def handle(self, *args, **opts):
        chrome = find_chrome()
        if not chrome:
            raise CommandError("Chrome não encontrado.")
        out = Path(settings.BASE_DIR) / "static" / "img" / "og"
        out.mkdir(parents=True, exist_ok=True)
        jobs = [("default", card_context())] + [(p.slug, card_context(p)) for p in Project.objects.all()]
        with tempfile.TemporaryDirectory() as tmp:
            for slug, ctx in jobs:
                html = Path(tmp) / f"{slug}.html"
                html.write_text(render_to_string("og/card.html", ctx))
                png = out / f"{slug}.png"
                subprocess.run(
                    [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                     "--force-device-scale-factor=1", "--window-size=1200,630",
                     "--virtual-time-budget=2000", f"--screenshot={png}", html.as_uri()],
                    check=True, capture_output=True, timeout=60,
                )
                self.stdout.write(f"{png.relative_to(settings.BASE_DIR)}")
