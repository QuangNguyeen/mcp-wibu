"""Map graph domain relationships to portable property dictionaries."""

from __future__ import annotations

import re
from typing import Any

from engineering_mcp.knowledge.repositories import KnowledgeRelationship


_REL_TYPE_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")


def sanitize_relationship_type(relationship_type: str) -> str:
    if not _REL_TYPE_RE.match(relationship_type):
        raise ValueError(f"Invalid graph relationship type: {relationship_type!r}")
    return relationship_type


def relationship_properties(relationship: KnowledgeRelationship) -> dict[str, Any]:
    properties = dict(relationship.properties)
    properties["confidence"] = relationship.confidence
    properties["resolution"] = relationship.resolution
    if relationship.evidence is not None:
        for key, value in relationship.evidence.to_dict().items():
            if value is not None:
                properties[f"evidence_{key}"] = value
    return {key: value for key, value in properties.items() if value is not None}
