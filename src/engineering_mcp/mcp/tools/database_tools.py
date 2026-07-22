"""Database lineage MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.database_service import DatabaseService


def register_database_tools(mcp: FastMCP, service: DatabaseService) -> None:
    @mcp.tool()
    async def find_table_usage(
        project_id: str,
        table: str,
        schema: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Find code, SQL, and endpoint paths that use a database table."""

        return await service.find_table_usage(project_id, table, schema, limit)

    @mcp.tool()
    async def get_table_detail(
        project_id: str,
        table: str,
        schema: str | None = None,
    ) -> dict[str, Any]:
        """Return graph metadata for a database table."""

        return await service.get_table_detail(project_id, table, schema)

    @mcp.tool()
    async def find_column_usage(
        project_id: str,
        column: str,
        table: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """Find indexed graph metadata for a database column."""

        return await service.find_column_usage(project_id, column, table, limit)
