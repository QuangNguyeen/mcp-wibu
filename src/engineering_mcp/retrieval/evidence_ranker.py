"""Rank evidence-bearing graph nodes."""

from __future__ import annotations

from engineering_mcp.knowledge.repositories import KnowledgeNode


class EvidenceRanker:
    def rank_nodes(self, nodes: list[KnowledgeNode]) -> list[KnowledgeNode]:
        return sorted(nodes, key=_score, reverse=True)


def _score(node: KnowledgeNode) -> float:
    score = 0.0
    if node.evidence is not None:
        score += 1.0
    if node.properties.get("confidence") is not None:
        score += float(node.properties["confidence"])
    if "Method" in node.labels or "Endpoint" in node.labels:
        score += 0.2
    return score
