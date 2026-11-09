"""Use cases for the Task aggregate."""
from __future__ import annotations

from apps.tasks.application.dtos import (
    AssignTaskInput,
    ChangeTaskStatusInput,
    CreateTaskInput,
)
from apps.tasks.domain.entities import Task, TaskStatus
from apps.tasks.domain.exceptions import EntityNotFoundError
from apps.tasks.domain.ports import NotificationPort, ProjectRepository, TaskRepository


class CreateTaskUseCase:
    def __init__(self, task_repository: TaskRepository, project_repository: ProjectRepository) -> None:
        self._tasks = task_repository
        self._projects = project_repository

    def execute(self, data: CreateTaskInput) -> Task:
        if self._projects.get_by_id(data.project_id) is None:
            raise EntityNotFoundError(f"Project {data.project_id} does not exist")

        task = Task(
            id=None,
            title=data.title,
            description=data.description,
            status=TaskStatus.TODO,
            project_id=data.project_id,
            assignee_id=data.assignee_id,
        )
        return self._tasks.save(task)


class ListProjectTasksUseCase:
    def __init__(self, task_repository: TaskRepository) -> None:
        self._tasks = task_repository

    def execute(self, project_id: int) -> list[Task]:
        return self._tasks.list_by_project(project_id)


class ChangeTaskStatusUseCase:
    """Demonstrates OCP/DIP together: the notification channel is a port,
    so swapping console notifications for email (or adding both) never
    touches this use case."""

    def __init__(self, task_repository: TaskRepository, notifier: NotificationPort) -> None:
        self._tasks = task_repository
        self._notifier = notifier

    def execute(self, data: ChangeTaskStatusInput) -> Task:
        task = self._tasks.get_by_id(data.task_id)
        if task is None:
            raise EntityNotFoundError(f"Task {data.task_id} does not exist")

        task.change_status(data.new_status)
        saved_task = self._tasks.save(task)

        if saved_task.is_completed():
            self._notifier.notify_task_completed(saved_task)

        return saved_task


class AssignTaskUseCase:
    def __init__(self, task_repository: TaskRepository) -> None:
        self._tasks = task_repository

    def execute(self, data: AssignTaskInput) -> Task:
        task = self._tasks.get_by_id(data.task_id)
        if task is None:
            raise EntityNotFoundError(f"Task {data.task_id} does not exist")

        task.assign_to(data.assignee_id)
        return self._tasks.save(task)


class DeleteTaskUseCase:
    def __init__(self, task_repository: TaskRepository) -> None:
        self._tasks = task_repository

    def execute(self, task_id: int) -> None:
        self._tasks.delete(task_id)
