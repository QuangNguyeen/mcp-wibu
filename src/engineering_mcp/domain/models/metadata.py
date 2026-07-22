"""Storage-neutral metadata models."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class ProjectMetadata:
    id: str
    name: str
    description: str | None = None


@dataclass(frozen=True, slots=True)
class IndexStatistics:
    files_scanned: int = 0
    symbols_found: int = 0


@dataclass(frozen=True, slots=True)
class IndexRunMetadata:
    id: int
    project_id: str
    status: str
    repository_id: str | None = None
    commit_hash: str | None = None
    branch_name: str | None = None
    indexer_version: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    files_scanned: int = 0
    symbols_found: int = 0
    error_message: str | None = None
