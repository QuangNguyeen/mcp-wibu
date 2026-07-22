"""Initialize SQLite metadata and Knowledge Graph tables."""

from __future__ import annotations

import json

from sqlalchemy import inspect

from engineering_mcp.config import get_settings
from engineering_mcp.infrastructure.relational import (
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.shared.logging import configure_logging


def main() -> int:
    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    try:
        initialize_database(engine)
        tables = sorted(inspect(engine).get_table_names())
        print(
            json.dumps(
                {
                    "status": "COMPLETED",
                    "database_url": settings.sqlalchemy_database_url,
                    "graph_backend": settings.graph_backend,
                    "tables": tables,
                    "warnings": [],
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
