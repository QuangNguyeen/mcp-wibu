"""Build compact context objects from graph paths."""

from __future__ import annotations

from engineering_mcp.knowledge.repositories import GraphPath
from engineering_mcp.knowledge.schema import EDGE_DISPLAY_TEXT


class ContextBuilder:
    def graph_path_to_dict(self, path: GraphPath) -> dict[str, object]:
        return {
            "nodes": [
                {"id": node.id, "labels": list(node.labels), "properties": node.properties}
                for node in path.nodes
            ],
            "relationships": [
                {
                    "source_id": rel.source_id,
                    "target_id": rel.target_id,
                    "relationship_type": rel.relationship_type,
                    "display_text": EDGE_DISPLAY_TEXT.get(
                        rel.relationship_type,
                        rel.relationship_type.replace("_", " ").lower(),
                    ),
                    "confidence": rel.confidence,
                    "resolution": rel.resolution,
                    "evidence": rel.evidence.to_dict() if rel.evidence else None,
                }
                for rel in path.relationships
            ],
        }
