"""Shared graph service helpers."""

from __future__ import annotations

import asyncio
from typing import Any

from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.knowledge.repositories import GraphPathResult, KnowledgeNode
from engineering_mcp.retrieval.context_builder import ContextBuilder


async def graph_available(graph_repository: GraphHealthRepository) -> tuple[bool, str | None]:
    status = await asyncio.to_thread(graph_repository.verify_connectivity)
    return status.available, status.detail


def node_to_dict(node: KnowledgeNode) -> dict[str, Any]:
    return {
        "id": node.id,
        "labels": list(node.labels),
        "properties": node.properties,
        "evidence": node.evidence.to_dict() if node.evidence else None,
    }


def path_result_to_dict(result: GraphPathResult) -> dict[str, Any]:
    builder = ContextBuilder()
    return {
        "start_node_id": result.start_node_id,
        "paths": [builder.graph_path_to_dict(path) for path in result.paths],
        "warnings": result.warnings,
    }


def unavailable(tool: str, detail: str | None) -> dict[str, Any]:
    return {
        "tool": tool,
        "available": False,
        "warnings": [detail or "Graph storage is unavailable."],
        "results": [],
    }
