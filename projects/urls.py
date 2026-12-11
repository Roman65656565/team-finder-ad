from django.urls import path

from . import views

app_name = "projects"

urlpatterns = [
    path("", views.index, name="index"),
    path("create/", views.create_project, name="create"),
    path("<int:project_id>/favorite/", views.toggle_favorite, name="toggle_favorite"),
]