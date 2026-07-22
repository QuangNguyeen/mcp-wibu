"""SQLAlchemy project repository."""

from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.orm import Session

from engineering_mcp.domain.models.metadata import ProjectMetadata
from engineering_mcp.infrastructure.relational.models import ProjectModel


class SQLAlchemyProjectRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def get(self, project_id: str) -> ProjectMetadata | None:
        with self._session_factory() as session:
            model = session.get(ProjectModel, project_id)
            if model is None:
                return None
            return ProjectMetadata(
                id=model.id,
                name=model.name,
                description=model.description,
            )

    def save(self, project: ProjectMetadata) -> None:
        with self._session_factory() as session:
            model = session.get(ProjectModel, project.id)
            if model is None:
                model = ProjectModel(id=project.id, name=project.name)
                session.add(model)
            model.name = project.name
            model.description = project.description
            session.commit()
