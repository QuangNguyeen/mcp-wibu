"""Shared constants and controlled vocabularies."""

from __future__ import annotations

from enum import StrEnum


class Resolution(StrEnum):
    EXACT = "EXACT"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    UNRESOLVED = "UNRESOLVED"


class SqlParseStatus(StrEnum):
    EXACT = "EXACT"
    PARTIAL = "PARTIAL"
    FAILED = "FAILED"


class ImpactCategory(StrEnum):
    DIRECT = "DIRECT"
    LIKELY = "LIKELY"
    POSSIBLE = "POSSIBLE"
    UNRESOLVED = "UNRESOLVED"


DEFAULT_CONFIDENCE_DETERMINISTIC = 1.0
DEFAULT_CONFIDENCE_HIGH = 0.9
DEFAULT_CONFIDENCE_MEDIUM = 0.65
DEFAULT_CONFIDENCE_LOW = 0.35
DEFAULT_GRAPH_LIMIT = 100
DEFAULT_GRAPH_DEPTH = 6
MAX_GRAPH_DEPTH = 12
MAX_RESULT_LIMIT = 500
