"""Primary/driving adapter: translates HTTP requests into calls to the
application layer's use cases, and use case results back into HTTP
responses.

No business rule lives here -- only request parsing, delegation and
response shaping. Use cases are pulled from ``container.py`` instead
of being instantiated by hand, so a view never needs to know which
concrete repository or notifier is behind a port.
"""
from __future__ import annotations

from typing import Callable, TypeVar

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tasks import container
from apps.tasks.application.dtos import (
    AssignTaskInput,
    ChangeTaskStatusInput,
    CreateProjectInput,
    CreateTaskInput,
)
from apps.tasks.domain.entities import Project, Task, TaskStatus
from apps.tasks.domain.exceptions import DomainError, EntityNotFoundError
from apps.tasks.infrastructure.api.serializers import (
    AssignTaskSerializer,
    ChangeTaskStatusSerializer,
    CreateProjectSerializer,
    CreateTaskSerializer,
    ProjectOutputSerializer,
    TaskOutputSerializer,
)


def _project_to_dict(project: Project) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "owner_id": project.owner_id,
        "created_at": project.created_at,
    }


def _task_to_dict(task: Task) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status.value,
        "project_id": task.project_id,
        "assignee_id": task.assignee_id,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
    }


_T = TypeVar("_T")


def _run_use_case(action: Callable[[], _T]) -> tuple[_T | None, Response | None]:
    """Run a use case and translate the domain errors every endpoint
    needs to handle into the matching HTTP response, so each view only
    states what's specific to it.

    Returns ``(result, None)`` on success or ``(None, error_response)``
    on failure -- callers check the second element once instead of
    repeating the same ``try/except EntityNotFoundError/DomainError``
    block.
    """
    try:
        return action(), None
    except EntityNotFoundError as exc:
        return None, Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
    except DomainError as exc:
        return None, Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)


class ProjectListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        projects = container.list_owner_projects_use_case().execute(request.user.id)
        data = [_project_to_dict(p) for p in projects]
        return Response(ProjectOutputSerializer(data, many=True).data)

    def post(self, request):
        serializer = CreateProjectSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        project = container.create_project_use_case().execute(
            CreateProjectInput(
                name=serializer.validated_data["name"],
                description=serializer.validated_data.get("description", ""),
                owner_id=request.user.id,
            )
        )
        return Response(ProjectOutputSerializer(_project_to_dict(project)).data, status=status.HTTP_201_CREATED)


class ProjectDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, project_id: int):
        project, error = _run_use_case(lambda: container.get_project_use_case().execute(project_id))
        if error:
            return error
        return Response(ProjectOutputSerializer(_project_to_dict(project)).data)

    def delete(self, request, project_id: int):
        container.delete_project_use_case().execute(project_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectTaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, project_id: int):
        tasks = container.list_project_tasks_use_case().execute(project_id)
        data = [_task_to_dict(t) for t in tasks]
        return Response(TaskOutputSerializer(data, many=True).data)

    def post(self, request, project_id: int):
        serializer = CreateTaskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task, error = _run_use_case(
            lambda: container.create_task_use_case().execute(
                CreateTaskInput(
                    title=serializer.validated_data["title"],
                    description=serializer.validated_data.get("description", ""),
                    project_id=project_id,
                    assignee_id=serializer.validated_data.get("assignee_id"),
                )
            )
        )
        if error:
            return error

        return Response(TaskOutputSerializer(_task_to_dict(task)).data, status=status.HTTP_201_CREATED)


class TaskStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, task_id: int):
        serializer = ChangeTaskStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task, error = _run_use_case(
            lambda: container.change_task_status_use_case().execute(
                ChangeTaskStatusInput(
                    task_id=task_id,
                    new_status=TaskStatus(serializer.validated_data["status"]),
                )
            )
        )
        if error:
            return error

        return Response(TaskOutputSerializer(_task_to_dict(task)).data)


class TaskAssignmentView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, task_id: int):
        serializer = AssignTaskSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task, error = _run_use_case(
            lambda: container.assign_task_use_case().execute(
                AssignTaskInput(task_id=task_id, assignee_id=serializer.validated_data["assignee_id"])
            )
        )
        if error:
            return error

        return Response(TaskOutputSerializer(_task_to_dict(task)).data)


class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def delete(self, request, task_id: int):
        container.delete_task_use_case().execute(task_id)
        return Response(status=status.HTTP_204_NO_CONTENT)
