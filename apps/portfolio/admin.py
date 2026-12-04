import datetime

from django.contrib import admin, messages
from django.db.models import Sum
from django.utils import timezone

from .models import Experience, Message, PageView, Project, ProjectMedia, Skill


class ProjectMediaInline(admin.TabularInline):
    model = ProjectMedia
    extra = 1
    fields = ("kind", "path", "poster", "caption", "order")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("short_code", "title", "year", "org", "badge", "category", "status", "is_featured", "order")
    list_editable = ("is_featured", "order", "status")
    list_filter = ("category", "status", "org")
    search_fields = ("title", "stack_tags")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ProjectMediaInline]

    def save_formset(self, request, form, formset, change):
        super().save_formset(request, form, formset, change)
        if formset.model is not ProjectMedia:
            return
        # A Vercel não guarda uploads: o arquivo precisa estar versionado em static/.
        # Só avisa, porque dentro da function da Vercel o static/ pode não estar disponível.
        for media in formset.instance.media.all():
            if not media.file_exists():
                messages.warning(request, f"Arquivo não encontrado em static/: {media.path}")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("org", "role", "start", "end", "order")
    list_editable = ("order",)
    filter_horizontal = ("projects",)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "order")
    list_editable = ("order",)
    list_filter = ("category",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "subject", "created_at", "read")
    list_filter = ("read",)
    readonly_fields = ("name", "email", "subject", "body", "created_at")
    actions = ["mark_read"]

    def mark_read(self, request, queryset):
        queryset.update(read=True)
    mark_read.short_description = "Marcar como lida"


@admin.register(PageView)
class PageViewAdmin(admin.ModelAdmin):
    """Só leitura: os números vêm do PageViewMiddleware. No topo, totais e páginas mais vistas."""

    list_display = ("day", "path", "count")
    list_filter = ("day",)
    search_fields = ("path",)
    date_hierarchy = "day"
    list_per_page = 50

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        today = timezone.localdate()
        qs = PageView.objects.all()

        def total(since=None):
            q = qs.filter(day__gte=since) if since else qs
            return q.aggregate(n=Sum("count"))["n"] or 0

        last30 = today - datetime.timedelta(days=29)
        extra_context = {
            **(extra_context or {}),
            "title": "Visualizações do site",
            "totals": [
                ("today", "Hoje", total(today)),
                ("7d", "Últimos 7 dias", total(today - datetime.timedelta(days=6))),
                ("30d", "Últimos 30 dias", total(last30)),
                ("all", "Desde o início", total()),
            ],
            "top_pages": qs.filter(day__gte=last30).values("path").annotate(n=Sum("count")).order_by("-n")[:10],
        }
        return super().changelist_view(request, extra_context=extra_context)
