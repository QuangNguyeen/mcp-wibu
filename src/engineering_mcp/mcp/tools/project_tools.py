"""Project metadata MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.project_status_service import ProjectStatusService


def register_project_tools(mcp: FastMCP, service: ProjectStatusService) -> None:
    @mcp.tool()
    async def get_project_index_status(project_id: str) -> dict[str, Any]:
        """Return the latest repository indexing status for a project."""

        response = await service.get_project_index_status(project_id=project_id)
        return response.model_dump(mode="json")
