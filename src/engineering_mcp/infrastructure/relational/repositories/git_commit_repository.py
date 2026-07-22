"""SQLAlchemy Git metadata repository."""

from __future__ import annotations

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from engineering_mcp.domain.repositories.git_commit_repository import (
    GitChangedFileMetadata,
    GitCommitMetadata,
)
from engineering_mcp.infrastructure.relational.models import (
    GitCommitFileModel,
    GitCommitModel,
    TaskCommitLinkModel,
)


class SQLAlchemyGitCommitRepository:
    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def save_commit(self, commit: GitCommitMetadata) -> None:
        with self._session_factory() as session:
            model = session.get(GitCommitModel, commit.id)
            if model is None:
                model = GitCommitModel(
                    id=commit.id,
                    project_id=commit.project_id,
                    sha=commit.sha,
                    short_sha=commit.short_sha,
                    message=commit.message,
                )
                session.add(model)
            model.short_sha = commit.short_sha
            model.message = commit.message
            model.author_name = commit.author_name
            model.author_email = commit.author_email
            model.committed_at = commit.committed_at
            model.parent_shas = commit.parent_shas
            model.is_merge = commit.is_merge
            session.commit()

    def save_changed_files(self, files: list[GitChangedFileMetadata]) -> None:
        if not files:
            return
        with self._session_factory() as session:
            for file in files:
                session.add(
                    GitCommitFileModel(
                        commit_id=file.commit_id,
                        path=file.path,
                        old_path=file.old_path,
                        change_type=file.change_type,
                        insertions=file.insertions,
                        deletions=file.deletions,
                        is_binary=file.is_binary,
                    )
                )
            session.commit()

    def get_by_task(self, task_database_id: str) -> list[GitCommitMetadata]:
        with self._session_factory() as session:
            stmt = (
                select(GitCommitModel)
                .join(TaskCommitLinkModel, TaskCommitLinkModel.commit_id == GitCommitModel.id)
                .where(TaskCommitLinkModel.task_id == task_database_id)
                .order_by(GitCommitModel.committed_at.asc(), GitCommitModel.sha.asc())
            )
            return [_to_domain(model) for model in session.execute(stmt).scalars()]


def _to_domain(model: GitCommitModel) -> GitCommitMetadata:
    return GitCommitMetadata(
        id=model.id,
        project_id=model.project_id,
        sha=model.sha,
        short_sha=model.short_sha,
        message=model.message,
        author_name=model.author_name,
        author_email=model.author_email,
        committed_at=model.committed_at,
        parent_shas=model.parent_shas,
        is_merge=model.is_merge,
    )
