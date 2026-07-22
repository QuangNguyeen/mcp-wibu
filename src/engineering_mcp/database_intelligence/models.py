"""Database metadata and SQL lineage models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class DatabaseColumn:
    schema: str
    table: str
    name: str
    data_type: str | None = None
    nullable: bool | None = None
    ordinal_position: int | None = None
    comment: str | None = None


@dataclass(frozen=True, slots=True)
class DatabaseTable:
    schema: str
    name: str
    table_type: str | None = None
    comment: str | None = None
    columns: tuple[DatabaseColumn, ...] = ()


@dataclass(frozen=True, slots=True)
class SqlLineage:
    statement_type: str
    tables_read: tuple[str, ...] = ()
    tables_written: tuple[str, ...] = ()
    columns_read: tuple[str, ...] = ()
    columns_written: tuple[str, ...] = ()
    aliases: dict[str, str] = field(default_factory=dict)
    parse_status: str = "EXACT"
    confidence: float = 1.0
    warnings: tuple[str, ...] = ()
