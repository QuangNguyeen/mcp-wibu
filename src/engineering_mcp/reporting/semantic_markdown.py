"""Generate Markdown summaries from deterministic semantic analysis context."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engineering_mcp.code_intelligence.java.call_resolver import JavaCallResolver
from engineering_mcp.code_intelligence.java.jdk_cli_analyzer import JdkCliJavaAnalyzer
from engineering_mcp.code_intelligence.models import JavaAnalysisResult
from engineering_mcp.code_intelligence.mybatis.mapper_linker import MyBatisMapperLinker
from engineering_mcp.code_intelligence.mybatis.models import MapperLink, MyBatisStatement
from engineering_mcp.code_intelligence.mybatis.sql_extractor import MyBatisSqlExtractor
from engineering_mcp.code_intelligence.spring.endpoint_extractor import SpringEndpointExtractor
from engineering_mcp.database_intelligence.sql import SqlAnalyzer
from engineering_mcp.database_intelligence.sql.models import SqlAnalysisResult
from engineering_mcp.requirement_intelligence.document_reader import RequirementDocumentReader
from engineering_mcp.requirement_intelligence.extractor import RequirementExtractor
from engineering_mcp.requirement_intelligence.models import Requirement


@dataclass(frozen=True, slots=True)
class StatementLineage:
    statement: MyBatisStatement
    lineage: SqlAnalysisResult


@dataclass(frozen=True, slots=True)
class SemanticSummaryContext:
    project_id: str
    repository_path: Path
    generated_at: datetime
    java: JavaAnalysisResult
    endpoints: list[Any]
    resolved_calls: list[Any]
    mybatis_statements: list[MyBatisStatement]
    mapper_links: list[MapperLink]
    sql_lineage: list[StatementLineage]
    requirements: list[Requirement] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_structured_context(self) -> dict[str, Any]:
        """Build bounded structured context for a reader or external MCP client."""

        return {
            "project_id": self.project_id,
            "repository_path": self.repository_path.as_posix(),
            "generated_at": self.generated_at.isoformat(),
            "java": {
                "classes": [
                    {
                        "qualified_name": item.qualified_name,
                        "kind": item.kind,
                        "source_file": item.file,
                        "start_line": item.start_line,
                        "annotations": [annotation.raw for annotation in item.annotations],
                    }
                    for item in self.java.classes[:200]
                ],
                "method_count": len(self.java.methods),
                "field_count": len(self.java.fields),
            },
            "endpoints": [
                {
                    "id": endpoint.id,
                    "method": endpoint.http_method,
                    "path": endpoint.path,
                    "controller": endpoint.controller_class,
                    "handler": endpoint.controller_method,
                    "source": f"{endpoint.source_file}:{endpoint.source_line}",
                    "confidence": endpoint.confidence,
                }
                for endpoint in self.endpoints[:100]
            ],
            "calls": [
                {
                    "source": call.source_method.qualified_name,
                    "call": call.call.raw,
                    "targets": [target.qualified_name for target in call.target_candidates],
                    "confidence": call.confidence,
                    "resolution": call.resolution,
                }
                for call in self.resolved_calls[:200]
                if call.target_candidates
            ],
            "mybatis": [
                {
                    "namespace": statement.namespace,
                    "id": statement.statement_id,
                    "type": statement.statement_type,
                    "dynamic": statement.dynamic,
                    "parse_status": statement.parse_status,
                    "source": f"{statement.source_file}:{statement.start_line}",
                }
                for statement in self.mybatis_statements[:200]
            ],
            "sql_lineage": [
                {
                    "namespace": item.statement.namespace,
                    "statement_id": item.statement.statement_id,
                    "statement_type": item.lineage.statement_type,
                    "tables_read": list(item.lineage.tables_read),
                    "tables_written": list(item.lineage.tables_written),
                    "columns_read": list(item.lineage.columns_read),
                    "columns_written": list(item.lineage.columns_written),
                    "parse_status": item.lineage.parse_status,
                    "confidence": item.lineage.confidence,
                    "warnings": list(item.lineage.warnings),
                }
                for item in self.sql_lineage[:200]
            ],
            "requirements": [
                {
                    "requirement_id": requirement.requirement_id,
                    "title": requirement.title,
                    "acceptance_criteria": [
                        criterion.text for criterion in requirement.acceptance_criteria
                    ],
                    "confidence": requirement.confidence,
                }
                for requirement in self.requirements[:100]
            ],
            "warnings": self.warnings[:100],
            "consumer_instructions": {
                "mark_inferred_claims": True,
                "do_not_create_primary_graph_relationships": True,
                "base_summary_on_evidence": True,
            },
        }

    def to_ai_context(self) -> dict[str, Any]:
        """Backward-compatible alias for older callers."""

        return self.to_structured_context()


class MarkdownSummaryService:
    """Create semantic Markdown reports.

    The current implementation writes an evidence-based Markdown report locally.
    It does not call any external AI service and does not require an API key.
    """

    def __init__(self, java_analyzer: JdkCliJavaAnalyzer) -> None:
        self._java_analyzer = java_analyzer
        self._endpoint_extractor = SpringEndpointExtractor()
        self._mybatis_extractor = MyBatisSqlExtractor()
        self._mapper_linker = MyBatisMapperLinker()
        self._sql_analyzer = SqlAnalyzer()

    def build_context(
        self,
        project_id: str,
        repository_path: Path,
        requirement_document_path: Path | None = None,
    ) -> SemanticSummaryContext:
        repository_root = repository_path.resolve()
        java = self._java_analyzer.analyze(repository_root)
        endpoints = self._endpoint_extractor.extract(project_id, java)
        resolved_calls = JavaCallResolver(java).resolve_calls()
        statements = self._mybatis_extractor.extract(repository_root)
        mapper_links = self._mapper_linker.link(project_id, java, statements)
        sql_lineage = [
            StatementLineage(statement, self._sql_analyzer.analyze(statement.normalized_sql))
            for statement in statements
        ]
        requirements: list[Requirement] = []
        warnings = list(java.warnings) + list(java.errors)
        if requirement_document_path is not None:
            document = RequirementDocumentReader().read(requirement_document_path.resolve())
            requirements = RequirementExtractor().extract(document)
        return SemanticSummaryContext(
            project_id=project_id,
            repository_path=repository_root,
            generated_at=datetime.now(UTC),
            java=java,
            endpoints=endpoints,
            resolved_calls=resolved_calls,
            mybatis_statements=statements,
            mapper_links=mapper_links,
            sql_lineage=sql_lineage,
            requirements=requirements,
            warnings=warnings,
        )

    def write_markdown(
        self,
        context: SemanticSummaryContext,
        output_path: Path,
        include_structured_context: bool = True,
    ) -> Path:
        safe_output = _resolve_report_output(output_path)
        safe_output.parent.mkdir(parents=True, exist_ok=True)
        safe_output.write_text(
            render_markdown(context, include_structured_context=include_structured_context),
            encoding="utf-8",
        )
        return safe_output


def render_markdown(context: SemanticSummaryContext, include_structured_context: bool = True) -> str:
    lines: list[str] = []
    lines.append(f"# Semantic Summary - {context.project_id}")
    lines.append("")
    lines.append(f"- Generated at: `{context.generated_at.isoformat()}`")
    lines.append(f"- Repository: `{context.repository_path.as_posix()}`")
    lines.append("- Summary mode: `deterministic-evidence + structured context`")
    lines.append("")
    lines.append("## Executive Summary")
    lines.append("")
    lines.extend(_executive_summary(context))
    lines.append("")
    lines.append("## Java Inventory")
    lines.append("")
    lines.append(f"- Classes/interfaces: `{len(context.java.classes)}`")
    lines.append(f"- Methods: `{len(context.java.methods)}`")
    lines.append(f"- Fields: `{len(context.java.fields)}`")
    lines.append("")
    lines.append("## Spring Endpoints")
    lines.append("")
    if context.endpoints:
        lines.append("| Method | Path | Handler | Evidence | Confidence |")
        lines.append("| --- | --- | --- | --- | --- |")
        for endpoint in context.endpoints:
            lines.append(
                "| "
                f"`{endpoint.http_method}` | `{endpoint.path}` | "
                f"`{endpoint.controller_class}.{endpoint.controller_method}` | "
                f"`{endpoint.source_file}:{endpoint.source_line}` | "
                f"`{endpoint.confidence:.2f}` |"
            )
    else:
        lines.append("No Spring MVC endpoints were detected.")
    lines.append("")
    lines.append("## Resolved Calls")
    lines.append("")
    call_rows = [item for item in context.resolved_calls if item.target_candidates]
    if call_rows:
        lines.append("| Source | Call | Target candidates | Resolution | Confidence |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in call_rows:
            targets = ", ".join(f"`{target.qualified_name}`" for target in item.target_candidates)
            lines.append(
                f"| `{item.source_method.qualified_name}` | `{item.call.raw}` | "
                f"{targets} | `{item.resolution}` | `{item.confidence:.2f}` |"
            )
    else:
        lines.append("No resolvable method calls were detected.")
    lines.append("")
    lines.append("## MyBatis Statements")
    lines.append("")
    if context.mybatis_statements:
        lines.append("| Namespace | ID | Type | Dynamic | Evidence |")
        lines.append("| --- | --- | --- | --- | --- |")
        for statement in context.mybatis_statements:
            lines.append(
                f"| `{statement.namespace}` | `{statement.statement_id}` | "
                f"`{statement.statement_type}` | `{statement.dynamic}` | "
                f"`{statement.source_file}:{statement.start_line}` |"
            )
    else:
        lines.append("No MyBatis mapper statements were detected.")
    lines.append("")
    lines.append("## SQL And Database Impact")
    lines.append("")
    if context.sql_lineage:
        lines.append("| Statement | Type | Tables written | Columns written | Columns read | Status |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for item in context.sql_lineage:
            lineage = item.lineage
            lines.append(
                f"| `{item.statement.namespace}.{item.statement.statement_id}` | "
                f"`{lineage.statement_type}` | {_join_code(lineage.tables_written)} | "
                f"{_join_code(lineage.columns_written)} | {_join_code(lineage.columns_read)} | "
                f"`{lineage.parse_status}` |"
            )
    else:
        lines.append("No SQL lineage was detected.")
    lines.append("")
    lines.append("## Requirements")
    lines.append("")
    if context.requirements:
        for requirement in context.requirements:
            lines.append(f"### {requirement.requirement_id} - {requirement.title}")
            lines.append("")
            lines.append(f"- Confidence: `{requirement.confidence:.2f}`")
            if requirement.acceptance_criteria:
                lines.append("- Acceptance criteria:")
                for criterion in requirement.acceptance_criteria:
                    lines.append(f"  - {criterion.text}")
            lines.append("")
    else:
        lines.append("No requirement document was provided or no requirements were extracted.")
    lines.append("")
    lines.append("## Warnings")
    lines.append("")
    if context.warnings:
        for warning in context.warnings:
            lines.append(f"- {warning}")
    else:
        lines.append("- No analyzer warnings.")
    lines.append("")
    lines.append("## External Consumer Notes")
    lines.append("")
    lines.append("- Claims in this report are based on deterministic extractors unless marked inferred.")
    lines.append("- No API key is required to generate this report.")
    lines.append("- A separate MCP client or internal system may optionally consume the structured context below.")
    lines.append("- Generated business wording should keep confidence/evidence and must not create primary `CALLS`, `EXECUTES`, or `WRITES_TO` relationships.")
    if include_structured_context:
        lines.append("")
        lines.append("## Structured Context")
        lines.append("")
        lines.append("```json")
        lines.append(json.dumps(context.to_structured_context(), indent=2, sort_keys=True, default=str))
        lines.append("```")
    lines.append("")
    return "\n".join(lines)


def _executive_summary(context: SemanticSummaryContext) -> list[str]:
    lines = [
        f"- Detected `{len(context.endpoints)}` Spring endpoint(s), "
        f"`{len(context.mybatis_statements)}` MyBatis statement(s), and "
        f"`{len(context.sql_lineage)}` SQL lineage record(s).",
    ]
    written_tables = sorted(
        {
            table
            for item in context.sql_lineage
            for table in item.lineage.tables_written
        }
    )
    written_columns = sorted(
        {
            column
            for item in context.sql_lineage
            for column in item.lineage.columns_written
        }
    )
    if written_tables:
        lines.append(f"- Database tables written: {_join_code(written_tables)}.")
    if written_columns:
        lines.append(f"- Database columns written: {_join_code(written_columns)}.")
    if context.requirements:
        lines.append(f"- Extracted `{len(context.requirements)}` requirement(s) for traceability review.")
    lines.append("- Business-level interpretation should be treated as inferred unless backed by direct evidence.")
    return lines


def _join_code(values: list[str] | tuple[str, ...]) -> str:
    if not values:
        return "-"
    return ", ".join(f"`{value}`" for value in values)


def _resolve_report_output(output_path: Path) -> Path:
    if output_path.is_absolute():
        return output_path
    return (Path.cwd() / output_path).resolve()
