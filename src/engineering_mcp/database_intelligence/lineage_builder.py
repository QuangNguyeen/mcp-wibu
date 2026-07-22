"""Build graph-ready SQL lineage nodes and relationships."""

from __future__ import annotations

from engineering_mcp.database_intelligence.sql.models import SqlAnalysisResult
from engineering_mcp.knowledge.repositories import Evidence, KnowledgeNode, KnowledgeRelationship
from engineering_mcp.shared.identifiers import column_id, sql_id, table_id


class SqlLineageBuilder:
    def build(
        self,
        project_id: str,
        namespace: str,
        statement_id: str,
        analysis: SqlAnalysisResult,
        schema: str = "UNKNOWN",
        source_file: str | None = None,
        source_line: int | None = None,
    ) -> tuple[list[KnowledgeNode], list[KnowledgeRelationship]]:
        statement_node_id = sql_id(project_id, namespace, statement_id)
        evidence = Evidence(source_file=source_file, source_line=source_line, extractor="sql-analyzer-v1")
        nodes = [
            KnowledgeNode(
                id=statement_node_id,
                labels=("SqlStatement", "Symbol"),
                properties={
                    "projectId": project_id,
                    "name": statement_id,
                    "namespace": namespace,
                    "statementType": analysis.statement_type,
                    "parseStatus": analysis.parse_status,
                    "confidence": analysis.confidence,
                },
                evidence=evidence,
            )
        ]
        relationships: list[KnowledgeRelationship] = []
        for table in analysis.tables_read:
            table_node_id = table_id(project_id, schema, _unqualified(table))
            nodes.append(_table_node(project_id, schema, _unqualified(table), table_node_id))
            relationships.append(
                KnowledgeRelationship(
                    source_id=statement_node_id,
                    target_id=table_node_id,
                    relationship_type="READS_FROM",
                    confidence=analysis.confidence,
                    resolution=analysis.parse_status,
                    evidence=evidence,
                )
            )
        for table in analysis.tables_written:
            table_node_id = table_id(project_id, schema, _unqualified(table))
            nodes.append(_table_node(project_id, schema, _unqualified(table), table_node_id))
            relationships.append(
                KnowledgeRelationship(
                    source_id=statement_node_id,
                    target_id=table_node_id,
                    relationship_type="WRITES_TO",
                    confidence=analysis.confidence,
                    resolution=analysis.parse_status,
                    evidence=evidence,
                )
            )
        for column in (*analysis.columns_read, *analysis.columns_written):
            table_name, column_name = _split_column(column)
            table_node_id = table_id(project_id, schema, _unqualified(table_name))
            column_node_id = column_id(project_id, schema, _unqualified(table_name), column_name)
            nodes.append(_table_node(project_id, schema, _unqualified(table_name), table_node_id))
            nodes.append(
                KnowledgeNode(
                    id=column_node_id,
                    labels=("Column", "DatabaseColumn", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "schema": schema,
                        "table": _unqualified(table_name),
                        "name": column_name,
                    },
                    evidence=evidence,
                )
            )
            relationships.append(
                KnowledgeRelationship(table_node_id, column_node_id, "HAS_COLUMN", evidence=evidence)
            )
            relationship_type = "REFERENCES"
            if column in analysis.columns_written:
                relationship_type = "WRITES_TO"
            elif column in analysis.columns_read:
                relationship_type = "READS_FROM"
            relationships.append(
                KnowledgeRelationship(
                    statement_node_id,
                    column_node_id,
                    relationship_type,
                    confidence=analysis.confidence,
                    resolution=analysis.parse_status,
                    evidence=evidence,
                )
            )
        return _dedupe_nodes(nodes), relationships


def _table_node(project_id: str, schema: str, table: str, node_id: str) -> KnowledgeNode:
    return KnowledgeNode(
        id=node_id,
        labels=("Table", "DatabaseTable", "Symbol"),
        properties={"projectId": project_id, "schema": schema, "name": table},
    )


def _split_column(column: str) -> tuple[str, str]:
    if "." not in column:
        return "UNKNOWN", column.upper()
    table, name = column.rsplit(".", 1)
    return table.upper(), name.upper()


def _unqualified(table: str) -> str:
    return table.split(".")[-1].upper()


def _dedupe_nodes(nodes: list[KnowledgeNode]) -> list[KnowledgeNode]:
    by_id = {node.id: node for node in nodes}
    return list(by_id.values())
