"""Git commit metadata repository protocol."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class GitCommitMetadata:
    id: str
    project_id: str
    sha: str
    short_sha: str
    message: str
    author_name: str | None
    author_email: str | None
    committed_at: datetime | None
    parent_shas: str | None
    is_merge: bool = False


@dataclass(frozen=True, slots=True)
class GitChangedFileMetadata:
    commit_id: str
    path: str
    old_path: str | None
    change_type: str
    insertions: int = 0
    deletions: int = 0
    is_binary: bool = False


class GitCommitRepository(Protocol):
    def save_commit(self, commit: GitCommitMetadata) -> None:
        ...

    def save_changed_files(self, files: list[GitChangedFileMetadata]) -> None:
        ...

    def get_by_task(self, task_database_id: str) -> list[GitCommitMetadata]:
        ...
