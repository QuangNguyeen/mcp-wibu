"""Suggest uncertain requirement traceability links."""

from __future__ import annotations

import re

from engineering_mcp.knowledge.repositories import KnowledgeNode
from engineering_mcp.requirement_intelligence.models import Requirement, RequirementLinkSuggestion


class RequirementTraceabilityLinker:
    def suggest_links(
        self, requirements: list[Requirement], candidates: list[KnowledgeNode]
    ) -> list[RequirementLinkSuggestion]:
        suggestions: list[RequirementLinkSuggestion] = []
        for requirement in requirements:
            requirement_terms = _terms(requirement.title + " " + requirement.original_text)
            if not requirement_terms:
                continue
            for node in candidates:
                text = " ".join(str(value) for value in node.properties.values())
                target_terms = _terms(text)
                if not target_terms:
                    continue
                overlap = requirement_terms & target_terms
                if not overlap:
                    continue
                confidence = min(0.65, 0.25 + len(overlap) / max(len(requirement_terms), 1))
                suggestions.append(
                    RequirementLinkSuggestion(
                        requirement=requirement,
                        target_id=node.id,
                        target_label=next(iter(node.labels), "Node"),
                        confidence=confidence,
                        evidence=f"Shared terms: {', '.join(sorted(overlap)[:8])}",
                        inferred=True,
                    )
                )
        return sorted(suggestions, key=lambda item: item.confidence, reverse=True)


def _terms(text: str) -> set[str]:
    stop = {"the", "and", "or", "to", "of", "a", "an", "is", "for", "in", "on", "with"}
    return {term.lower() for term in re.findall(r"[A-Za-z][A-Za-z0-9_]{2,}", text) if term.lower() not in stop}
