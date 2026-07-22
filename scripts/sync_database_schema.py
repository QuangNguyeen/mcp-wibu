"""CLI entry point for Tibero metadata synchronization."""

from __future__ import annotations

import argparse
import json

from engineering_mcp.config import get_settings
from engineering_mcp.database_intelligence.connector import TiberoJdbcConnector
from engineering_mcp.database_intelligence.metadata_reader import TiberoMetadataReader
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.infrastructure.relational import (
    create_session_factory,
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.infrastructure.relational.repositories import SQLAlchemyKnowledgeGraphRepository
from engineering_mcp.knowledge.repositories import KnowledgeNode, KnowledgeRelationship
from engineering_mcp.shared.identifiers import column_id, table_id
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import sanitize_error_message


def main() -> int:
    parser = argparse.ArgumentParser(description="Synchronize Tibero metadata into the SQLite Knowledge Graph")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--schema", required=True)
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    graph = SQLAlchemyKnowledgeGraphRepository(create_session_factory(engine))
    try:
        tables = TiberoMetadataReader(TiberoJdbcConnector(settings)).read_schema(args.schema)
        nodes: list[KnowledgeNode] = []
        relationships: list[KnowledgeRelationship] = []
        for table in tables:
            table_node_id = table_id(args.project_id, table.schema, table.name)
            nodes.append(
                KnowledgeNode(
                    id=table_node_id,
                    labels=("Table", "DatabaseTable", "Symbol"),
                    properties={
                        "projectId": args.project_id,
                        "schema": table.schema,
                        "name": table.name,
                        "tableType": table.table_type,
                        "comment": table.comment,
                    },
                )
            )
            for column in table.columns:
                col_node_id = column_id(args.project_id, column.schema, column.table, column.name)
                nodes.append(
                    KnowledgeNode(
                        id=col_node_id,
                        labels=("Column", "DatabaseColumn", "Symbol"),
                        properties={
                            "projectId": args.project_id,
                            "schema": column.schema,
                            "table": column.table,
                            "name": column.name,
                            "dataType": column.data_type,
                            "nullable": column.nullable,
                            "ordinalPosition": column.ordinal_position,
                            "comment": column.comment,
                        },
                    )
                )
                relationships.append(KnowledgeRelationship(table_node_id, col_node_id, "HAS_COLUMN"))
        graph.save_nodes(nodes)
        graph.save_relationships(relationships)
        print(json.dumps({"status": "COMPLETED", "tables": len(tables), "nodes": len(nodes)}, indent=2, sort_keys=True))
        return 0
    except EngineeringMCPError as exc:
        print(
            json.dumps(
                {
                    "status": "FAILED",
                    "warnings": [sanitize_error_message(str(exc))],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 2
    except Exception as exc:
        print(
            json.dumps(
                {
                    "status": "FAILED",
                    "warnings": [f"Database schema sync failed: {sanitize_error_message(exc.__class__.__name__)}"],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 2
    finally:
        graph.close()
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
