"""Application service for Git task commit discovery and summaries."""

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from engineering_mcp.domain.repositories import (
    GitChangedFileMetadata,
    GitCommitMetadata,
    GitCommitRepository,
    RepositoryConfigurationRepository,
    TaskMetadata,
    TaskSummaryMetadata,
    TaskSummaryRepository,
)
from engineering_mcp.git_intelligence import TaskChangeAggregator, TaskCommitFinder, TaskIdMatcher
from engineering_mcp.git_intelligence.commit_diff_reader import CommitDiffReader
from engineering_mcp.git_intelligence.models import TaskChangeSummary, TaskCommit
from engineering_mcp.shared.identifiers import commit_id as stable_commit_id
from engineering_mcp.shared.identifiers import task_id as stable_task_id
from engineering_mcp.shared.security import resolve_allowed_path


class TaskChangeSummaryService:
    def __init__(
        self,
        repository_repository: RepositoryConfigurationRepository,
        git_commit_repository: GitCommitRepository,
        task_summary_repository: TaskSummaryRepository,
        allowed_roots: tuple[Path, ...] = (),
    ) -> None:
        self._repositories = repository_repository
        self._git_commits = git_commit_repository
        self._task_summaries = task_summary_repository
        self._allowed_roots = allowed_roots
        self._matcher = TaskIdMatcher()
        self._finder = TaskCommitFinder(self._matcher)
        self._aggregator = TaskChangeAggregator()
        self._diff_reader = CommitDiffReader()

    async def find_task_commits(
        self,
        project_id: str,
        task_id: str,
        revision: str = "--all",
        max_commits: int = 100,
    ) -> dict[str, Any]:
        repository_path = await self._first_repository_path(project_id)
        normalized = self._matcher.normalize(task_id).normalized
        commits = await asyncio.to_thread(
            self._finder.find,
            repository_path,
            normalized,
            revision,
            max_commits,
        )
        return {
            "task_id": normalized,
            "commit_count": len(commits),
            "commits": [_commit_to_dict(commit) for commit in commits],
            "warnings": [],
        }

    async def summarize_task_changes(
        self,
        project_id: str,
        task_id: str,
        revision: str = "--all",
        max_commits: int = 100,
        include_raw_diff: bool = False,
    ) -> dict[str, Any]:
        repository_path = await self._first_repository_path(project_id)
        normalized = self._matcher.normalize(task_id).normalized
        commits = await asyncio.to_thread(
            self._finder.find,
            repository_path,
            normalized,
            revision,
            max_commits,
        )
        summary = await asyncio.to_thread(
            self._aggregator.summarize,
            repository_path,
            normalized,
            commits,
            include_raw_diff,
        )
        await asyncio.to_thread(self._persist_summary, project_id, normalized, summary)
        return _summary_to_dict(summary)

    async def _first_repository_path(self, project_id: str) -> Path:
        repositories = await asyncio.to_thread(self._repositories.get_for_project, project_id)
        if not repositories:
            raise ValueError(f"No repository metadata is configured for project {project_id}.")
        return resolve_allowed_path(
            repositories[0].path,
            self._allowed_roots,
            purpose="repository path",
        )

    def _persist_summary(self, project_id: str, normalized: str, summary: TaskChangeSummary) -> None:
        task_database_id = stable_task_id(project_id, normalized)
        self._task_summaries.save_task(TaskMetadata(task_database_id, project_id, normalized))
        for commit in summary.commits:
            commit_database_id = stable_commit_id(project_id, commit.sha)
            self._git_commits.save_commit(
                GitCommitMetadata(
                    id=commit_database_id,
                    project_id=project_id,
                    sha=commit.sha,
                    short_sha=commit.short_sha,
                    message=commit.message,
                    author_name=commit.author_name,
                    author_email=commit.author_email,
                    committed_at=commit.committed_at,
                    parent_shas=",".join(commit.parent_shas),
                    is_merge=commit.is_merge,
                )
            )
            self._task_summaries.link_commit(task_database_id, commit_database_id, "COMMIT_MESSAGE", 1.0)
        self._task_summaries.save_summary(
            TaskSummaryMetadata(
                task_id=task_database_id,
                summary_version="mvp-v1",
                summary_json=json.dumps(_summary_to_dict(summary), sort_keys=True, default=str),
            )
        )


def _commit_to_dict(commit: TaskCommit) -> dict[str, Any]:
    return {
        "sha": commit.sha,
        "short_sha": commit.short_sha,
        "message": commit.message,
        "author_name": commit.author_name,
        "author_email": commit.author_email,
        "committed_at": commit.committed_at.isoformat() if commit.committed_at else None,
        "parent_shas": list(commit.parent_shas),
        "is_merge": commit.is_merge,
    }


def _summary_to_dict(summary: TaskChangeSummary) -> dict[str, Any]:
    data = asdict(summary)
    data["commits"] = [_commit_to_dict(commit) for commit in summary.commits]
    return data
