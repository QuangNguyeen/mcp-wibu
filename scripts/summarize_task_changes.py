"""CLI entry point for Git task change summaries."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from engineering_mcp.application.services.task_change_summary_service import TaskChangeSummaryService
from engineering_mcp.config import get_settings
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.domain.models.metadata import ProjectMetadata
from engineering_mcp.domain.repositories.repository_repository import RepositoryMetadata
from engineering_mcp.infrastructure.relational import (
    create_session_factory,
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.infrastructure.relational.repositories import (
    SQLAlchemyGitCommitRepository,
    SQLAlchemyProjectRepository,
    SQLAlchemyRepositoryConfigurationRepository,
    SQLAlchemyTaskSummaryRepository,
)
from engineering_mcp.shared.identifiers import repository_id as stable_repository_id
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import sanitize_error_message


async def _run() -> dict[str, object]:
    parser = argparse.ArgumentParser(description="Summarize task commits")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--repository-path")
    parser.add_argument("--revision", default="--all")
    parser.add_argument("--max-commits", type=int, default=100)
    parser.add_argument("--include-raw-diff", action="store_true")
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    session_factory = create_session_factory(engine)
    project_repo = SQLAlchemyProjectRepository(session_factory)
    repository_repo = SQLAlchemyRepositoryConfigurationRepository(session_factory)
    project_repo.save(ProjectMetadata(args.project_id, args.project_id))
    if args.repository_path:
        repo_id = stable_repository_id(args.project_id, "backend")
        repository_repo.save(
            RepositoryMetadata(
                id=repo_id,
                project_id=args.project_id,
                name="backend",
                path=str(Path(args.repository_path).resolve()),
            )
        )
    service = TaskChangeSummaryService(
        repository_repo,
        SQLAlchemyGitCommitRepository(session_factory),
        SQLAlchemyTaskSummaryRepository(session_factory),
        settings.allowed_repository_roots,
    )
    return await service.summarize_task_changes(
        args.project_id,
        args.task_id,
        revision=args.revision,
        max_commits=args.max_commits,
        include_raw_diff=args.include_raw_diff,
    )


def main() -> int:
    try:
        result = asyncio.run(_run())
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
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
                default=str,
            )
        )
        return 2
    except Exception as exc:
        print(
            json.dumps(
                {
                    "status": "FAILED",
                    "warnings": [f"Task summary failed: {sanitize_error_message(exc.__class__.__name__)}"],
                },
                indent=2,
                sort_keys=True,
                default=str,
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
