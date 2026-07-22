"""Server-level MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.server_info_service import ServerInfoService


def register_server_tools(mcp: FastMCP, service: ServerInfoService) -> None:
    @mcp.tool()
    async def get_server_info() -> dict[str, Any]:
        """Return server capabilities and storage connectivity status."""

        response = await service.get_server_info()
        return response.model_dump(mode="json")
