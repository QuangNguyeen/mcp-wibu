"""MCP tool error response helpers."""

from __future__ import annotations

from typing import Any

from engineering_mcp.domain.errors import EngineeringMCPError
from engineering_mcp.shared.security import sanitize_error_message


def expected_error_response(tool: str, exc: EngineeringMCPError) -> dict[str, Any]:
    return {
        "tool": tool,
        "available": False,
        "status": "FAILED",
        "warnings": [sanitize_error_message(str(exc))],
        "results": [],
    }
