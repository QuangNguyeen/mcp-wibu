"""Conservative Java call target resolution."""

from __future__ import annotations

from engineering_mcp.code_intelligence.java.symbol_table import JavaSymbolTable
from engineering_mcp.code_intelligence.models import JavaAnalysisResult, ResolvedCall
from engineering_mcp.shared.constants import Resolution


class JavaCallResolver:
    def __init__(self, analysis: JavaAnalysisResult) -> None:
        self._analysis = analysis
        self._symbols = JavaSymbolTable(analysis)

    def resolve_calls(self) -> list[ResolvedCall]:
        resolved: list[ResolvedCall] = []
        field_types = {(field.class_qualified_name, field.name): field.type_name for field in self._analysis.fields}
        for method in self._analysis.methods:
            for call in method.calls:
                candidates = []
                resolution = Resolution.MEDIUM
                confidence = 0.55
                if call.scope:
                    field_type = field_types.get((method.class_qualified_name, call.scope))
                    if field_type:
                        candidates = self._symbols.find_methods(field_type, call.name)
                        resolution = Resolution.HIGH if candidates else Resolution.UNRESOLVED
                        confidence = 0.9 if candidates else 0.0
                if not candidates:
                    candidates = self._symbols.find_methods(method.class_qualified_name, call.name)
                    if candidates:
                        resolution = Resolution.MEDIUM
                        confidence = 0.65
                resolved.append(
                    ResolvedCall(
                        source_method=method,
                        call=call,
                        target_candidates=tuple(candidates),
                        confidence=confidence,
                        resolution=resolution.value,
                        warnings=() if candidates else ("Call target could not be resolved exactly.",),
                    )
                )
        return resolved
