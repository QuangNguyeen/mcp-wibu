"""Requirement MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.requirement_service import RequirementService
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.mcp.tools._errors import expected_error_response


def register_requirement_tools(mcp: FastMCP, service: RequirementService) -> None:
    @mcp.tool()
    async def search_requirements(project_id: str, query: str, limit: int = 20) -> dict[str, Any]:
        """Search requirement nodes in the graph."""

        return await service.search_requirements(project_id, query, limit)

    @mcp.tool()
    async def extract_requirements(document_path: str) -> dict[str, Any]:
        """Extract requirement records from a local document path."""

        try:
            return await service.extract_requirements(document_path)
        except EngineeringMCPError as exc:
            return expected_error_response("extract_requirements", exc)

    @mcp.tool()
    async def get_requirement(project_id: str, requirement_id: str) -> dict[str, Any]:
        """Return one requirement by external requirement ID."""

        return await service.get_requirement(project_id, requirement_id)

    @mcp.tool()
    async def trace_requirement(
        project_id: str,
        requirement_id: str,
        max_depth: int = 6,
    ) -> dict[str, Any]:
        """Trace graph relationships from a requirement node."""

        return await service.trace_requirement(project_id, requirement_id, max_depth)
