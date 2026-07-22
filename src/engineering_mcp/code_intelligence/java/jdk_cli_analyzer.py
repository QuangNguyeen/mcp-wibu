"""Python subprocess wrapper for the JDK Compiler Tree API analyzer CLI."""

from __future__ import annotations

import subprocess
from pathlib import Path

from engineering_mcp.config import Settings
from engineering_mcp.code_intelligence.java.parser import parse_java_analyzer_jsonl
from engineering_mcp.code_intelligence.models import JavaAnalysisResult
from engineering_mcp.domain.errors import (
    JavaAnalysisError,
    JavaAnalysisTimeoutError,
    JavaAnalyzerNotAvailableError,
)


class JdkCliJavaAnalyzer:
    def __init__(self, settings: Settings, timeout_seconds: int = 300) -> None:
        self._settings = settings
        self._timeout_seconds = timeout_seconds

    def analyze(self, source_root: Path) -> JavaAnalysisResult:
        if not source_root.exists():
            raise JavaAnalysisError(f"Source root does not exist: {source_root}")
        command = [
            self._settings.java_command,
            "-cp",
            self._settings.java_analyzer_classpath,
            "com.company.indexer.JavaAstIndexer",
            str(source_root),
        ]
        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=self._timeout_seconds,
                check=False,
            )
        except FileNotFoundError as exc:
            raise JavaAnalyzerNotAvailableError(
                f"Java command is not available: {self._settings.java_command}"
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise JavaAnalysisTimeoutError(
                f"Java analysis timed out after {self._timeout_seconds} seconds."
            ) from exc

        result = parse_java_analyzer_jsonl(source_root, completed.stdout)
        warnings = list(result.warnings)
        errors = list(result.errors)
        if completed.stderr.strip():
            warnings.append(completed.stderr.strip())
        if completed.returncode != 0:
            errors.append(f"Java analyzer exited with status {completed.returncode}.")
        return JavaAnalysisResult(
            source_root=result.source_root,
            classes=result.classes,
            methods=result.methods,
            fields=result.fields,
            warnings=tuple(warnings),
            errors=tuple(errors),
        )
