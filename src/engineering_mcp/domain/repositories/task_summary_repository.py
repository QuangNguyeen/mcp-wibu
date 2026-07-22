"""Task and summary repository protocol."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class TaskMetadata:
    id: str
    project_id: str
    normalized_task_id: str
    title: str | None = None
    status: str | None = None


@dataclass(frozen=True, slots=True)
class TaskSummaryMetadata:
    task_id: str
    summary_version: str
    summary_json: str


class TaskSummaryRepository(Protocol):
    def save_task(self, task: TaskMetadata) -> None:
        ...

    def link_commit(self, task_id: str, commit_id: str, match_source: str, confidence: float) -> None:
        ...

    def save_summary(self, summary: TaskSummaryMetadata) -> None:
        ...

    def get_latest_summary(self, task_id: str) -> TaskSummaryMetadata | None:
        ...
