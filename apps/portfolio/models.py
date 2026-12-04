from functools import lru_cache
import logging

from django.contrib.staticfiles import finders
from django.contrib.staticfiles.storage import staticfiles_storage
from django.db import models
from django.utils.text import slugify

logger = logging.getLogger(__name__)


class Project(models.Model):
    CATEGORY_CHOICES = [
        ("ai", "IA / ML"),
        ("backend", "Back-end"),
        ("web", "Web e mobile"),
        ("cli", "CLI / Desktop"),
        ("other", "Outro"),
    ]
    STATUS_CHOICES = [
        ("completed", "Concluído"),
        ("in_progress", "Em desenvolvimento"),
    ]
    ORG_CHOICES = [
        ("guialm", "Guialm Software"),
        ("inatel", "INATEL"),
        ("pessoal", "Pessoal"),
    ]
    MAX_METRICS = 3

    short_code = models.CharField(max_length=6, help_text="Ex: DG, PF, TF")
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(help_text="Resumo curto (card)")
    long_description = models.TextField(blank=True, help_text="Descrição completa (página do projeto)")
    stack_tags = models.CharField(max_length=300, help_text="Comma-separated: Python, Django, PostgreSQL")
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    paper_url = models.URLField(blank=True, help_text="Link para artigo científico (PDF)")
    image = models.ImageField(upload_to="projects/", blank=True, null=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default="other")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    org = models.CharField(max_length=20, choices=ORG_CHOICES, default="guialm")
    badge = models.CharField(max_length=40, blank=True, help_text="Etiqueta curta: cliente, em equipe, código privado")
    metrics = models.JSONField(
        default=list, blank=True,
        help_text='Lista de até 3 itens: [{"label": "latência/resposta", "value": "~1,3 s"}]',
    )
    architecture = models.JSONField(
        default=list, blank=True,
        help_text='Blocos do diagrama, em ordem: [{"label": "FastAPI", "detail": "tool calls"}]',
    )

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def get_stack_list(self):
        return [tag.strip() for tag in self.stack_tags.split(",") if tag.strip()]

    def architecture_nodes(self):
        """Blocos válidos do diagrama; qualquer coisa malformada vinda do admin vira lista vazia."""
        if not isinstance(self.architecture, list):
            return []
        nodes = [n for n in self.architecture if isinstance(n, dict) and isinstance(n.get("label"), str) and n["label"]]
        return nodes if len(nodes) == len(self.architecture) else []

    def metric_items(self):
        if not isinstance(self.metrics, list):
            return []
        items = [
            m for m in self.metrics
            if isinstance(m, dict) and str(m.get("label", "")).strip() and str(m.get("value", "")).strip()
        ]
        return items[: self.MAX_METRICS]

    def visible_media(self):
        """Mídias em ordem cujo arquivo existe em static/ (um caminho inexistente quebraria o {% static %})."""
        if not self.pk:
            return []
        shown = []
        for m in self.media.all():
            if m.file_exists():
                shown.append(m)
            else:
                logger.warning("Mídia de %s escondida: arquivo não encontrado em static/: %s", self.slug, m.path)
        return shown

    def has_showcase(self):
        return bool(self.architecture_nodes() or self.visible_media())


@lru_cache(maxsize=256)
def _image_size(path):
    if not path:
        return None
    found = finders.find(path)
    if not found:
        return None
    try:
        from PIL import Image

        with Image.open(found) as im:
            return im.size
    except Exception:
        return None


class ProjectMedia(models.Model):
    KIND_CHOICES = [("video", "Vídeo"), ("image", "Imagem")]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="media")
    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default="image")
    path = models.CharField(max_length=255, help_text="Caminho dentro de static/, ex.: media/projects/navalha/demo.mp4")
    poster = models.CharField(max_length=255, blank=True, help_text="Só vídeo: imagem de capa, caminho dentro de static/")
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        unique_together = ("project", "path")
        verbose_name = "mídia"
        verbose_name_plural = "mídias"

    def __str__(self):
        return f"{self.project} — {self.path}"

    def dimensions(self):
        """(largura, altura) da imagem, ou do poster no caso de vídeo; None se não achar.

        Vai no HTML como width/height para o navegador reservar o espaço antes de carregar."""
        return _image_size(self.poster if self.kind == "video" else self.path)

    def file_exists(self):
        try:
            if finders.find(self.path):
                return True
            return bool(staticfiles_storage.exists(self.path))
        except Exception:
            return False


class Experience(models.Model):
    org = models.CharField(max_length=120)
    role = models.CharField(max_length=160)
    start = models.DateField()
    end = models.DateField(null=True, blank=True, help_text="Vazio = atual")
    summary = models.TextField()
    order = models.PositiveIntegerField(default=0)
    projects = models.ManyToManyField(Project, blank=True, related_name="experiences")

    class Meta:
        ordering = ["order", "-start"]
        verbose_name = "experiência"
        verbose_name_plural = "experiências"

    def __str__(self):
        return f"{self.role} · {self.org}"

    @property
    def is_current(self):
        return self.end is None


class Skill(models.Model):
    CATEGORY_CHOICES = [
        ("lang", "Linguagens"),
        ("framework", "Frameworks"),
        ("ai", "IA / ML"),
        ("tool", "Ferramentas"),
        ("db", "Banco de Dados"),
    ]

    name = models.CharField(max_length=100)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category", "order"]

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"


class Message(models.Model):
    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.subject}"


class PageView(models.Model):
    """Visualizações por página por dia. Não guarda IP, cookie nem nada do visitante."""

    path = models.CharField("página", max_length=255)
    day = models.DateField("dia")
    count = models.PositiveIntegerField("visualizações", default=0)

    class Meta:
        verbose_name = "visualização"
        verbose_name_plural = "visualizações"
        ordering = ["-day", "-count"]
        constraints = [models.UniqueConstraint(fields=["path", "day"], name="pageview_path_day")]

    def __str__(self):
        return f"{self.path} em {self.day}: {self.count}"
