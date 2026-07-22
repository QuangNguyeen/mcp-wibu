"""Changed-file classification."""

from __future__ import annotations

from pathlib import Path


def classify_file(path: str, is_binary: bool = False) -> str:
    if is_binary:
        return "BINARY"
    suffix = Path(path).suffix.lower()
    parts = {part.lower() for part in Path(path).parts}
    if suffix == ".java":
        return "TEST" if "test" in parts or path.endswith("Test.java") else "JAVA_SOURCE"
    if suffix == ".xml" and ("mapper" in path.lower() or "mybatis" in path.lower()):
        return "MYBATIS_XML"
    if suffix == ".sql":
        return "SQL_SCRIPT"
    if suffix in {".yml", ".yaml", ".properties", ".json", ".xml"}:
        return "CONFIGURATION"
    if suffix in {".md", ".txt", ".adoc"}:
        return "DOCUMENTATION"
    return "OTHER"
