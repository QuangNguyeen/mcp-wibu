"""Graph traversal wrappers."""

from __future__ import annotations

from engineering_mcp.knowledge.repositories import GraphPathResult, KnowledgeGraphRepository


class GraphTraversal:
    def __init__(self, graph_repository: KnowledgeGraphRepository) -> None:
        self._graph_repository = graph_repository

    def trace(self, start_node_id: str, max_depth: int = 6) -> GraphPathResult:
        return self._graph_repository.trace_flow(start_node_id, max_depth)
