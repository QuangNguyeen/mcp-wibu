"""Read-only SQL guard for external database metadata access.

The application does not expose arbitrary SQL execution. This guard is still
used before every JDBC cursor execution so future metadata queries fail closed
if a non-read statement is introduced by mistake.
"""

from __future__ import annotations

import re

from engineering_mcp.domain.errors import DatabaseReadOnlyViolationError

_ALLOWED_FIRST_KEYWORDS = {"SELECT", "WITH"}
_BLOCKED_KEYWORDS = {
    "ALTER",
    "ANALYZE",
    "BEGIN",
    "CALL",
    "COMMENT",
    "COMMIT",
    "CREATE",
    "DELETE",
    "DROP",
    "EXEC",
    "EXECUTE",
    "GRANT",
    "INSERT",
    "LOCK",
    "MERGE",
    "PURGE",
    "RENAME",
    "REVOKE",
    "ROLLBACK",
    "SAVEPOINT",
    "SET",
    "TRUNCATE",
    "UPDATE",
}
_WORD_RE = re.compile(r"\b[A-Z_][A-Z0-9_$#]*\b")


def assert_read_only_sql(sql: str) -> None:
    """Raise when SQL is not a single conservative read-only statement."""

    normalized = _strip_comments_and_literals(sql).strip().upper()
    if not normalized:
        raise DatabaseReadOnlyViolationError("External database SQL is empty.")
    if ";" in normalized:
        raise DatabaseReadOnlyViolationError(
            "External database SQL must be a single read-only metadata query."
        )

    words = _WORD_RE.findall(normalized)
    if not words:
        raise DatabaseReadOnlyViolationError("External database SQL has no statement keyword.")
    if words[0] not in _ALLOWED_FIRST_KEYWORDS:
        raise DatabaseReadOnlyViolationError(
            f"External database SQL must start with SELECT or WITH, got {words[0]}."
        )

    blocked = sorted(set(words) & _BLOCKED_KEYWORDS)
    if blocked:
        raise DatabaseReadOnlyViolationError(
            f"External database SQL contains blocked keyword: {blocked[0]}."
        )


def _strip_comments_and_literals(sql: str) -> str:
    chars: list[str] = []
    index = 0
    length = len(sql)
    while index < length:
        current = sql[index]
        nxt = sql[index + 1] if index + 1 < length else ""

        if current == "-" and nxt == "-":
            index += 2
            while index < length and sql[index] not in "\r\n":
                index += 1
            chars.append(" ")
            continue

        if current == "/" and nxt == "*":
            index += 2
            while index + 1 < length and not (sql[index] == "*" and sql[index + 1] == "/"):
                index += 1
            index = min(index + 2, length)
            chars.append(" ")
            continue

        if current == "'":
            index += 1
            while index < length:
                if sql[index] == "'" and index + 1 < length and sql[index + 1] == "'":
                    index += 2
                    continue
                if sql[index] == "'":
                    index += 1
                    break
                index += 1
            chars.append(" ")
            continue

        if current == '"':
            index += 1
            while index < length:
                if sql[index] == '"' and index + 1 < length and sql[index + 1] == '"':
                    index += 2
                    continue
                if sql[index] == '"':
                    index += 1
                    break
                index += 1
            chars.append(" ")
            continue

        chars.append(current)
        index += 1
    return "".join(chars)
