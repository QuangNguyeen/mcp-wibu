"""Generate a Markdown semantic summary for a Java/MyBatis repository."""

from __future__ import annotations

import argparse
import asyncio
import json

from engineering_mcp.application.services.markdown_summary_service import (
    SemanticMarkdownSummaryService,
)
from engineering_mcp.code_intelligence.java.jdk_cli_analyzer import JdkCliJavaAnalyzer
from engineering_mcp.config import get_settings
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.reporting.semantic_markdown import MarkdownSummaryService
from engineering_mcp.shared.logging import configure_logging
from engineering_mcp.shared.security import sanitize_error_message


async def _run() -> dict[str, object]:
    parser = argparse.ArgumentParser(description="Generate semantic Markdown summary")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--repository-path", required=True)
    parser.add_argument("--output-path", default=None)
    parser.add_argument("--requirement-document-path", default=None)
    parser.add_argument("--no-structured-context", action="store_true")
    parser.add_argument("--no-ai-context", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()

    settings = get_settings()
    configure_logging(settings.log_level)
    service = SemanticMarkdownSummaryService(
        MarkdownSummaryService(JdkCliJavaAnalyzer(settings)),
        settings.allowed_repository_roots,
    )
    return await service.generate_markdown_summary(
        project_id=args.project_id,
        repository_path=args.repository_path,
        output_path=args.output_path,
        requirement_document_path=args.requirement_document_path,
        include_structured_context=not (args.no_structured_context or args.no_ai_context),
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


if __name__ == "__main__":
    raise SystemExit(main())
