"""Application service for database usage and metadata."""

from __future__ import annotations

import asyncio
from typing import Any

from engineering_mcp.application.services._graph_helpers import (
    graph_available,
    node_to_dict,
    unavailable,
)
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.retrieval.context_builder import ContextBuilder


class DatabaseService:
    def __init__(self, graph_repository: GraphHealthRepository) -> None:
        self._graph_repository = graph_repository
        self._context = ContextBuilder()

    async def find_table_usage(
        self, project_id: str, table: str, schema: str | None = None, limit: int = 50
    ) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("find_table_usage", detail)
        paths = await asyncio.to_thread(
            self._graph_repository.find_table_usage,
            project_id,
            table,
            schema,
            limit,
        )
        return {
            "available": True,
            "project_id": project_id,
            "schema": schema,
            "table": table,
            "results": [self._context.graph_path_to_dict(path) for path in paths],
            "warnings": [],
        }

    async def get_table_detail(
        self, project_id: str, table: str, schema: str | None = None
    ) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("get_table_detail", detail)
        node = await asyncio.to_thread(self._graph_repository.get_table_detail, project_id, table, schema)
        return {
            "available": True,
            "table": node_to_dict(node) if node else None,
            "warnings": [] if node else ["Table was not found."],
        }

    async def find_column_usage(
        self,
        project_id: str,
        column: str,
        table: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("find_column_usage", detail)
        query = f"{table or ''} {column}".strip()
        nodes = await asyncio.to_thread(self._graph_repository.search_symbols, project_id, query, limit)
        column_nodes = [
            node
            for node in nodes
            if "Column" in node.labels
            and str(node.properties.get("name", "")).upper() == column.upper()
            and (table is None or str(node.properties.get("table", "")).upper() == table.upper())
        ]
        return {
            "available": True,
            "project_id": project_id,
            "table": table,
            "column": column,
            "results": [node_to_dict(node) for node in column_nodes],
            "warnings": [],
        }
