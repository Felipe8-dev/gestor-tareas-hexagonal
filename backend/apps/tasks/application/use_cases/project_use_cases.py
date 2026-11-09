"""Use cases for the Project aggregate.

Each use case has a single reason to change (Single Responsibility
Principle) and depends only on the abstract ports it needs, injected
through its constructor (Dependency Inversion Principle).
"""
from __future__ import annotations

from apps.tasks.application.dtos import CreateProjectInput
from apps.tasks.domain.entities import Project
from apps.tasks.domain.exceptions import EntityNotFoundError
from apps.tasks.domain.ports import ProjectRepository


class CreateProjectUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._projects = project_repository

    def execute(self, data: CreateProjectInput) -> Project:
        project = Project(
            id=None,
            name=data.name,
            description=data.description,
            owner_id=data.owner_id,
        )
        return self._projects.save(project)


class ListOwnerProjectsUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._projects = project_repository

    def execute(self, owner_id: int) -> list[Project]:
        return self._projects.list_by_owner(owner_id)


class GetProjectUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._projects = project_repository

    def execute(self, project_id: int) -> Project:
        project = self._projects.get_by_id(project_id)
        if project is None:
            raise EntityNotFoundError(f"Project {project_id} does not exist")
        return project


class DeleteProjectUseCase:
    def __init__(self, project_repository: ProjectRepository) -> None:
        self._projects = project_repository

    def execute(self, project_id: int) -> None:
        self._projects.delete(project_id)
