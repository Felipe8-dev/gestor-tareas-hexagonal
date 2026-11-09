from django.urls import path

from apps.tasks.infrastructure.api.views import (
    ProjectDetailView,
    ProjectListCreateView,
    ProjectTaskListCreateView,
    TaskAssignmentView,
    TaskDetailView,
    TaskStatusView,
)

urlpatterns = [
    path("projects/", ProjectListCreateView.as_view(), name="project-list-create"),
    path("projects/<int:project_id>/", ProjectDetailView.as_view(), name="project-detail"),
    path("projects/<int:project_id>/tasks/", ProjectTaskListCreateView.as_view(), name="project-task-list-create"),
    path("tasks/<int:task_id>/", TaskDetailView.as_view(), name="task-detail"),
    path("tasks/<int:task_id>/status/", TaskStatusView.as_view(), name="task-status"),
    path("tasks/<int:task_id>/assignment/", TaskAssignmentView.as_view(), name="task-assignment"),
]
