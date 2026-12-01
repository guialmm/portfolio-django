from django.core.management.base import BaseCommand
from django.db import transaction

from apps.portfolio import content
from apps.portfolio.models import Experience, Project, ProjectMedia, Skill


class Command(BaseCommand):
    help = "Carrega o conteúdo de apps/portfolio/content.py no banco (upsert; pode rodar quantas vezes quiser)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--prune", action="store_true",
            help="Apaga projetos, experiências e skills que não estão em content.py.",
        )
        parser.add_argument(
            "--if-empty", action="store_true",
            help="Só carrega se ainda não houver experiências no banco (primeiro deploy). "
                 "Usado no build da Vercel para não sobrescrever o que for editado no admin.",
        )

    @transaction.atomic
    def handle(self, *args, prune=False, if_empty=False, **options):
        if if_empty and Experience.objects.exists():
            self.stdout.write("conteúdo já carregado; nada a fazer (--if-empty)")
            return
        media_count = 0
        for data in content.PROJECTS:
            data = dict(data)
            media = data.pop("media")
            slug = data.pop("slug")
            project, _ = Project.objects.update_or_create(slug=slug, defaults=data)
            paths = []
            for order, m in enumerate(media):
                ProjectMedia.objects.update_or_create(project=project, path=m["path"], defaults={**m, "order": order})
                paths.append(m["path"])
            project.media.exclude(path__in=paths).delete()
            media_count += len(paths)

        for data in content.EXPERIENCES:
            data = dict(data)
            slugs = data.pop("project_slugs")
            exp, _ = Experience.objects.update_or_create(org=data.pop("org"), role=data.pop("role"), defaults=data)
            exp.projects.set(Project.objects.filter(slug__in=slugs))

        for data in content.SKILLS:
            Skill.objects.update_or_create(name=data["name"], category=data["category"], defaults={"order": data["order"]})

        if prune:
            Project.objects.exclude(slug__in=[p["slug"] for p in content.PROJECTS]).delete()
            keep = {(e["org"], e["role"]) for e in content.EXPERIENCES}
            for e in Experience.objects.all():
                if (e.org, e.role) not in keep:
                    e.delete()
            keep = {(s["name"], s["category"]) for s in content.SKILLS}
            for s in Skill.objects.all():
                if (s.name, s.category) not in keep:
                    s.delete()

        self.stdout.write(
            f"projetos: {Project.objects.count()}, mídias: {media_count}, "
            f"experiências: {Experience.objects.count()}, skills: {Skill.objects.count()}"
        )
