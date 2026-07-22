"""Source file metadata repository protocol."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol


@dataclass(frozen=True, slots=True)
class SourceFileMetadata:
    project_id: str
    repository_id: str
    path: str
    content_hash: str
    last_indexed_commit: str | None = None
    last_indexed_at: datetime | None = None


class SourceFileRepository(Protocol):
    def upsert_many(self, files: list[SourceFileMetadata]) -> None:
        ...

    def get(self, project_id: str, repository_id: str, path: str) -> SourceFileMetadata | None:
        ...
