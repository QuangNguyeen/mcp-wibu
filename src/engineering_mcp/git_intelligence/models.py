"""Git intelligence models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass(frozen=True, slots=True)
class TaskId:
    raw: str
    normalized: str


@dataclass(frozen=True, slots=True)
class TaskCommit:
    sha: str
    short_sha: str
    message: str
    author_name: str | None
    author_email: str | None
    committed_at: datetime | None
    parent_shas: tuple[str, ...]
    is_merge: bool = False


@dataclass(frozen=True, slots=True)
class ChangedFile:
    path: str
    old_path: str | None
    change_type: str
    classification: str
    insertions: int = 0
    deletions: int = 0
    is_binary: bool = False
    patch: str | None = None


@dataclass(frozen=True, slots=True)
class CommitDiff:
    commit: TaskCommit
    files: tuple[ChangedFile, ...]
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class TaskChangeSummary:
    task_id: str
    commit_count: int
    commits: tuple[TaskCommit, ...]
    changed_files: tuple[str, ...]
    statistics: dict[str, int]
    technical_changes: tuple[str, ...]
    database_impact: tuple[dict[str, object], ...]
    tests: dict[str, list[str]]
    warnings: tuple[str, ...] = field(default_factory=tuple)
