"""Repository file scanning utilities."""

from __future__ import annotations

import hashlib
from pathlib import Path

from engineering_mcp.code_intelligence.models import SourceFile


LANGUAGE_BY_SUFFIX = {
    ".java": "JAVA",
    ".xml": "XML",
    ".sql": "SQL",
    ".md": "MARKDOWN",
    ".txt": "TEXT",
}


class RepositoryScanner:
    def __init__(self, ignored_dirs: set[str] | None = None) -> None:
        self._ignored_dirs = ignored_dirs or {".git", "target", "build", ".idea", ".venv", "__pycache__"}

    def scan(self, repository_root: Path) -> list[SourceFile]:
        root = repository_root.resolve()
        if not root.exists() or not root.is_dir():
            raise FileNotFoundError(f"Repository path does not exist: {repository_root}")
        files: list[SourceFile] = []
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if any(part in self._ignored_dirs for part in path.relative_to(root).parts):
                continue
            language = LANGUAGE_BY_SUFFIX.get(path.suffix.lower(), "OTHER")
            files.append(
                SourceFile(
                    path=path,
                    relative_path=path.relative_to(root).as_posix(),
                    content_hash=sha256_file(path),
                    language=language,
                )
            )
        return sorted(files, key=lambda file: file.relative_path)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
