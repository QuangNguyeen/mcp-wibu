"""Symbol search over the knowledge graph."""

from __future__ import annotations

from engineering_mcp.knowledge.repositories import KnowledgeGraphRepository, KnowledgeNode
from engineering_mcp.retrieval.evidence_ranker import EvidenceRanker


class SymbolSearch:
    def __init__(self, graph_repository: KnowledgeGraphRepository, ranker: EvidenceRanker | None = None) -> None:
        self._graph_repository = graph_repository
        self._ranker = ranker or EvidenceRanker()

    def search(self, project_id: str, query: str, limit: int = 20) -> list[KnowledgeNode]:
        return self._ranker.rank_nodes(self._graph_repository.search_symbols(project_id, query, limit))
