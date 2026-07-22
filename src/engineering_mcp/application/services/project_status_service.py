"""Application service for project index status."""

from __future__ import annotations

import asyncio

from engineering_mcp.domain.models.metadata import IndexRunMetadata
from engineering_mcp.domain.models.responses import (
    IndexRunStatusResponse,
    ProjectIndexStatusResponse,
)
from engineering_mcp.domain.repositories.index_run_repository import IndexRunRepository
from engineering_mcp.domain.repositories.project_repository import ProjectRepository


class ProjectStatusService:
    def __init__(
        self,
        project_repository: ProjectRepository,
        index_run_repository: IndexRunRepository,
    ) -> None:
        self._project_repository = project_repository
        self._index_run_repository = index_run_repository

    async def get_project_index_status(self, project_id: str) -> ProjectIndexStatusResponse:
        project = await asyncio.to_thread(self._project_repository.get, project_id)
        if project is None:
            return ProjectIndexStatusResponse(
                project_id=project_id,
                project_exists=False,
                status="PROJECT_NOT_FOUND",
                warnings=["Project metadata has not been registered in SQLite."],
            )

        latest_run = await asyncio.to_thread(
            self._index_run_repository.get_latest_for_project,
            project_id,
        )
        if latest_run is None:
            return ProjectIndexStatusResponse(
                project_id=project_id,
                project_exists=True,
                status="NOT_INDEXED",
                warnings=["No repository index run has been recorded for this project."],
            )

        return ProjectIndexStatusResponse(
            project_id=project_id,
            project_exists=True,
            status=latest_run.status,
            latest_index_run=_to_response(latest_run),
            warnings=[] if latest_run.status != "FAILED" else ["Latest index run failed."],
        )


def _to_response(index_run: IndexRunMetadata) -> IndexRunStatusResponse:
    return IndexRunStatusResponse(
        id=index_run.id,
        status=index_run.status,
        repository_id=index_run.repository_id,
        commit_hash=index_run.commit_hash,
        branch_name=index_run.branch_name,
        indexer_version=index_run.indexer_version,
        started_at=index_run.started_at,
        completed_at=index_run.completed_at,
        files_scanned=index_run.files_scanned,
        symbols_found=index_run.symbols_found,
        error_message=index_run.error_message,
    )
