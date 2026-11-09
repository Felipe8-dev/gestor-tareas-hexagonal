"""Django ORM models.

These are infrastructure, not domain: they only exist to persist the
domain entities declared in ``apps.tasks.domain.entities``. No use
case or domain rule references these classes directly.
"""
from django.conf import settings
from django.db import models

from apps.tasks.domain.entities import TaskStatus


class ProjectModel(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_projects")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "projects"
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return self.name


class TaskModel(models.Model):
    STATUS_CHOICES = [(status.value, status.value) for status in TaskStatus]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=TaskStatus.TODO.value)
    project = models.ForeignKey(ProjectModel, on_delete=models.CASCADE, related_name="tasks")
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tasks",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "tasks"
        ordering = ["-created_at"]

    def __str__(self) -> str:  # pragma: no cover
        return self.title
