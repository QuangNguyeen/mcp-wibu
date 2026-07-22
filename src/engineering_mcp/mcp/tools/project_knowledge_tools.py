"""Project Knowledge Graph context MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.project_knowledge_service import ProjectKnowledgeService


def register_project_knowledge_tools(mcp: FastMCP, service: ProjectKnowledgeService) -> None:
    @mcp.tool()
    async def get_knowledge_schema() -> dict[str, Any]:
        """Return supported Knowledge Graph node and edge types."""

        return await service.get_knowledge_schema()

    @mcp.tool()
    async def get_project_knowledge_map(project_id: str, limit: int = 25) -> dict[str, Any]:
        """Return a compact Knowledge Graph map for AI/client project understanding."""

        return await service.get_project_knowledge_map(project_id=project_id, limit=limit)

    @mcp.tool()
    async def export_project_graph(
        project_id: str,
        limit: int = 300,
        relationship_limit: int = 1000,
    ) -> dict[str, Any]:
        """Return bounded node and relationship data for graph visualization."""

        return await service.export_project_graph(
            project_id=project_id,
            limit=limit,
            relationship_limit=relationship_limit,
        )
