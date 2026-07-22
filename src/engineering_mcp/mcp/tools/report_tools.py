"""Report-generation MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.markdown_summary_service import (
    SemanticMarkdownSummaryService,
)
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.mcp.tools._errors import expected_error_response


def register_report_tools(mcp: FastMCP, service: SemanticMarkdownSummaryService) -> None:
    @mcp.tool()
    async def generate_markdown_summary(
        project_id: str,
        repository_path: str,
        output_path: str | None = None,
        requirement_document_path: str | None = None,
        include_structured_context: bool = True,
        include_ai_context: bool | None = None,
    ) -> dict[str, Any]:
        """Generate a Markdown semantic summary for a Java/MyBatis project."""

        try:
            return await service.generate_markdown_summary(
                project_id=project_id,
                repository_path=repository_path,
                output_path=output_path,
                requirement_document_path=requirement_document_path,
                include_structured_context=include_structured_context
                if include_ai_context is None
                else include_ai_context,
            )
        except EngineeringMCPError as exc:
            return expected_error_response("generate_markdown_summary", exc)
