"""Domain-level exceptions.

These are plain Python exceptions with no dependency on Django or any
framework, so the domain stays usable from any delivery mechanism
(REST API today, a CLI or a message consumer tomorrow).
"""


class DomainError(Exception):
    """Base class for every error raised by the domain layer."""


class EntityNotFoundError(DomainError):
    """Raised when a requested entity does not exist."""


class InvalidTaskTransitionError(DomainError):
    """Raised when a task is moved to a status it cannot reach from its
    current status (e.g. reopening a task that is already archived)."""


class TaskAssignmentError(DomainError):
    """Raised when a task cannot be assigned to the requested user."""
