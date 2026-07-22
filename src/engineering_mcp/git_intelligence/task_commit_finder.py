"""Find commits that belong to a task."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.domain.errors import TaskCommitNotFoundError
from engineering_mcp.git_intelligence.models import TaskCommit
from engineering_mcp.git_intelligence.repository import open_git_repository
from engineering_mcp.git_intelligence.task_id_matcher import TaskIdMatcher


class TaskCommitFinder:
    def __init__(self, matcher: TaskIdMatcher | None = None) -> None:
        self._matcher = matcher or TaskIdMatcher()

    def find(
        self,
        repository_path: Path,
        task_id: str,
        revision: str = "--all",
        max_commits: int = 100,
    ) -> list[TaskCommit]:
        repo = open_git_repository(repository_path)
        pattern = self._matcher.pattern(task_id)
        commits = []
        for commit in repo.iter_commits(revision, max_count=max_commits):
            message = commit.message.strip()
            refs = " ".join(ref.name for ref in repo.refs if ref.commit == commit)
            if pattern.search(message) or pattern.search(refs):
                commits.append(_to_task_commit(commit))
        commits.sort(key=lambda item: item.committed_at or item.short_sha)
        if not commits:
            raise TaskCommitNotFoundError(f"No commits matched task {task_id}.")
        return commits


def _to_task_commit(commit) -> TaskCommit:
    committed_at = commit.committed_datetime
    return TaskCommit(
        sha=commit.hexsha,
        short_sha=commit.hexsha[:8],
        message=commit.message.strip(),
        author_name=getattr(commit.author, "name", None),
        author_email=getattr(commit.author, "email", None),
        committed_at=committed_at,
        parent_shas=tuple(parent.hexsha for parent in commit.parents),
        is_merge=len(commit.parents) > 1,
    )
