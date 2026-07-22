"""Application service for symbol retrieval."""

from __future__ import annotations

import asyncio
from typing import Any

from engineering_mcp.application.services._graph_helpers import graph_available, node_to_dict, unavailable
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.retrieval.symbol_search import SymbolSearch


class SymbolService:
    def __init__(self, graph_repository: GraphHealthRepository) -> None:
        self._graph_repository = graph_repository
        self._search = SymbolSearch(graph_repository)

    async def search_symbol(self, project_id: str, query: str, limit: int = 20) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("search_symbol", detail)
        nodes = await asyncio.to_thread(self._search.search, project_id, query, limit)
        return {
            "available": True,
            "project_id": project_id,
            "query": query,
            "results": [node_to_dict(node) for node in nodes],
            "warnings": [],
        }

    async def get_symbol(self, symbol_id: str) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("get_symbol", detail)
        node = await asyncio.to_thread(self._graph_repository.get_node, symbol_id)
        return {
            "available": True,
            "symbol": node_to_dict(node) if node else None,
            "warnings": [] if node else ["Symbol was not found."],
        }
