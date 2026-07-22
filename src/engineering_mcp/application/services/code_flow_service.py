"""Application service for graph-backed code flow tracing."""

from __future__ import annotations

import asyncio
from typing import Any

from engineering_mcp.application.services._graph_helpers import (
    graph_available,
    path_result_to_dict,
    unavailable,
)
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.shared.identifiers import endpoint_id


class CodeFlowService:
    def __init__(self, graph_repository: GraphHealthRepository) -> None:
        self._graph_repository = graph_repository

    async def trace_code_flow(self, start_node_id: str, max_depth: int = 6) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("trace_code_flow", detail)
        result = await asyncio.to_thread(self._graph_repository.trace_flow, start_node_id, max_depth)
        return {"available": True, **path_result_to_dict(result)}

    async def explain_endpoint_flow(
        self, project_id: str, http_method: str, path: str, max_depth: int = 8
    ) -> dict[str, Any]:
        node_id = endpoint_id(project_id, http_method, path)
        flow = await self.trace_code_flow(node_id, max_depth=max_depth)
        flow["endpoint_id"] = node_id
        flow["explanation"] = {
            "inferred": True,
            "summary": "Flow explanation is derived from graph relationships and evidence.",
        }
        return flow
