"""Composition root for the ``tasks`` bounded context.

This is the *only* module allowed to know about both the abstract
ports and their concrete infrastructure implementations. Everywhere
else in the application layer depends on the ports in
``apps.tasks.domain.ports``; this module is where those abstractions
get bound to a real adapter, and it's the single place to touch when
swapping one (e.g. console notifications for email).
"""
from __future__ import annotations

from functools import lru_cache

from apps.tasks.application.use_cases.project_use_cases import (
    CreateProjectUseCase,
    DeleteProjectUseCase,
    GetProjectUseCase,
    ListOwnerProjectsUseCase,
)
from apps.tasks.application.use_cases.task_use_cases import (
    AssignTaskUseCase,
    ChangeTaskStatusUseCase,
    CreateTaskUseCase,
    DeleteTaskUseCase,
    ListProjectTasksUseCase,
)
from apps.tasks.domain.ports import NotificationPort, ProjectRepository, TaskRepository
from apps.tasks.infrastructure.notifications.console_notifier import ConsoleNotificationAdapter
from apps.tasks.infrastructure.persistence.repositories import (
    DjangoProjectRepository,
    DjangoTaskRepository,
)


@lru_cache(maxsize=1)
def get_project_repository() -> ProjectRepository:
    return DjangoProjectRepository()


@lru_cache(maxsize=1)
def get_task_repository() -> TaskRepository:
    return DjangoTaskRepository()


@lru_cache(maxsize=1)
def get_notifier() -> NotificationPort:
    # Swap for EmailNotificationAdapter() to change delivery channel
    # without touching any use case.
    return ConsoleNotificationAdapter()


def create_project_use_case() -> CreateProjectUseCase:
    return CreateProjectUseCase(get_project_repository())


def list_owner_projects_use_case() -> ListOwnerProjectsUseCase:
    return ListOwnerProjectsUseCase(get_project_repository())


def get_project_use_case() -> GetProjectUseCase:
    return GetProjectUseCase(get_project_repository())


def delete_project_use_case() -> DeleteProjectUseCase:
    return DeleteProjectUseCase(get_project_repository())


def create_task_use_case() -> CreateTaskUseCase:
    return CreateTaskUseCase(get_task_repository(), get_project_repository())


def list_project_tasks_use_case() -> ListProjectTasksUseCase:
    return ListProjectTasksUseCase(get_task_repository())


def change_task_status_use_case() -> ChangeTaskStatusUseCase:
    return ChangeTaskStatusUseCase(get_task_repository(), get_notifier())


def assign_task_use_case() -> AssignTaskUseCase:
    return AssignTaskUseCase(get_task_repository())


def delete_task_use_case() -> DeleteTaskUseCase:
    return DeleteTaskUseCase(get_task_repository())
