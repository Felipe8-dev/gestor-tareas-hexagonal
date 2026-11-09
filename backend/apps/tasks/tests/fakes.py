"""In-memory fakes for the domain ports.

Because use cases depend on abstractions (``TaskRepository``,
``ProjectRepository``, ``NotificationPort``) rather than Django ORM
classes, they can be tested with these simple in-memory
implementations -- no database required (this is the practical payoff
of the Dependency Inversion Principle).
"""
from __future__ import annotations

from apps.tasks.domain.entities import Project, Task
from apps.tasks.domain.ports import NotificationPort, ProjectRepository, TaskRepository


class FakeProjectRepository(ProjectRepository):
    def __init__(self) -> None:
        self._projects: dict[int, Project] = {}
        self._next_id = 1

    def get_by_id(self, project_id: int) -> Project | None:
        return self._projects.get(project_id)

    def list_by_owner(self, owner_id: int) -> list[Project]:
        return [p for p in self._projects.values() if p.owner_id == owner_id]

    def save(self, project: Project) -> Project:
        if project.id is None:
            project.id = self._next_id
            self._next_id += 1
        self._projects[project.id] = project
        return project

    def delete(self, project_id: int) -> None:
        self._projects.pop(project_id, None)


class FakeTaskRepository(TaskRepository):
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def get_by_id(self, task_id: int) -> Task | None:
        return self._tasks.get(task_id)

    def list_by_project(self, project_id: int) -> list[Task]:
        return [t for t in self._tasks.values() if t.project_id == project_id]

    def list_by_assignee(self, assignee_id: int) -> list[Task]:
        return [t for t in self._tasks.values() if t.assignee_id == assignee_id]

    def save(self, task: Task) -> Task:
        if task.id is None:
            task.id = self._next_id
            self._next_id += 1
        self._tasks[task.id] = task
        return task

    def delete(self, task_id: int) -> None:
        self._tasks.pop(task_id, None)


class SpyNotifier(NotificationPort):
    def __init__(self) -> None:
        self.completed_tasks: list[Task] = []

    def notify_task_completed(self, task: Task) -> None:
        self.completed_tasks.append(task)
