"""Build structured AI summarization context without sending unbounded diffs."""

from __future__ import annotations

from engineering_mcp.git_intelligence.models import TaskChangeSummary


def build_ai_summary_context(summary: TaskChangeSummary) -> dict[str, object]:
    return {
        "task_id": summary.task_id,
        "commit_count": summary.commit_count,
        "commits": [
            {"sha": commit.short_sha, "message": commit.message, "is_merge": commit.is_merge}
            for commit in summary.commits
        ],
        "statistics": summary.statistics,
        "changed_files": list(summary.changed_files)[:100],
        "technical_changes": list(summary.technical_changes)[:100],
        "database_impact": list(summary.database_impact),
        "tests": summary.tests,
        "warnings": list(summary.warnings),
        "inferred": True,
    }
