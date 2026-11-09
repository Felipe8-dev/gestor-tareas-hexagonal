"""Core domain: entities and value objects.

Nothing in this module imports Django, DRF or any infrastructure
concern. It is pure Python so the business rules can be unit-tested
and reused regardless of how the application is delivered.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from apps.tasks.domain.exceptions import InvalidTaskTransitionError, TaskAssignmentError


class TaskStatus(str, Enum):
    """Value object representing the lifecycle of a Task."""

    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    ARCHIVED = "ARCHIVED"


# Allowed transitions, expressed once so every use case that changes a
# task's status goes through the same rule (Single Responsibility:
# the Task entity is the only place that knows what a valid move is).
_ALLOWED_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.TODO: frozenset({TaskStatus.IN_PROGRESS, TaskStatus.ARCHIVED}),
    TaskStatus.IN_PROGRESS: frozenset({TaskStatus.TODO, TaskStatus.DONE, TaskStatus.ARCHIVED}),
    TaskStatus.DONE: frozenset({TaskStatus.IN_PROGRESS, TaskStatus.ARCHIVED}),
    TaskStatus.ARCHIVED: frozenset(),
}


@dataclass
class Project:
    """A Project groups tasks together under a single owner."""

    id: int | None
    name: str
    description: str
    owner_id: int
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("A project must have a non-empty name")


@dataclass
class Task:
    """A unit of work that belongs to a Project and can be assigned."""

    id: int | None
    title: str
    description: str
    status: TaskStatus
    project_id: int
    assignee_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.title or not self.title.strip():
            raise ValueError("A task must have a non-empty title")

    def change_status(self, new_status: TaskStatus) -> None:
        """Move the task to ``new_status`` if the transition is legal.

        Encapsulating this rule inside the entity (instead of letting
        callers set ``task.status = ...`` directly) is what keeps the
        domain from becoming an anemic set of DTOs.
        """
        if new_status == self.status:
            return
        if new_status not in _ALLOWED_TRANSITIONS[self.status]:
            raise InvalidTaskTransitionError(
                f"Cannot move task from {self.status.value} to {new_status.value}"
            )
        self.status = new_status

    def assign_to(self, user_id: int | None) -> None:
        """Assign (or unassign, when ``user_id`` is ``None``) this task."""
        if self.status == TaskStatus.ARCHIVED:
            raise TaskAssignmentError("Cannot assign an archived task")
        self.assignee_id = user_id

    def is_completed(self) -> bool:
        return self.status == TaskStatus.DONE
