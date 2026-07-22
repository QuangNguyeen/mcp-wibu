"""Index-run repository protocol."""

from __future__ import annotations

from typing import Protocol

from engineering_mcp.domain.models.metadata import IndexRunMetadata, IndexStatistics


class IndexRunRepository(Protocol):
    def get_latest_for_project(self, project_id: str) -> IndexRunMetadata | None:
        """Return the most recent index run for a project."""

    def create(self, index_run: IndexRunMetadata) -> IndexRunMetadata:
        """Persist an index run and return the stored record."""

    def mark_completed(self, index_run_id: int, statistics: IndexStatistics) -> None:
        """Mark an index run completed."""

    def mark_failed(self, index_run_id: int, error_message: str) -> None:
        """Mark an index run failed with a safe error message."""
