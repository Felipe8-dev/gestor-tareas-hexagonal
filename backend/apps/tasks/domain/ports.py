"""Ports: abstract contracts that the application layer depends on.

This is the hinge of the hexagonal architecture. The application layer
(use cases) only ever talks to these interfaces (Dependency Inversion
Principle). Infrastructure adapters implement them later -- Django ORM
repositories, a notification service, etc. -- and get wired in by the
composition root (``container.py``), never imported directly by a use
case.

Interfaces are also split by responsibility (reader vs. writer) so a
consumer that only needs to read data is not forced to depend on
write methods it will never call (Interface Segregation Principle).
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from apps.tasks.domain.entities import Project, Task


class ProjectReader(ABC):
    @abstractmethod
    def get_by_id(self, project_id: int) -> Project | None:
        ...

    @abstractmethod
    def list_by_owner(self, owner_id: int) -> list[Project]:
        ...


class ProjectWriter(ABC):
    @abstractmethod
    def save(self, project: Project) -> Project:
        ...

    @abstractmethod
    def delete(self, project_id: int) -> None:
        ...


class ProjectRepository(ProjectReader, ProjectWriter, ABC):
    """Full repository contract, for adapters that support both sides."""


class TaskReader(ABC):
    @abstractmethod
    def get_by_id(self, task_id: int) -> Task | None:
        ...

    @abstractmethod
    def list_by_project(self, project_id: int) -> list[Task]:
        ...

    @abstractmethod
    def list_by_assignee(self, assignee_id: int) -> list[Task]:
        ...


class TaskWriter(ABC):
    @abstractmethod
    def save(self, task: Task) -> Task:
        ...

    @abstractmethod
    def delete(self, task_id: int) -> None:
        ...


class TaskRepository(TaskReader, TaskWriter, ABC):
    """Full repository contract, for adapters that support both sides."""


class NotificationPort(ABC):
    """Secondary/driven port for notifying interested parties.

    Open/Closed Principle in practice: new channels (email, Slack,
    push notifications...) are added as new adapters implementing this
    port. No use case has to change to support a new channel.
    """

    @abstractmethod
    def notify_task_completed(self, task: Task) -> None:
        ...
