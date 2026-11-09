"""Data Transfer Objects used at the boundary of the application layer.

Use cases accept and return DTOs instead of ORM models or DRF
serializer data, so the application layer never leaks an
infrastructure type back out to its callers.
"""
from __future__ import annotations

from dataclasses import dataclass

from apps.tasks.domain.entities import TaskStatus


@dataclass(frozen=True)
class CreateProjectInput:
    name: str
    description: str
    owner_id: int


@dataclass(frozen=True)
class CreateTaskInput:
    title: str
    description: str
    project_id: int
    assignee_id: int | None = None


@dataclass(frozen=True)
class ChangeTaskStatusInput:
    task_id: int
    new_status: TaskStatus


@dataclass(frozen=True)
class AssignTaskInput:
    task_id: int
    assignee_id: int | None
