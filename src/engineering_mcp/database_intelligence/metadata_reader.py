"""Tibero metadata reader.

This reader only executes fixed metadata queries. It does not expose arbitrary
SQL execution to MCP callers.
"""

from __future__ import annotations

from collections.abc import Iterable
import re
from typing import Any

from engineering_mcp.database_intelligence.connector import DatabaseConnector
from engineering_mcp.database_intelligence.models import DatabaseColumn, DatabaseTable
from engineering_mcp.database_intelligence.read_only_guard import assert_read_only_sql
from engineering_mcp.domain.errors import DatabaseMetadataPermissionError, DatabaseReadOnlyViolationError


TABLE_QUERY = """
SELECT OWNER, TABLE_NAME, 'TABLE' AS TABLE_TYPE, COMMENTS
FROM ALL_TAB_COMMENTS
WHERE OWNER = ?
"""

COLUMN_QUERY = """
SELECT OWNER, TABLE_NAME, COLUMN_NAME, DATA_TYPE, NULLABLE, COLUMN_ID
FROM ALL_TAB_COLUMNS
WHERE OWNER = ?
ORDER BY TABLE_NAME, COLUMN_ID
"""

_SCHEMA_NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_$#]{0,127}$")


class TiberoMetadataReader:
    def __init__(self, connector: DatabaseConnector) -> None:
        self._connector = connector

    def read_schema(self, schema: str) -> list[DatabaseTable]:
        schema_upper = _normalize_schema_name(schema)
        connection = self._connector.connect()
        try:
            table_rows = _fetch_all(connection, TABLE_QUERY, [schema_upper])
            column_rows = _fetch_all(connection, COLUMN_QUERY, [schema_upper])
        except DatabaseReadOnlyViolationError:
            raise
        except Exception as exc:
            raise DatabaseMetadataPermissionError(
                f"Failed to read Tibero metadata: {exc.__class__.__name__}"
            ) from exc
        finally:
            try:
                connection.close()
            except Exception:
                pass

        columns_by_table: dict[str, list[DatabaseColumn]] = {}
        for row in column_rows:
            owner, table_name, column_name, data_type, nullable, column_id = row[:6]
            columns_by_table.setdefault(str(table_name).upper(), []).append(
                DatabaseColumn(
                    schema=str(owner).upper(),
                    table=str(table_name).upper(),
                    name=str(column_name).upper(),
                    data_type=str(data_type) if data_type is not None else None,
                    nullable=str(nullable).upper() == "Y" if nullable is not None else None,
                    ordinal_position=int(column_id) if column_id is not None else None,
                )
            )
        tables: list[DatabaseTable] = []
        for row in table_rows:
            owner, table_name, table_type, comment = row[:4]
            tables.append(
                DatabaseTable(
                    schema=str(owner).upper(),
                    name=str(table_name).upper(),
                    table_type=str(table_type) if table_type is not None else None,
                    comment=str(comment) if comment is not None else None,
                    columns=tuple(columns_by_table.get(str(table_name).upper(), [])),
                )
            )
        return tables


def _fetch_all(connection: Any, sql: str, params: Iterable[Any]) -> list[tuple[Any, ...]]:
    assert_read_only_sql(sql)
    cursor = connection.cursor()
    try:
        cursor.execute(sql, list(params))
        return [tuple(row) for row in cursor.fetchall()]
    finally:
        cursor.close()


def _normalize_schema_name(schema: str) -> str:
    schema_upper = schema.strip().upper()
    if not _SCHEMA_NAME_RE.fullmatch(schema_upper):
        raise DatabaseMetadataPermissionError("Database schema name is invalid.")
    return schema_upper
