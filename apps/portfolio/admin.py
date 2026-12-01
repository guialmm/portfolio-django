from django.contrib import admin, messages

from .models import Experience, Message, Project, ProjectMedia, Skill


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
