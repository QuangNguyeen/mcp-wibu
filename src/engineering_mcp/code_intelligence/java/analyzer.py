"""Java analyzer protocol."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from engineering_mcp.code_intelligence.models import JavaAnalysisResult


class JavaSemanticAnalyzer(Protocol):
    def analyze(self, source_root: Path) -> JavaAnalysisResult:
        ...
