from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ProjectForm
from .models import Project


def index(request):
    projects_queryset = (
        Project.objects.select_related("author")
        .prefetch_related("participants", "favorites")
        .order_by("-created_at")
    )

    paginator = Paginator(projects_queryset, 12)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    favorite_ids = set()
    if request.user.is_authenticated:
        favorite_ids = set(
            request.user.favorite_projects.values_list("id", flat=True)
        )

    context = {
        "page_obj": page_obj,
        "favorite_ids": favorite_ids,
    }
    return render(request, "projects/project_list.html", context)


@require_POST
def toggle_favorite(request, project_id):
    if not request.user.is_authenticated:
        return redirect("admin:login")

    project = get_object_or_404(Project, pk=project_id)
    if request.user in project.favorites.all():
        project.favorites.remove(request.user)
    else:
        project.favorites.add(request.user)

    next_url = (
        request.POST.get("next")
        or request.META.get("HTTP_REFERER")
        or "projects:index"
    )
    return redirect(next_url)


@login_required(login_url="/admin/login/")
def create_project(request):
    if request.method == "POST":
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.author = request.user
            project.save()
            project.participants.add(request.user)
            return redirect("projects:index")
    else:
        form = ProjectForm()

    return render(request, "projects/create-project.html", {"form": form})