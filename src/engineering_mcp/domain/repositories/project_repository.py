"""Project repository protocol."""

from __future__ import annotations

from typing import Protocol

from engineering_mcp.domain.models.metadata import ProjectMetadata


class ProjectRepository(Protocol):
    def get(self, project_id: str) -> ProjectMetadata | None:
        """Return project metadata by stable project ID."""

    def save(self, project: ProjectMetadata) -> None:
        """Create or update a project record."""
