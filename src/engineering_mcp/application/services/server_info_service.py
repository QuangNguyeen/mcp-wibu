"""Application service for server health and capability metadata."""

from __future__ import annotations

import asyncio

from engineering_mcp.config import Settings
from engineering_mcp.domain.models.responses import (
    ServerInfoResponse,
    StorageStatus,
)
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository


class ServerInfoService:
    def __init__(self, settings: Settings, graph_repository: GraphHealthRepository) -> None:
        self._settings = settings
        self._graph_repository = graph_repository

    async def get_server_info(self) -> ServerInfoResponse:
        graph_status = await asyncio.to_thread(self._graph_repository.verify_connectivity)
        warnings: list[str] = []
        if not graph_status.available:
            warnings.append("SQLite Knowledge Graph storage is unavailable.")

        return ServerInfoResponse(
            version="0.1.0",
            environment=self._settings.app_env,
            transport=self._settings.mcp_transport,
            capabilities=[
                "server_status",
                "project_index_status",
                "knowledge_schema",
                "project_knowledge_map",
                "project_graph_export",
                "resource_templates",
                "symbol_search",
                "code_flow_tracing",
                "endpoint_flow_explanation",
                "database_usage_lookup",
                "requirement_extraction",
                "git_task_commit_search",
                "task_change_summary",
                "markdown_semantic_summary",
                "impact_analysis",
                "sqlite_metadata_initialization",
                "sqlite_knowledge_graph_storage",
            ],
            storage=[
                StorageStatus(
                    backend="sqlite",
                    configured=True,
                    available=True,
                    detail="SQLAlchemy metadata storage is configured.",
                ),
                StorageStatus(
                    backend="sqlite_graph",
                    configured=graph_status.configured,
                    available=graph_status.available,
                    detail=graph_status.detail,
                ),
            ],
            graph=graph_status,
            warnings=warnings,
        )
