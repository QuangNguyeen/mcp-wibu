"""Conservative Java type resolution helpers."""

from __future__ import annotations

from engineering_mcp.code_intelligence.java.symbol_table import JavaSymbolTable
from engineering_mcp.code_intelligence.models import JavaClass


class JavaTypeResolver:
    def __init__(self, symbol_table: JavaSymbolTable) -> None:
        self._symbol_table = symbol_table

    def resolve(self, type_name: str) -> list[JavaClass]:
        cleaned = type_name.strip()
        if not cleaned:
            return []
        cleaned = cleaned.replace("[]", "")
        if "<" in cleaned:
            cleaned = cleaned.split("<", 1)[0]
        return self._symbol_table.find_class(cleaned)
