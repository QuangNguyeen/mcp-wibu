"""Aggregate task commit changes into a structured summary."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.database_intelligence.sql import SqlAnalyzer
from engineering_mcp.git_intelligence.commit_diff_reader import CommitDiffReader
from engineering_mcp.git_intelligence.models import CommitDiff, TaskChangeSummary, TaskCommit


class TaskChangeAggregator:
    def __init__(self, diff_reader: CommitDiffReader | None = None, sql_analyzer: SqlAnalyzer | None = None) -> None:
        self._diff_reader = diff_reader or CommitDiffReader()
        self._sql_analyzer = sql_analyzer or SqlAnalyzer()

    def summarize(
        self,
        repository_path: Path,
        normalized_task_id: str,
        commits: list[TaskCommit],
        include_raw_diff: bool = False,
    ) -> TaskChangeSummary:
        diffs = [
            self._diff_reader.read(repository_path, commit, include_patch=include_raw_diff)
            for commit in commits
        ]
        return self._aggregate(normalized_task_id, diffs)

    def _aggregate(self, normalized_task_id: str, diffs: list[CommitDiff]) -> TaskChangeSummary:
        changed_files = sorted({file.path for diff in diffs for file in diff.files})
        insertions = sum(file.insertions for diff in diffs for file in diff.files)
        deletions = sum(file.deletions for diff in diffs for file in diff.files)
        technical_changes: list[str] = []
        tests_added: list[str] = []
        tests_modified: list[str] = []
        db_impact: dict[tuple[str, str], set[str]] = {}
        warnings: list[str] = []
        for diff in diffs:
            warnings.extend(diff.warnings)
            for file in diff.files:
                technical_changes.append(f"{file.change_type} {file.classification} {file.path}")
                if file.classification == "TEST":
                    if file.change_type == "ADDED":
                        tests_added.append(file.path)
                    elif file.change_type == "MODIFIED":
                        tests_modified.append(file.path)
                if file.patch and file.classification in {"SQL_SCRIPT", "MYBATIS_XML"}:
                    for line in file.patch.splitlines():
                        if not line.startswith("+") or line.startswith("+++"):
                            continue
                        analysis = self._sql_analyzer.analyze(line[1:])
                        for table in analysis.tables_written:
                            db_impact.setdefault((table, "WRITE"), set()).update(
                                col.split(".")[-1] for col in analysis.columns_written
                            )
                        for table in analysis.tables_read:
                            db_impact.setdefault((table, "READ"), set()).update(
                                col.split(".")[-1] for col in analysis.columns_read
                            )
        impact_rows = tuple(
            {"table": table, "access": access, "columns": sorted(columns)}
            for (table, access), columns in sorted(db_impact.items())
        )
        possibly_missing = []
        if not tests_added and not tests_modified:
            possibly_missing.append("No changed test files were detected for this task.")
        return TaskChangeSummary(
            task_id=normalized_task_id,
            commit_count=len(diffs),
            commits=tuple(diff.commit for diff in diffs),
            changed_files=tuple(changed_files),
            statistics={
                "changed_files": len(changed_files),
                "insertions": insertions,
                "deletions": deletions,
            },
            technical_changes=tuple(technical_changes),
            database_impact=impact_rows,
            tests={
                "added": tests_added,
                "modified": tests_modified,
                "possibly_missing": possibly_missing,
            },
            warnings=tuple(warnings),
        )
