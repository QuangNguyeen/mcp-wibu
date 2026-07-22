"""Read per-commit diffs for task commits."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.domain.errors import GitDiffError
from engineering_mcp.git_intelligence.change_classifier import classify_file
from engineering_mcp.git_intelligence.models import ChangedFile, CommitDiff, TaskCommit
from engineering_mcp.git_intelligence.repository import open_git_repository


class CommitDiffReader:
    def read(self, repository_path: Path, commit: TaskCommit, include_patch: bool = False) -> CommitDiff:
        repo = open_git_repository(repository_path)
        git_commit = repo.commit(commit.sha)
        warnings: list[str] = []
        if git_commit.parents:
            parent = git_commit.parents[0]
            if len(git_commit.parents) > 1:
                warnings.append("Merge commit diff uses first parent.")
            diff_index = parent.diff(git_commit, create_patch=include_patch, find_renames=True)
        else:
            diff_index = git_commit.diff(NULL_TREE, create_patch=include_patch)
        files: list[ChangedFile] = []
        stats = git_commit.stats.files
        try:
            for diff in diff_index:
                path = diff.b_path or diff.a_path or ""
                old_path = diff.a_path if diff.renamed_file else None
                change_type = _change_type(diff)
                file_stats = stats.get(path, {})
                is_binary = bool(diff.diff and b"\0" in diff.diff[:8000])
                patch = diff.diff.decode("utf-8", errors="replace") if include_patch and diff.diff else None
                files.append(
                    ChangedFile(
                        path=path,
                        old_path=old_path,
                        change_type=change_type,
                        classification=classify_file(path, is_binary),
                        insertions=int(file_stats.get("insertions", 0)),
                        deletions=int(file_stats.get("deletions", 0)),
                        is_binary=is_binary,
                        patch=None if is_binary else patch,
                    )
                )
        except Exception as exc:
            raise GitDiffError(f"Failed to read commit diff: {exc.__class__.__name__}") from exc
        return CommitDiff(commit=commit, files=tuple(files), warnings=tuple(warnings))


def _change_type(diff) -> str:
    if diff.new_file:
        return "ADDED"
    if diff.deleted_file:
        return "DELETED"
    if diff.renamed_file:
        return "RENAMED"
    return "MODIFIED"


NULL_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
