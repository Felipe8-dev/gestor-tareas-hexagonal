"""Pure domain tests: no Django test runner dependency needed here
since these entities have zero infrastructure dependencies."""
import pytest

from apps.tasks.domain.entities import Task, TaskStatus
from apps.tasks.domain.exceptions import InvalidTaskTransitionError, TaskAssignmentError


def make_task(status: TaskStatus = TaskStatus.TODO) -> Task:
    return Task(id=1, title="Sample", description="", status=status, project_id=1)


def test_task_requires_a_title():
    with pytest.raises(ValueError):
        Task(id=1, title="  ", description="", status=TaskStatus.TODO, project_id=1)


def test_valid_transition_todo_to_in_progress():
    task = make_task(TaskStatus.TODO)
    task.change_status(TaskStatus.IN_PROGRESS)
    assert task.status == TaskStatus.IN_PROGRESS


def test_invalid_transition_todo_to_done_is_rejected():
    task = make_task(TaskStatus.TODO)
    with pytest.raises(InvalidTaskTransitionError):
        task.change_status(TaskStatus.DONE)


def test_archived_task_cannot_transition_anywhere():
    task = make_task(TaskStatus.ARCHIVED)
    with pytest.raises(InvalidTaskTransitionError):
        task.change_status(TaskStatus.TODO)


def test_archived_task_cannot_be_assigned():
    task = make_task(TaskStatus.ARCHIVED)
    with pytest.raises(TaskAssignmentError):
        task.assign_to(42)


def test_completed_task_reports_is_completed():
    task = make_task(TaskStatus.IN_PROGRESS)
    task.change_status(TaskStatus.DONE)
    assert task.is_completed()
