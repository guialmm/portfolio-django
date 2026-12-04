import logging
import re

from django.db.models import F
from django.utils import timezone

from .models import PageView

log = logging.getLogger(__name__)

# Robôs, previews de link (LinkedIn, WhatsApp...) e ferramentas de linha de comando não contam.
BOT_UA = re.compile(
    r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|curl|wget|python|headless|lighthouse|monitor",
    re.I,
)
SKIP_PREFIXES = ("/admin", "/static", "/media", "/favicon", "/robots", "/sitemap")


class PageViewMiddleware:
    """Conta GETs de páginas HTML que deram 200, de navegadores de verdade, fora do admin."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        try:
            if self._should_count(request, response):
                self._count(request.path)
        except Exception:  # contador nunca derruba a página
            log.exception("falha ao contar visualização")
        return response

    def _should_count(self, request, response):
        if request.method != "GET" or response.status_code != 200:
            return False
        if not response.get("Content-Type", "").startswith("text/html"):
            return False
        if request.path.startswith(SKIP_PREFIXES):
            return False
        ua = request.META.get("HTTP_USER_AGENT", "")
        if not ua or BOT_UA.search(ua):
            return False
        purpose = request.META.get("HTTP_SEC_PURPOSE", "") + request.META.get("HTTP_PURPOSE", "")
        if "prefetch" in purpose:
            return False
        user = getattr(request, "user", None)
        return not (user and user.is_authenticated and user.is_staff)

    def _count(self, path):
        day = timezone.localdate()
        updated = PageView.objects.filter(path=path, day=day).update(count=F("count") + 1)
        if not updated:
            obj, created = PageView.objects.get_or_create(path=path, day=day, defaults={"count": 1})
            if not created:
                PageView.objects.filter(pk=obj.pk).update(count=F("count") + 1)
