"""SQLAlchemy task summary repository."""

from __future__ import annotations

from collections.abc import Callable

from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from engineering_mcp.domain.repositories.task_summary_repository import (
    TaskMetadata,
    TaskSummaryMetadata,
)
from engineering_mcp.infrastructure.relational.models import (
    TaskChangeSummaryModel,
    TaskCommitLinkModel,
    TaskModel,
)


class SQLAlchemyTaskSummaryRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def save_task(self, task: TaskMetadata) -> None:
        with self._session_factory() as session:
            model = session.get(TaskModel, task.id)
            if model is None:
                model = TaskModel(
                    id=task.id,
                    project_id=task.project_id,
                    normalized_task_id=task.normalized_task_id,
                )
                session.add(model)
            model.title = task.title
            model.status = task.status
            session.commit()

    def link_commit(self, task_id: str, commit_id: str, match_source: str, confidence: float) -> None:
        with self._session_factory() as session:
            model = session.get(TaskCommitLinkModel, {"task_id": task_id, "commit_id": commit_id})
            if model is None:
                model = TaskCommitLinkModel(
                    task_id=task_id,
                    commit_id=commit_id,
                    match_source=match_source,
                    confidence=confidence,
                )
                session.add(model)
            model.match_source = match_source
            model.confidence = confidence
            session.commit()

    def save_summary(self, summary: TaskSummaryMetadata) -> None:
        with self._session_factory() as session:
            session.add(
                TaskChangeSummaryModel(
                    task_id=summary.task_id,
                    summary_version=summary.summary_version,
                    summary_json=summary.summary_json,
                )
            )
            session.commit()

    def get_latest_summary(self, task_id: str) -> TaskSummaryMetadata | None:
        with self._session_factory() as session:
            model = session.execute(
                select(TaskChangeSummaryModel)
                .where(TaskChangeSummaryModel.task_id == task_id)
                .order_by(desc(TaskChangeSummaryModel.updated_at), desc(TaskChangeSummaryModel.id))
                .limit(1)
            ).scalar_one_or_none()
            if model is None:
                return None
            return TaskSummaryMetadata(
                task_id=model.task_id,
                summary_version=model.summary_version,
                summary_json=model.summary_json,
            )
