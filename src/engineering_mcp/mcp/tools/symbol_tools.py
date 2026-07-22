"""Symbol search MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.symbol_service import SymbolService


def register_symbol_tools(mcp: FastMCP, service: SymbolService) -> None:
    @mcp.tool()
    async def search_symbol(project_id: str, query: str, limit: int = 20) -> dict[str, Any]:
        """Search indexed symbols by name, qualified name, endpoint, table, requirement, or ID."""

        return await service.search_symbol(project_id=project_id, query=query, limit=limit)

    @mcp.tool()
    async def get_symbol(symbol_id: str) -> dict[str, Any]:
        """Return one indexed symbol by stable graph ID."""

        return await service.get_symbol(symbol_id=symbol_id)
