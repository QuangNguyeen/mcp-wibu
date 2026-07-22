"""SQLAlchemy index-run repository."""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from engineering_mcp.domain.errors import IndexNotFoundError
from engineering_mcp.domain.models.metadata import IndexRunMetadata, IndexStatistics
from engineering_mcp.shared.security import sanitize_error_message
from engineering_mcp.infrastructure.relational.models import IndexRunModel


class SQLAlchemyIndexRunRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def get_latest_for_project(self, project_id: str) -> IndexRunMetadata | None:
        with self._session_factory() as session:
            stmt = (
                select(IndexRunModel)
                .where(IndexRunModel.project_id == project_id)
                .order_by(desc(IndexRunModel.started_at), desc(IndexRunModel.id))
                .limit(1)
            )
            model = session.execute(stmt).scalar_one_or_none()
            return _to_domain(model) if model is not None else None

    def create(self, index_run: IndexRunMetadata) -> IndexRunMetadata:
        with self._session_factory() as session:
            model = IndexRunModel(
                project_id=index_run.project_id,
                repository_id=index_run.repository_id,
                commit_hash=index_run.commit_hash,
                branch_name=index_run.branch_name,
                indexer_version=index_run.indexer_version,
                status=index_run.status,
                started_at=index_run.started_at or datetime.now(UTC),
                files_scanned=index_run.files_scanned,
                symbols_found=index_run.symbols_found,
                error_message=index_run.error_message,
            )
            session.add(model)
            session.commit()
            session.refresh(model)
            return _to_domain(model)

    def mark_completed(self, index_run_id: int, statistics: IndexStatistics) -> None:
        with self._session_factory() as session:
            model = session.get(IndexRunModel, index_run_id)
            if model is None:
                raise IndexNotFoundError(f"Index run {index_run_id} was not found.")
            model.status = "COMPLETED"
            model.completed_at = datetime.now(UTC)
            model.files_scanned = statistics.files_scanned
            model.symbols_found = statistics.symbols_found
            model.error_message = None
            session.commit()

    def mark_failed(self, index_run_id: int, error_message: str) -> None:
        with self._session_factory() as session:
            model = session.get(IndexRunModel, index_run_id)
            if model is None:
                raise IndexNotFoundError(f"Index run {index_run_id} was not found.")
            model.status = "FAILED"
            model.completed_at = datetime.now(UTC)
            model.error_message = sanitize_error_message(error_message)
            session.commit()


def _to_domain(model: IndexRunModel) -> IndexRunMetadata:
    return IndexRunMetadata(
        id=model.id,
        project_id=model.project_id,
        repository_id=model.repository_id,
        commit_hash=model.commit_hash,
        branch_name=model.branch_name,
        indexer_version=model.indexer_version,
        status=model.status,
        started_at=model.started_at,
        completed_at=model.completed_at,
        files_scanned=model.files_scanned,
        symbols_found=model.symbols_found,
        error_message=model.error_message,
    )
