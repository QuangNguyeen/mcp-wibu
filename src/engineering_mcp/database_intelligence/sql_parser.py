"""Backward-compatible SQL parser facade."""

from __future__ import annotations

from engineering_mcp.database_intelligence.sql.analyzer import SqlAnalyzer
from engineering_mcp.database_intelligence.sql.models import SqlAnalysisResult


def analyze_sql(sql: str) -> SqlAnalysisResult:
    return SqlAnalyzer().analyze(sql)
