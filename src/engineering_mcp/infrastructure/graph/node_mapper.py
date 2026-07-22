"""Map graph domain nodes to portable label/property dictionaries."""

from __future__ import annotations

import re
from typing import Any

from engineering_mcp.knowledge.repositories import KnowledgeNode


_LABEL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def sanitize_label(label: str) -> str:
    if not _LABEL_RE.match(label):
        raise ValueError(f"Invalid graph label: {label!r}")
    return label


def labels_clause(labels: tuple[str, ...]) -> str:
    """Return a colon-prefixed label string for legacy tests and diagnostics."""

    safe = tuple(dict.fromkeys(sanitize_label(label) for label in labels if label))
    if not safe:
        safe = ("KnowledgeNode",)
    return "".join(f":{label}" for label in safe)


def node_properties(node: KnowledgeNode) -> dict[str, Any]:
    properties = dict(node.properties)
    properties["id"] = node.id
    properties["labels"] = list(node.labels)
    if node.evidence is not None:
        for key, value in node.evidence.to_dict().items():
            if value is not None:
                properties[f"evidence_{key}"] = value
    return {key: value for key, value in properties.items() if value is not None}


def node_from_record(record: Any) -> KnowledgeNode:
    labels = tuple(record.labels)
    props = dict(record)
    node_id = str(props.pop("id"))
    props.pop("labels", None)
    return KnowledgeNode(id=node_id, labels=labels, properties=props)
