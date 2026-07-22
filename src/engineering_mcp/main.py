"""Command entry point for the Engineering Intelligence MCP server."""

from __future__ import annotations

import argparse
import asyncio
import json
from dataclasses import dataclass
from collections.abc import Callable, Sequence

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from engineering_mcp.application.services import (
    CodeFlowService,
    DatabaseService,
    ImpactAnalysisService,
    IndexingService,
    ProjectKnowledgeService,
    ProjectStatusService,
    RequirementService,
    SemanticMarkdownSummaryService,
    ServerInfoService,
    SymbolService,
    TaskChangeSummaryService,
)
from engineering_mcp.config import Settings, get_settings
from engineering_mcp.code_intelligence.java.jdk_cli_analyzer import JdkCliJavaAnalyzer
from engineering_mcp.infrastructure.relational import (
    create_session_factory,
    create_sqlalchemy_engine,
    initialize_database,
)
from engineering_mcp.infrastructure.relational.repositories import (
    SQLAlchemyGitCommitRepository,
    SQLAlchemyIndexRunRepository,
    SQLAlchemyKnowledgeGraphRepository,
    SQLAlchemyProjectRepository,
    SQLAlchemyRepositoryConfigurationRepository,
    SQLAlchemySourceFileRepository,
    SQLAlchemyTaskSummaryRepository,
)
from engineering_mcp.mcp.server import create_mcp_server
from engineering_mcp.reporting.semantic_markdown import MarkdownSummaryService
from engineering_mcp.shared.logging import configure_logging, get_logger


@dataclass(slots=True)
class ApplicationContainer:
    settings: Settings
    engine: Engine
    session_factory: Callable[[], Session]
    graph_repository: SQLAlchemyKnowledgeGraphRepository
    server_info_service: ServerInfoService
    project_status_service: ProjectStatusService
    project_knowledge_service: ProjectKnowledgeService
    symbol_service: SymbolService
    code_flow_service: CodeFlowService
    database_service: DatabaseService
    requirement_service: RequirementService
    impact_analysis_service: ImpactAnalysisService
    task_change_summary_service: TaskChangeSummaryService
    indexing_service: IndexingService
    markdown_summary_service: SemanticMarkdownSummaryService

    def close(self) -> None:
        self.graph_repository.close()
        self.engine.dispose()


def build_application(settings: Settings) -> ApplicationContainer:
    """Build the application dependency graph."""

    engine = create_sqlalchemy_engine(settings.sqlalchemy_database_url)
    initialize_database(engine)
    session_factory = create_session_factory(engine)
    project_repository = SQLAlchemyProjectRepository(session_factory)
    index_run_repository = SQLAlchemyIndexRunRepository(session_factory)
    repository_repository = SQLAlchemyRepositoryConfigurationRepository(session_factory)
    source_file_repository = SQLAlchemySourceFileRepository(session_factory)
    git_commit_repository = SQLAlchemyGitCommitRepository(session_factory)
    task_summary_repository = SQLAlchemyTaskSummaryRepository(session_factory)
    graph_repository = SQLAlchemyKnowledgeGraphRepository(session_factory)
    allowed_roots = settings.allowed_repository_roots
    return ApplicationContainer(
        settings=settings,
        engine=engine,
        session_factory=session_factory,
        graph_repository=graph_repository,
        server_info_service=ServerInfoService(settings, graph_repository),
        project_status_service=ProjectStatusService(project_repository, index_run_repository),
        project_knowledge_service=ProjectKnowledgeService(graph_repository),
        symbol_service=SymbolService(graph_repository),
        code_flow_service=CodeFlowService(graph_repository),
        database_service=DatabaseService(graph_repository),
        requirement_service=RequirementService(graph_repository, allowed_roots),
        impact_analysis_service=ImpactAnalysisService(graph_repository),
        task_change_summary_service=TaskChangeSummaryService(
            repository_repository,
            git_commit_repository,
            task_summary_repository,
            allowed_roots,
        ),
        indexing_service=IndexingService(
            index_run_repository,
            source_file_repository,
            graph_repository,
            JdkCliJavaAnalyzer(settings),
            allowed_roots,
        ),
        markdown_summary_service=SemanticMarkdownSummaryService(
            MarkdownSummaryService(JdkCliJavaAnalyzer(settings)),
            allowed_roots,
        ),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Engineering Intelligence MCP Server")
    parser.add_argument(
        "--check",
        action="store_true",
        help="initialize storage, report server status as JSON, and exit",
    )
    args = parser.parse_args(argv)

    settings = get_settings()
    configure_logging(settings.log_level)
    logger = get_logger(__name__)
    container = build_application(settings)

    try:
        if args.check:
            response = asyncio.run(container.server_info_service.get_server_info())
            print(json.dumps(response.model_dump(mode="json"), indent=2, sort_keys=True))
            return 0

        logger.info("starting_mcp_server", transport=settings.mcp_transport)
        mcp = create_mcp_server(
            server_info_service=container.server_info_service,
            project_status_service=container.project_status_service,
            project_knowledge_service=container.project_knowledge_service,
            symbol_service=container.symbol_service,
            code_flow_service=container.code_flow_service,
            database_service=container.database_service,
            requirement_service=container.requirement_service,
            impact_analysis_service=container.impact_analysis_service,
            task_change_summary_service=container.task_change_summary_service,
            markdown_summary_service=container.markdown_summary_service,
        )
        mcp.run()
        return 0
    finally:
        container.close()


if __name__ == "__main__":
    raise SystemExit(main())
