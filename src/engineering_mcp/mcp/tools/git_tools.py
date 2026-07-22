"""Git task MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.task_change_summary_service import TaskChangeSummaryService
from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.mcp.tools._errors import expected_error_response


def register_git_tools(mcp: FastMCP, service: TaskChangeSummaryService) -> None:
    @mcp.tool()
    async def find_task_commits(
        project_id: str,
        task_id: str,
        revision: str = "--all",
        max_commits: int = 100,
    ) -> dict[str, Any]:
        """Find Git commits whose metadata matches a task ID."""

        try:
            return await service.find_task_commits(project_id, task_id, revision, max_commits)
        except EngineeringMCPError as exc:
            return expected_error_response("find_task_commits", exc)

    @mcp.tool()
    async def summarize_task_changes(
        project_id: str,
        task_id: str,
        revision: str = "--all",
        include_tests: bool = True,
        include_database_impact: bool = True,
        include_raw_diff: bool = False,
        max_commits: int = 100,
    ) -> dict[str, Any]:
        """Summarize changes introduced by commits matching one task ID."""

        try:
            result = await service.summarize_task_changes(
                project_id,
                task_id,
                revision,
                max_commits,
                include_raw_diff,
            )
        except EngineeringMCPError as exc:
            return expected_error_response("summarize_task_changes", exc)
        if not include_tests:
            result.pop("tests", None)
        if not include_database_impact:
            result.pop("database_impact", None)
        return result
