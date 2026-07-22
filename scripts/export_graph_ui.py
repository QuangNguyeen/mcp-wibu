"""Export a standalone Knowledge Graph HTML UI."""

from __future__ import annotations

import argparse
import asyncio
import json

from engineering_mcp.application.services.project_knowledge_service import ProjectKnowledgeService
from engineering_mcp.config import get_settings
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.infrastructure.relational import (
    create_session_factory,
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.infrastructure.relational.repositories import SQLAlchemyKnowledgeGraphRepository
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import resolve_allowed_path, sanitize_error_message
from engineering_mcp.ui.graph_renderer import demo_graph, write_graph_html


async def _run() -> tuple[dict[str, object], int]:
    parser = argparse.ArgumentParser(description="Export a standalone Knowledge Graph UI")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--output-path", default=None)
    parser.add_argument("--limit", type=int, default=300)
    parser.add_argument("--relationship-limit", type=int, default=1000)
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    output = resolve_allowed_path(
        args.output_path or f"data/graph-ui/{args.project_id}-graph.html",
        settings.allowed_repository_roots,
        purpose="graph UI output path",
        must_exist=False,
    )

    if args.demo:
        graph = demo_graph(args.project_id)
        written = write_graph_html(args.project_id, graph, output)
        return (
            {
                "status": "COMPLETED",
                "mode": "demo",
                "project_id": args.project_id,
                "output_path": written.as_posix(),
                "statistics": graph.get("statistics", {}),
                "warnings": [],
            },
            0,
        )

    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    graph_repository = SQLAlchemyKnowledgeGraphRepository(create_session_factory(engine))
    try:
        export = await ProjectKnowledgeService(graph_repository).export_project_graph(
            project_id=args.project_id,
            limit=args.limit,
            relationship_limit=args.relationship_limit,
        )
        if not export["available"]:
            graph = {
                "project_id": args.project_id,
                "source": "sqlite_knowledge_graph",
                "nodes": [],
                "relationships": [],
                "statistics": {"node_count": 0, "relationship_count": 0},
                "warnings": export["warnings"],
            }
            written = write_graph_html(args.project_id, graph, output)
            return (
                {
                    "status": "FAILED",
                    "project_id": args.project_id,
                    "output_path": written.as_posix(),
                    "warnings": export["warnings"],
                },
                2,
            )
        graph = export["graph"]
        written = write_graph_html(args.project_id, graph, output)
        return (
            {
                "status": "COMPLETED",
                "mode": "sqlite",
                "project_id": args.project_id,
                "output_path": written.as_posix(),
                "statistics": graph.get("statistics", {}),
                "warnings": graph.get("warnings", []),
            },
            0,
        )
    finally:
        graph_repository.close()
        engine.dispose()


def main() -> int:
    try:
        result, exit_code = asyncio.run(_run())
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return exit_code
    except EngineeringMCPError as exc:
        print(
            json.dumps(
                {
                    "status": "FAILED",
                    "warnings": [sanitize_error_message(str(exc))],
                },
                indent=2,
                sort_keys=True,
                default=str,
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
