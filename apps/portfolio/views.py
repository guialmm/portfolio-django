from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Experience, Project, Skill
from .forms import ContactForm


def _with_media(projects):
    """Calcula as mídias visíveis uma vez por projeto (cada checagem olha o disco/manifest)."""
    for p in projects:
        p.shown_media = p.visible_media()
    return projects


def home(request):
    projects = _with_media(list(Project.objects.prefetch_related("media")))
    featured = [p for p in projects if p.is_featured and (p.shown_media or p.architecture_nodes())]
    featured_ids = {p.pk for p in featured}
    archive = sorted(
        (p for p in projects if p.pk not in featured_ids),
        key=lambda p: (-(p.year or 0), p.order),
    )
    return render(request, "portfolio/home.html", {
        "featured": featured,
        "archive": archive,
        "experiences": Experience.objects.prefetch_related("projects"),
    })


def project_list(request):
    category = request.GET.get("cat", "")
    all_projects = Project.objects.all()
    used = set(all_projects.values_list("category", flat=True))
    categories = [(c, label) for c, label in Project.CATEGORY_CHOICES if c in used]
    projects = all_projects.filter(category=category) if category else all_projects
    projects = sorted(projects, key=lambda p: (not p.is_featured, -(p.year or 0), p.order))

    return render(request, "portfolio/project_list.html", {
        "projects": projects,
        "categories": categories,
        "active_cat": category,
        "total": all_projects.count(),
    })


def project_detail(request, slug):
    project = get_object_or_404(Project.objects.prefetch_related("media"), slug=slug)
    ordered = list(Project.objects.values_list("slug", "title"))
    idx = [s for s, _ in ordered].index(project.slug)
    prev_project = ordered[idx - 1] if idx > 0 else None
    next_project = ordered[idx + 1] if idx + 1 < len(ordered) else None

    return render(request, "portfolio/project_detail.html", {
        "project": project,
        "media": project.visible_media(),
        "prev_project": {"slug": prev_project[0], "title": prev_project[1]} if prev_project else None,
        "next_project": {"slug": next_project[0], "title": next_project[1]} if next_project else None,
    })


def stack(request):
    active_cat = request.GET.get("cat", "")
    skills = Skill.objects.all()
    if active_cat:
        skills = skills.filter(category=active_cat)

    categories = Skill.CATEGORY_CHOICES
    skill_count = Skill.objects.count()

    return render(request, "portfolio/stack.html", {
        "skills": skills,
        "categories": categories,
        "active_cat": active_cat,
        "skill_count": skill_count,
    })


def contact(request):
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Mensagem enviada com sucesso!")
            return redirect("contact")
    else:
        form = ContactForm()

    return render(request, "portfolio/contact.html", {"form": form})
