"""SQL analyzer models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class SqlAnalysisResult:
    statement_type: str
    tables_read: tuple[str, ...] = ()
    tables_written: tuple[str, ...] = ()
    columns_read: tuple[str, ...] = ()
    columns_written: tuple[str, ...] = ()
    aliases: dict[str, str] = field(default_factory=dict)
    parse_status: str = "EXACT"
    confidence: float = 1.0
    warnings: tuple[str, ...] = ()
    raw_sql: str | None = None
