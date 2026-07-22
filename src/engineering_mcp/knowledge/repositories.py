"""Storage-neutral graph knowledge models and repository protocols."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True, slots=True)
class Evidence:
    source_file: str | None = None
    source_line: int | None = None
    end_line: int | None = None
    repository_commit: str | None = None
    extractor: str | None = None
    detail: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "source_file": self.source_file,
            "source_line": self.source_line,
            "end_line": self.end_line,
            "repository_commit": self.repository_commit,
            "extractor": self.extractor,
            "detail": self.detail,
        }


@dataclass(frozen=True, slots=True)
class KnowledgeNode:
    id: str
    labels: tuple[str, ...]
    properties: dict[str, Any] = field(default_factory=dict)
    evidence: Evidence | None = None


@dataclass(frozen=True, slots=True)
class KnowledgeRelationship:
    source_id: str
    target_id: str
    relationship_type: str
    properties: dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    resolution: str = "EXACT"
    evidence: Evidence | None = None


@dataclass(frozen=True, slots=True)
class GraphPath:
    nodes: list[KnowledgeNode]
    relationships: list[KnowledgeRelationship]


@dataclass(frozen=True, slots=True)
class GraphPathResult:
    start_node_id: str
    paths: list[GraphPath]
    warnings: list[str] = field(default_factory=list)


class KnowledgeGraphRepository(Protocol):
    def save_nodes(self, nodes: list[KnowledgeNode]) -> None:
        ...

    def save_relationships(self, relationships: list[KnowledgeRelationship]) -> None:
        ...

    def get_node(self, node_id: str) -> KnowledgeNode | None:
        ...

    def search_symbols(self, project_id: str, query: str, limit: int = 20) -> list[KnowledgeNode]:
        ...

    def trace_flow(self, start_node_id: str, max_depth: int = 6) -> GraphPathResult:
        ...

    def find_table_usage(
        self, project_id: str, table: str, schema: str | None = None, limit: int = 50
    ) -> list[GraphPath]:
        ...

    def get_table_detail(
        self, project_id: str, table: str, schema: str | None = None
    ) -> KnowledgeNode | None:
        ...

    def get_project_knowledge_map(self, project_id: str, limit: int = 25) -> dict[str, Any]:
        ...

    def export_project_graph(
        self,
        project_id: str,
        limit: int = 300,
        relationship_limit: int = 1000,
    ) -> dict[str, Any]:
        ...
