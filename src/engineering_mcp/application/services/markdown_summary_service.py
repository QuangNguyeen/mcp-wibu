"""Application service for Markdown semantic reports."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from engineering_mcp.reporting.semantic_markdown import MarkdownSummaryService
from engineering_mcp.shared.security import resolve_allowed_path


class SemanticMarkdownSummaryService:
    def __init__(
        self,
        markdown_summary_service: MarkdownSummaryService,
        allowed_roots: tuple[Path, ...] = (),
    ) -> None:
        self._markdown_summary_service = markdown_summary_service
        self._allowed_roots = allowed_roots

    async def generate_markdown_summary(
        self,
        project_id: str,
        repository_path: str,
        output_path: str | None = None,
        requirement_document_path: str | None = None,
        include_structured_context: bool = True,
    ) -> dict[str, Any]:
        repository = resolve_allowed_path(
            repository_path,
            self._allowed_roots,
            purpose="repository path",
        )
        output = resolve_allowed_path(
            output_path or f"data/reports/{project_id}-semantic-summary.md",
            self._allowed_roots,
            purpose="report output path",
            must_exist=False,
        )
        requirement = (
            resolve_allowed_path(
                requirement_document_path,
                self._allowed_roots,
                purpose="requirement document path",
            )
            if requirement_document_path
            else None
        )

        context = await asyncio.to_thread(
            self._markdown_summary_service.build_context,
            project_id,
            repository,
            requirement,
        )
        written = await asyncio.to_thread(
            self._markdown_summary_service.write_markdown,
            context,
            output,
            include_structured_context,
        )
        return {
            "project_id": project_id,
            "repository_path": context.repository_path.as_posix(),
            "output_path": written.as_posix(),
            "summary_mode": "deterministic-evidence + structured context",
            "statistics": {
                "classes": len(context.java.classes),
                "methods": len(context.java.methods),
                "fields": len(context.java.fields),
                "endpoints": len(context.endpoints),
                "mybatis_statements": len(context.mybatis_statements),
                "sql_lineage_records": len(context.sql_lineage),
                "requirements": len(context.requirements),
            },
            "warnings": context.warnings,
        }
