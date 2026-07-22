"""SQLAlchemy repository configuration repository."""

from __future__ import annotations

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from engineering_mcp.domain.repositories.repository_repository import RepositoryMetadata
from engineering_mcp.infrastructure.relational.models import RepositoryModel


class SQLAlchemyRepositoryConfigurationRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def get(self, repository_id: str) -> RepositoryMetadata | None:
        with self._session_factory() as session:
            model = session.get(RepositoryModel, repository_id)
            return _to_domain(model) if model else None

    def get_for_project(self, project_id: str) -> list[RepositoryMetadata]:
        with self._session_factory() as session:
            models = session.execute(
                select(RepositoryModel).where(RepositoryModel.project_id == project_id)
            ).scalars()
            return [_to_domain(model) for model in models]

    def save(self, repository: RepositoryMetadata) -> None:
        with self._session_factory() as session:
            model = session.get(RepositoryModel, repository.id)
            if model is None:
                model = RepositoryModel(
                    id=repository.id,
                    project_id=repository.project_id,
                    name=repository.name,
                    path=repository.path,
                )
                session.add(model)
            model.name = repository.name
            model.path = repository.path
            model.default_branch = repository.default_branch
            session.commit()


def _to_domain(model: RepositoryModel) -> RepositoryMetadata:
    return RepositoryMetadata(
        id=model.id,
        project_id=model.project_id,
        name=model.name,
        path=model.path,
        default_branch=model.default_branch,
    )
