"""CLI entry point for repository indexing."""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

from engineering_mcp.application.services.indexing_service import IndexingService
from engineering_mcp.code_intelligence.java.jdk_cli_analyzer import JdkCliJavaAnalyzer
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
    SQLAlchemyIndexRunRepository,
    SQLAlchemyKnowledgeGraphRepository,
    SQLAlchemyProjectRepository,
    SQLAlchemyRepositoryConfigurationRepository,
    SQLAlchemySourceFileRepository,
)
from engineering_mcp.shared.identifiers import repository_id as stable_repository_id
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import sanitize_error_message


async def _run() -> dict[str, object]:
    parser = argparse.ArgumentParser(description="Index a Java/MyBatis repository")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--repository-path", required=True)
    parser.add_argument("--repository-id")
    parser.add_argument("--repository-name", default="backend")
    parser.add_argument("--branch")
    parser.add_argument("--commit")
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    session_factory = create_session_factory(engine)
    repository_repository = SQLAlchemyRepositoryConfigurationRepository(session_factory)
    requested_repository_id = args.repository_id or stable_repository_id(
        args.project_id, args.repository_name
    )
    existing_repository = next(
        (
            repository
            for repository in repository_repository.get_for_project(args.project_id)
            if repository.name == args.repository_name
        ),
        None,
    )
    repository_id = existing_repository.id if existing_repository else requested_repository_id
    SQLAlchemyProjectRepository(session_factory).save(ProjectMetadata(args.project_id, args.project_id))
    repository_repository.save(
        RepositoryMetadata(
            id=repository_id,
            project_id=args.project_id,
            name=args.repository_name,
            path=str(Path(args.repository_path).resolve()),
            default_branch=args.branch,
        )
    )
    service = IndexingService(
        SQLAlchemyIndexRunRepository(session_factory),
        SQLAlchemySourceFileRepository(session_factory),
        SQLAlchemyKnowledgeGraphRepository(session_factory),
        JdkCliJavaAnalyzer(settings),
        settings.allowed_repository_roots,
    )
    return await service.index_repository(
        args.project_id,
        repository_id,
        args.repository_path,
        commit_hash=args.commit,
        branch_name=args.branch,
    )


def exit_code_for_result(result: dict[str, object]) -> int:
    return 0 if result.get("status") == "COMPLETED" else 2


def main() -> int:
    try:
        result = asyncio.run(_run())
        print(json.dumps(result, indent=2, sort_keys=True, default=str))
        return exit_code_for_result(result)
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
                    "warnings": [
                        f"Repository indexing failed: {sanitize_error_message(exc.__class__.__name__)}"
                    ],
                },
                indent=2,
                sort_keys=True,
                default=str,
            )
        )
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
