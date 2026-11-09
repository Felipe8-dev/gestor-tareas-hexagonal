"""Driven adapters: Django ORM implementations of the domain ports.

Each repository's only job is translating between the domain entity
and the Django model (the mapper functions below) and delegating
persistence to the ORM. If the project ever moved from PostgreSQL to
another store, only this module -- not the domain or application
layers -- would need to change (Liskov Substitution: any
``TaskRepository``/``ProjectRepository`` implementation is
interchangeable from a use case's point of view).
"""
from __future__ import annotations

from apps.tasks.domain.entities import Project, Task, TaskStatus
from apps.tasks.domain.ports import ProjectRepository, TaskRepository
from apps.tasks.infrastructure.persistence.models import ProjectModel, TaskModel


def _project_to_domain(model: ProjectModel) -> Project:
    return Project(
        id=model.id,
        name=model.name,
        description=model.description,
        owner_id=model.owner_id,
        created_at=model.created_at,
    )


def _task_to_domain(model: TaskModel) -> Task:
    return Task(
        id=model.id,
        title=model.title,
        description=model.description,
        status=TaskStatus(model.status),
        project_id=model.project_id,
        assignee_id=model.assignee_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


class DjangoProjectRepository(ProjectRepository):
    def get_by_id(self, project_id: int) -> Project | None:
        model = ProjectModel.objects.filter(id=project_id).first()
        return _project_to_domain(model) if model else None

    def list_by_owner(self, owner_id: int) -> list[Project]:
        return [_project_to_domain(m) for m in ProjectModel.objects.filter(owner_id=owner_id)]

    def save(self, project: Project) -> Project:
        model, _ = ProjectModel.objects.update_or_create(
            id=project.id,
            defaults={
                "name": project.name,
                "description": project.description,
                "owner_id": project.owner_id,
            },
        )
        return _project_to_domain(model)

    def delete(self, project_id: int) -> None:
        ProjectModel.objects.filter(id=project_id).delete()


class DjangoTaskRepository(TaskRepository):
    def get_by_id(self, task_id: int) -> Task | None:
        model = TaskModel.objects.filter(id=task_id).first()
        return _task_to_domain(model) if model else None

    def list_by_project(self, project_id: int) -> list[Task]:
        return [_task_to_domain(m) for m in TaskModel.objects.filter(project_id=project_id)]

    def list_by_assignee(self, assignee_id: int) -> list[Task]:
        return [_task_to_domain(m) for m in TaskModel.objects.filter(assignee_id=assignee_id)]

    def save(self, task: Task) -> Task:
        model, _ = TaskModel.objects.update_or_create(
            id=task.id,
            defaults={
                "title": task.title,
                "description": task.description,
                "status": task.status.value,
                "project_id": task.project_id,
                "assignee_id": task.assignee_id,
            },
        )
        return _task_to_domain(model)

    def delete(self, task_id: int) -> None:
        TaskModel.objects.filter(id=task_id).delete()
