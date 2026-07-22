"""SQLAlchemy source file metadata repository."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from engineering_mcp.domain.repositories.source_file_repository import SourceFileMetadata
from engineering_mcp.infrastructure.relational.models import SourceFileModel


class SQLAlchemySourceFileRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def upsert_many(self, files: list[SourceFileMetadata]) -> None:
        if not files:
            return
        with self._session_factory() as session:
            for file in files:
                stmt = select(SourceFileModel).where(
                    SourceFileModel.project_id == file.project_id,
                    SourceFileModel.repository_id == file.repository_id,
                    SourceFileModel.path == file.path,
                )
                model = session.execute(stmt).scalar_one_or_none()
                if model is None:
                    model = SourceFileModel(
                        project_id=file.project_id,
                        repository_id=file.repository_id,
                        path=file.path,
                        content_hash=file.content_hash,
                    )
                    session.add(model)
                model.content_hash = file.content_hash
                model.last_indexed_commit = file.last_indexed_commit
                model.last_indexed_at = file.last_indexed_at or datetime.now(UTC)
            session.commit()

    def get(self, project_id: str, repository_id: str, path: str) -> SourceFileMetadata | None:
        with self._session_factory() as session:
            model = session.execute(
                select(SourceFileModel).where(
                    SourceFileModel.project_id == project_id,
                    SourceFileModel.repository_id == repository_id,
                    SourceFileModel.path == path,
                )
            ).scalar_one_or_none()
            if model is None:
                return None
            return SourceFileMetadata(
                project_id=model.project_id,
                repository_id=model.repository_id,
                path=model.path,
                content_hash=model.content_hash,
                last_indexed_commit=model.last_indexed_commit,
                last_indexed_at=model.last_indexed_at,
            )
