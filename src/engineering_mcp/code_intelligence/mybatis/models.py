"""MyBatis mapper metadata models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class MyBatisSqlFragment:
    id: str
    sql: str
    source_file: str
    source_line: int | None = None


@dataclass(frozen=True, slots=True)
class MyBatisStatement:
    namespace: str
    statement_id: str
    statement_type: str
    raw_sql: str
    normalized_sql: str
    source_file: str
    start_line: int | None = None
    end_line: int | None = None
    parameter_type: str | None = None
    result_type: str | None = None
    result_map: str | None = None
    dynamic: bool = False
    dynamic_tags: tuple[str, ...] = field(default_factory=tuple)
    parse_status: str = "EXACT"
    warnings: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class MyBatisMapper:
    namespace: str
    source_file: str
    statements: tuple[MyBatisStatement, ...]
    fragments: tuple[MyBatisSqlFragment, ...] = ()
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class MapperLink:
    mapper_method_id: str
    statement: MyBatisStatement
    confidence: float
    resolution: str
    warnings: tuple[str, ...] = ()
