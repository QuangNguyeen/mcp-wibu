"""CLI helper for inspecting a graph node or flow."""

from __future__ import annotations

import argparse
import json

from engineering_mcp.config import get_settings
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.infrastructure.relational import (
    create_session_factory,
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.infrastructure.relational.repositories import SQLAlchemyKnowledgeGraphRepository
from engineering_mcp.retrieval.context_builder import ContextBuilder
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import sanitize_error_message


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect SQLite Knowledge Graph state")
    parser.add_argument("--node-id", required=True)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--max-depth", type=int, default=3)
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    graph = SQLAlchemyKnowledgeGraphRepository(create_session_factory(engine))
    try:
        status = graph.verify_connectivity()
        if not status.available:
            print(
                json.dumps(
                    {
                        "available": False,
                        "node_id": args.node_id,
                        "warnings": [status.detail or "Graph storage is unavailable."],
                    },
                    indent=2,
                    sort_keys=True,
                    default=str,
                )
            )
            return 2
        if args.trace:
            result = graph.trace_flow(args.node_id, args.max_depth)
            builder = ContextBuilder()
            output = {
                "available": True,
                "start_node_id": result.start_node_id,
                "paths": [builder.graph_path_to_dict(path) for path in result.paths],
                "warnings": result.warnings,
            }
        else:
            node = graph.get_node(args.node_id)
            output = {
                "available": True,
                "node": None
                if node is None
                else {"id": node.id, "labels": node.labels, "properties": node.properties},
                "warnings": [] if node else ["Node was not found."],
            }
        print(json.dumps(output, indent=2, sort_keys=True, default=str))
        return 0
    except EngineeringMCPError as exc:
        print(
            json.dumps(
                {
                    "available": False,
                    "node_id": args.node_id,
                    "warnings": [sanitize_error_message(str(exc))],
                },
                indent=2,
                sort_keys=True,
                default=str,
            )
        )
        return 2
    finally:
        graph.close()
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
