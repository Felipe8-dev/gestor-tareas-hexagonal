import pytest

from apps.tasks.application.dtos import (
    ChangeTaskStatusInput,
    CreateProjectInput,
    CreateTaskInput,
)
from apps.tasks.application.use_cases.project_use_cases import CreateProjectUseCase
from apps.tasks.application.use_cases.task_use_cases import ChangeTaskStatusUseCase, CreateTaskUseCase
from apps.tasks.domain.entities import TaskStatus
from apps.tasks.domain.exceptions import EntityNotFoundError
from apps.tasks.tests.fakes import FakeProjectRepository, FakeTaskRepository, SpyNotifier


@pytest.fixture
def project_repo():
    return FakeProjectRepository()


@pytest.fixture
def task_repo():
    return FakeTaskRepository()


def test_create_project_assigns_an_id(project_repo):
    use_case = CreateProjectUseCase(project_repo)
    project = use_case.execute(CreateProjectInput(name="Demo", description="", owner_id=1))
    assert project.id is not None


def test_create_task_fails_for_unknown_project(project_repo, task_repo):
    use_case = CreateTaskUseCase(task_repo, project_repo)
    with pytest.raises(EntityNotFoundError):
        use_case.execute(CreateTaskInput(title="X", description="", project_id=999))


def test_completing_a_task_notifies_through_the_port(project_repo, task_repo):
    project = CreateProjectUseCase(project_repo).execute(
        CreateProjectInput(name="Demo", description="", owner_id=1)
    )
    task = CreateTaskUseCase(task_repo, project_repo).execute(
        CreateTaskInput(title="Ship it", description="", project_id=project.id)
    )

    notifier = SpyNotifier()
    use_case = ChangeTaskStatusUseCase(task_repo, notifier)
    use_case.execute(ChangeTaskStatusInput(task_id=task.id, new_status=TaskStatus.IN_PROGRESS))
    assert notifier.completed_tasks == []

    use_case.execute(ChangeTaskStatusInput(task_id=task.id, new_status=TaskStatus.DONE))
    assert len(notifier.completed_tasks) == 1
    assert notifier.completed_tasks[0].id == task.id
