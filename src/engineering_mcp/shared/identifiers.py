"""Stable domain identifier helpers."""

from __future__ import annotations

import re
from pathlib import Path


_SEPARATOR_RE = re.compile(r"[^A-Za-z0-9_.:/#{}$-]+")


def normalize_segment(value: str) -> str:
    """Normalize an identifier segment without making it opaque."""

    cleaned = _SEPARATOR_RE.sub("-", value.strip())
    cleaned = re.sub(r"-{2,}", "-", cleaned).strip("-")
    return cleaned


def project_id(name: str) -> str:
    return f"project:{normalize_segment(name)}"


def repository_id(project: str, repository: str) -> str:
    return f"repository:{normalize_segment(project)}:{normalize_segment(repository)}"


def source_file_id(project: str, file_path: str | Path) -> str:
    return f"file:{normalize_segment(project)}:{Path(file_path).as_posix()}"


def class_id(project: str, qualified_name: str) -> str:
    return f"class:{normalize_segment(project)}:{qualified_name}"


def interface_id(project: str, qualified_name: str) -> str:
    return f"interface:{normalize_segment(project)}:{qualified_name}"


def method_id(project: str, class_qualified_name: str, signature: str) -> str:
    return f"method:{normalize_segment(project)}:{class_qualified_name}#{signature}"


def field_id(project: str, class_qualified_name: str, field_name: str) -> str:
    return f"field:{normalize_segment(project)}:{class_qualified_name}#{field_name}"


def endpoint_id(project: str, http_method: str, path: str) -> str:
    return f"endpoint:{normalize_segment(project)}:{http_method.upper()}:{path}"


def mybatis_id(project: str, namespace: str, statement_id: str) -> str:
    return f"mybatis:{normalize_segment(project)}:{namespace}:{statement_id}"


def sql_id(project: str, namespace: str, statement_id: str) -> str:
    return f"sql:{normalize_segment(project)}:{namespace}:{statement_id}"


def database_id(project: str, database_name: str) -> str:
    return f"database:{normalize_segment(project)}:{normalize_segment(database_name)}"


def schema_id(project: str, schema: str) -> str:
    return f"schema:{normalize_segment(project)}:{normalize_segment(schema)}"


def table_id(project: str, schema: str, table: str) -> str:
    return f"table:{normalize_segment(project)}:{normalize_segment(schema)}:{normalize_segment(table)}"


def column_id(project: str, schema: str, table: str, column: str) -> str:
    return (
        f"column:{normalize_segment(project)}:{normalize_segment(schema)}:"
        f"{normalize_segment(table)}:{normalize_segment(column)}"
    )


def requirement_id(project: str, external_id: str) -> str:
    return f"requirement:{normalize_segment(project)}:{normalize_segment(external_id)}"


def acceptance_criterion_id(project: str, requirement_external_id: str, ordinal: int) -> str:
    return (
        f"criterion:{normalize_segment(project)}:"
        f"{normalize_segment(requirement_external_id)}:{ordinal}"
    )


def test_case_id(project: str, qualified_name: str) -> str:
    return f"test:{normalize_segment(project)}:{qualified_name}"


def commit_id(project: str, sha: str) -> str:
    return f"commit:{normalize_segment(project)}:{sha}"


def task_id(project: str, normalized_task_id: str) -> str:
    return f"task:{normalize_segment(project)}:{normalize_segment(normalized_task_id)}"
