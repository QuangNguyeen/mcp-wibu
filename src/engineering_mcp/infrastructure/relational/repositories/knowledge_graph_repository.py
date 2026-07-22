"""SQLite-backed Knowledge Graph repository using SQLAlchemy."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from engineering_mcp.domain.models.responses import GraphConnectivityStatus
from engineering_mcp.infrastructure.relational.models import (
    KnowledgeEdgeModel,
    KnowledgeNodeModel,
)
from engineering_mcp.knowledge.repositories import (
    Evidence,
    GraphPath,
    GraphPathResult,
    KnowledgeNode,
    KnowledgeRelationship,
)
from engineering_mcp.knowledge.schema import EDGE_DISPLAY_TEXT
from engineering_mcp.shared.constants import MAX_GRAPH_DEPTH, MAX_RESULT_LIMIT


class SQLAlchemyKnowledgeGraphRepository:
    """Knowledge Graph repository persisted in SQLite through SQLAlchemy."""

    def __init__(self, session_factory: Callable[[], Session]) -> None:
        self._session_factory = session_factory

    def verify_connectivity(self) -> GraphConnectivityStatus:
        checked_at = datetime.now(UTC)
        try:
            with self._session_factory() as session:
                session.execute(text("SELECT 1"))
            return GraphConnectivityStatus(
                configured=True,
                available=True,
                uri="sqlite",
                database="knowledge_graph",
                checked_at=checked_at,
                detail="SQLite Knowledge Graph storage is available.",
            )
        except Exception as exc:
            return GraphConnectivityStatus(
                configured=True,
                available=False,
                uri="sqlite",
                database="knowledge_graph",
                checked_at=checked_at,
                detail=f"SQLite Knowledge Graph unavailable: {exc.__class__.__name__}.",
            )

    def close(self) -> None:
        """No long-lived graph connection is held by this repository."""

    def save_nodes(self, nodes: list[KnowledgeNode]) -> None:
        if not nodes:
            return
        with self._session_factory() as session:
            for node in nodes:
                model = session.get(KnowledgeNodeModel, node.id)
                if model is None:
                    model = KnowledgeNodeModel(
                        id=node.id,
                        project_id=_node_project_id(node),
                        labels_json="[]",
                        properties_json="{}",
                        search_text="",
                    )
                    session.add(model)
                labels = list(node.labels)
                properties = dict(node.properties)
                model.project_id = _node_project_id(node)
                model.labels_json = _json_dumps(labels)
                model.properties_json = _json_dumps(properties)
                model.evidence_json = _json_dumps(node.evidence.to_dict()) if node.evidence else None
                model.search_text = _search_text(node.id, labels, properties)
            session.commit()

    def save_relationships(self, relationships: list[KnowledgeRelationship]) -> None:
        if not relationships:
            return
        with self._session_factory() as session:
            for relationship in relationships:
                source = session.get(KnowledgeNodeModel, relationship.source_id)
                target = session.get(KnowledgeNodeModel, relationship.target_id)
                if source is None or target is None:
                    continue
                edge_id = _edge_id(relationship)
                model = session.get(KnowledgeEdgeModel, edge_id)
                if model is None:
                    model = KnowledgeEdgeModel(
                        id=edge_id,
                        project_id=source.project_id,
                        source_id=relationship.source_id,
                        target_id=relationship.target_id,
                        relationship_type=relationship.relationship_type,
                        properties_json="{}",
                    )
                    session.add(model)
                model.project_id = source.project_id
                model.source_id = relationship.source_id
                model.target_id = relationship.target_id
                model.relationship_type = relationship.relationship_type
                model.confidence = relationship.confidence
                model.resolution = relationship.resolution
                model.properties_json = _json_dumps(dict(relationship.properties))
                model.evidence_json = (
                    _json_dumps(relationship.evidence.to_dict()) if relationship.evidence else None
                )
            session.commit()

    def get_node(self, node_id: str) -> KnowledgeNode | None:
        with self._session_factory() as session:
            model = session.get(KnowledgeNodeModel, node_id)
            return _node_from_model(model) if model else None

    def search_symbols(self, project_id: str, query: str, limit: int = 20) -> list[KnowledgeNode]:
        bounded_limit = min(max(limit, 1), MAX_RESULT_LIMIT)
        needle = query.lower()
        with self._session_factory() as session:
            stmt = (
                select(KnowledgeNodeModel)
                .where(
                    KnowledgeNodeModel.project_id == project_id,
                    or_(
                        func.lower(KnowledgeNodeModel.id).contains(needle),
                        func.lower(KnowledgeNodeModel.search_text).contains(needle),
                    ),
                )
                .order_by(KnowledgeNodeModel.id.asc())
                .limit(bounded_limit)
            )
            return [_node_from_model(model) for model in session.execute(stmt).scalars()]

    def trace_flow(self, start_node_id: str, max_depth: int = 6) -> GraphPathResult:
        depth = min(max(max_depth, 1), MAX_GRAPH_DEPTH)
        with self._session_factory() as session:
            start = session.get(KnowledgeNodeModel, start_node_id)
            if start is None:
                return GraphPathResult(
                    start_node_id=start_node_id,
                    paths=[],
                    warnings=["Start node was not found."],
                )
            nodes = _nodes_for_project(session, start.project_id)
            outgoing = _outgoing_edges(session, start.project_id)
            paths = _dfs_forward(start_node_id, nodes, outgoing, depth, limit=50)
            return GraphPathResult(start_node_id=start_node_id, paths=paths)

    def find_table_usage(
        self, project_id: str, table: str, schema: str | None = None, limit: int = 50
    ) -> list[GraphPath]:
        bounded_limit = min(max(limit, 1), MAX_RESULT_LIMIT)
        table_name = table.upper()
        schema_name = schema.upper() if schema else None
        with self._session_factory() as session:
            nodes = _nodes_for_project(session, project_id)
            table_ids = [
                node_id
                for node_id, node in nodes.items()
                if _has_label(node, "Table")
                and str(node.properties.get("name", "")).upper() == table_name
                and (
                    schema_name is None
                    or str(node.properties.get("schema", "")).upper() == schema_name
                )
            ]
            incoming = _incoming_edges(session, project_id)
            paths: list[GraphPath] = []
            for table_id in table_ids:
                paths.extend(
                    _dfs_backward(
                        table_id,
                        nodes,
                        incoming,
                        depth=6,
                        limit=bounded_limit - len(paths),
                        allowed_types={
                            "CALLS",
                            "EXECUTES",
                            "HANDLED_BY",
                            "READS_FROM",
                            "REFERENCES",
                            "WRITES_TO",
                        },
                    )
                )
                if len(paths) >= bounded_limit:
                    break
            return paths[:bounded_limit]

    def get_table_detail(
        self, project_id: str, table: str, schema: str | None = None
    ) -> KnowledgeNode | None:
        table_name = table.upper()
        schema_name = schema.upper() if schema else None
        with self._session_factory() as session:
            for node in _nodes_for_project(session, project_id).values():
                if not _has_label(node, "Table"):
                    continue
                if str(node.properties.get("name", "")).upper() != table_name:
                    continue
                if schema_name and str(node.properties.get("schema", "")).upper() != schema_name:
                    continue
                return node
        return None

    def get_project_knowledge_map(self, project_id: str, limit: int = 25) -> dict[str, Any]:
        bounded_limit = min(max(limit, 1), MAX_RESULT_LIMIT)
        with self._session_factory() as session:
            nodes = _nodes_for_project(session, project_id)
            edges = _edges_for_project(session, project_id)
        return {
            "project_id": project_id,
            "source": "sqlite_knowledge_graph",
            "node_counts": _node_counts(nodes.values()),
            "relationship_counts": _relationship_counts(edges),
            "catalogs": {
                key: [
                    _node_context(node)
                    for node in sorted(
                        (node for node in nodes.values() if _has_label(node, label)),
                        key=lambda item: _node_sort_key(item),
                    )[:bounded_limit]
                ]
                for key, label in _PROJECT_CATALOG_LABELS.items()
            },
            "limits": {"catalog_items_per_type": bounded_limit},
        }

    def export_project_graph(
        self,
        project_id: str,
        limit: int = 300,
        relationship_limit: int = 1000,
    ) -> dict[str, Any]:
        node_limit = min(max(limit, 1), MAX_RESULT_LIMIT)
        edge_limit = min(max(relationship_limit, 1), MAX_RESULT_LIMIT * 4)
        with self._session_factory() as session:
            node_models = list(
                session.execute(
                    select(KnowledgeNodeModel)
                    .where(KnowledgeNodeModel.project_id == project_id)
                    .order_by(KnowledgeNodeModel.id.asc())
                    .limit(node_limit)
                ).scalars()
            )
            nodes = [_node_from_model(model) for model in node_models]
            node_ids = {node.id for node in nodes}
            edge_models = list(
                session.execute(
                    select(KnowledgeEdgeModel)
                    .where(
                        KnowledgeEdgeModel.project_id == project_id,
                        KnowledgeEdgeModel.source_id.in_(node_ids),
                        KnowledgeEdgeModel.target_id.in_(node_ids),
                    )
                    .order_by(KnowledgeEdgeModel.relationship_type.asc(), KnowledgeEdgeModel.id.asc())
                    .limit(edge_limit)
                ).scalars()
            )
            edges = [_edge_from_model(model) for model in edge_models]
        return {
            "project_id": project_id,
            "source": "sqlite_knowledge_graph",
            "nodes": [_node_context(node) for node in nodes],
            "relationships": [_relationship_context(edge) for edge in edges],
            "statistics": {
                "node_count": len(nodes),
                "relationship_count": len(edges),
                "node_limit": node_limit,
                "relationship_limit": edge_limit,
            },
            "warnings": [],
        }


_PROJECT_CATALOG_LABELS = {
    "endpoints": "Endpoint",
    "classes": "Class",
    "interfaces": "Interface",
    "methods": "Method",
    "fields": "Field",
    "mybatis_statements": "MyBatisStatement",
    "sql_statements": "SqlStatement",
    "tables": "Table",
    "columns": "Column",
    "requirements": "Requirement",
    "acceptance_criteria": "AcceptanceCriterion",
    "tests": "TestCase",
    "source_files": "SourceFile",
}


def _nodes_for_project(session: Session, project_id: str) -> dict[str, KnowledgeNode]:
    return {
        node.id: node
        for node in (
            _node_from_model(model)
            for model in session.execute(
                select(KnowledgeNodeModel).where(KnowledgeNodeModel.project_id == project_id)
            ).scalars()
        )
    }


def _edges_for_project(session: Session, project_id: str) -> list[KnowledgeRelationship]:
    return [
        _edge_from_model(model)
        for model in session.execute(
            select(KnowledgeEdgeModel).where(KnowledgeEdgeModel.project_id == project_id)
        ).scalars()
    ]


def _outgoing_edges(
    session: Session, project_id: str
) -> dict[str, list[KnowledgeRelationship]]:
    outgoing: dict[str, list[KnowledgeRelationship]] = defaultdict(list)
    for edge in _edges_for_project(session, project_id):
        outgoing[edge.source_id].append(edge)
    return outgoing


def _incoming_edges(
    session: Session, project_id: str
) -> dict[str, list[KnowledgeRelationship]]:
    incoming: dict[str, list[KnowledgeRelationship]] = defaultdict(list)
    for edge in _edges_for_project(session, project_id):
        incoming[edge.target_id].append(edge)
    return incoming


def _dfs_forward(
    start_id: str,
    nodes: dict[str, KnowledgeNode],
    outgoing: dict[str, list[KnowledgeRelationship]],
    depth: int,
    limit: int,
) -> list[GraphPath]:
    paths: list[GraphPath] = []

    def walk(current_id: str, path_edges: list[KnowledgeRelationship], seen: set[str]) -> None:
        if len(paths) >= limit or len(path_edges) >= depth:
            return
        for edge in outgoing.get(current_id, []):
            if edge.target_id in seen or edge.target_id not in nodes:
                continue
            next_edges = [*path_edges, edge]
            paths.append(_path_from_edges(nodes, next_edges))
            walk(edge.target_id, next_edges, {*seen, edge.target_id})
            if len(paths) >= limit:
                return

    walk(start_id, [], {start_id})
    return paths


def _dfs_backward(
    target_id: str,
    nodes: dict[str, KnowledgeNode],
    incoming: dict[str, list[KnowledgeRelationship]],
    depth: int,
    limit: int,
    allowed_types: set[str],
) -> list[GraphPath]:
    paths: list[GraphPath] = []

    def walk(current_id: str, reversed_edges: list[KnowledgeRelationship], seen: set[str]) -> None:
        if len(paths) >= limit or len(reversed_edges) >= depth:
            return
        for edge in incoming.get(current_id, []):
            if edge.relationship_type not in allowed_types:
                continue
            if edge.source_id in seen or edge.source_id not in nodes:
                continue
            next_reversed = [*reversed_edges, edge]
            forward_edges = list(reversed(next_reversed))
            paths.append(_path_from_edges(nodes, forward_edges))
            walk(edge.source_id, next_reversed, {*seen, edge.source_id})
            if len(paths) >= limit:
                return

    walk(target_id, [], {target_id})
    return paths


def _path_from_edges(
    nodes: dict[str, KnowledgeNode], edges: list[KnowledgeRelationship]
) -> GraphPath:
    path_nodes = [nodes[edges[0].source_id]]
    for edge in edges:
        path_nodes.append(nodes[edge.target_id])
    return GraphPath(nodes=path_nodes, relationships=edges)


def _node_from_model(model: KnowledgeNodeModel) -> KnowledgeNode:
    return KnowledgeNode(
        id=model.id,
        labels=tuple(_json_loads(model.labels_json, [])),
        properties=dict(_json_loads(model.properties_json, {})),
        evidence=_evidence_from_json(model.evidence_json),
    )


def _edge_from_model(model: KnowledgeEdgeModel) -> KnowledgeRelationship:
    return KnowledgeRelationship(
        source_id=model.source_id,
        target_id=model.target_id,
        relationship_type=model.relationship_type,
        properties=dict(_json_loads(model.properties_json, {})),
        confidence=model.confidence,
        resolution=model.resolution,
        evidence=_evidence_from_json(model.evidence_json),
    )


def _node_context(node: KnowledgeNode) -> dict[str, Any]:
    return {
        "id": node.id,
        "labels": list(node.labels),
        "properties": node.properties,
        "evidence": node.evidence.to_dict() if node.evidence else None,
    }


def _relationship_context(edge: KnowledgeRelationship) -> dict[str, Any]:
    return {
        "id": _edge_id(edge),
        "source_id": edge.source_id,
        "target_id": edge.target_id,
        "relationship_type": edge.relationship_type,
        "display_text": _relationship_display_text(edge.relationship_type),
        "properties": edge.properties,
        "confidence": edge.confidence,
        "resolution": edge.resolution,
        "evidence": edge.evidence.to_dict() if edge.evidence else None,
    }


def _node_project_id(node: KnowledgeNode) -> str:
    project_id = node.properties.get("projectId")
    if project_id:
        return str(project_id)
    parts = node.id.split(":")
    return parts[1] if len(parts) > 1 else "unknown"


def _edge_id(edge: KnowledgeRelationship) -> str:
    return f"{edge.source_id}|{edge.relationship_type}|{edge.target_id}"


def _search_text(node_id: str, labels: list[str], properties: dict[str, Any]) -> str:
    values = [node_id, *labels]
    values.extend(_flatten_property_values(properties))
    return " ".join(str(value).lower() for value in values if value is not None)


def _flatten_property_values(value: Any) -> list[Any]:
    if isinstance(value, dict):
        flattened: list[Any] = []
        for key, item in value.items():
            flattened.append(key)
            flattened.extend(_flatten_property_values(item))
        return flattened
    if isinstance(value, list | tuple | set):
        flattened = []
        for item in value:
            flattened.extend(_flatten_property_values(item))
        return flattened
    return [value]


def _json_dumps(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, default=str)


def _json_loads(value: str | None, default: Any) -> Any:
    if not value:
        return default
    return json.loads(value)


def _evidence_from_json(value: str | None) -> Evidence | None:
    data = _json_loads(value, None)
    if not data:
        return None
    return Evidence(
        source_file=data.get("source_file"),
        source_line=data.get("source_line"),
        end_line=data.get("end_line"),
        repository_commit=data.get("repository_commit"),
        extractor=data.get("extractor"),
        detail=data.get("detail"),
    )


def _has_label(node: KnowledgeNode, label: str) -> bool:
    return label in node.labels


def _node_sort_key(node: KnowledgeNode) -> str:
    properties = node.properties
    return str(
        properties.get("name")
        or properties.get("qualifiedName")
        or properties.get("path")
        or node.id
    ).lower()


def _node_counts(nodes: Any) -> list[dict[str, Any]]:
    counts: dict[str, int] = defaultdict(int)
    for node in nodes:
        for label in node.labels:
            counts[label] += 1
    return [
        {"label": label, "count": count}
        for label, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]


def _relationship_counts(edges: list[KnowledgeRelationship]) -> list[dict[str, Any]]:
    counts: dict[str, int] = defaultdict(int)
    for edge in edges:
        counts[edge.relationship_type] += 1
    return [
        {
            "relationship_type": relationship_type,
            "display_text": _relationship_display_text(relationship_type),
            "count": count,
        }
        for relationship_type, count in sorted(
            counts.items(), key=lambda item: (-item[1], item[0])
        )
    ]


def _relationship_display_text(relationship_type: str) -> str:
    return EDGE_DISPLAY_TEXT.get(relationship_type, relationship_type.replace("_", " ").lower())
