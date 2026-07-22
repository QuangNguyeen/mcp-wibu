"""Git repository wrapper."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.domain.errors import GitRepositoryError


def open_git_repository(path: Path):
    try:
        from git import Repo
    except ImportError as exc:
        raise GitRepositoryError("GitPython is not installed.") from exc
    try:
        return Repo(str(path), search_parent_directories=True)
    except Exception as exc:
        raise GitRepositoryError(f"Failed to open Git repository: {exc.__class__.__name__}") from exc
