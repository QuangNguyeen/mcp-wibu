"""In-memory Java symbol table built from analyzer output."""

from __future__ import annotations

from collections import defaultdict

from engineering_mcp.code_intelligence.models import JavaAnalysisResult, JavaClass, JavaMethod


class JavaSymbolTable:
    def __init__(self, analysis: JavaAnalysisResult) -> None:
        self.classes_by_qualified_name = {item.qualified_name: item for item in analysis.classes}
        self.classes_by_simple_name: dict[str, list[JavaClass]] = defaultdict(list)
        self.methods_by_class: dict[str, list[JavaMethod]] = defaultdict(list)
        self.methods_by_simple_name: dict[str, list[JavaMethod]] = defaultdict(list)
        for item in analysis.classes:
            self.classes_by_simple_name[item.name].append(item)
        for method in analysis.methods:
            self.methods_by_class[method.class_qualified_name].append(method)
            self.methods_by_simple_name[method.name].append(method)

    def find_class(self, name: str) -> list[JavaClass]:
        if name in self.classes_by_qualified_name:
            return [self.classes_by_qualified_name[name]]
        return list(self.classes_by_simple_name.get(name, []))

    def find_methods(self, class_name: str, method_name: str) -> list[JavaMethod]:
        class_candidates = self.find_class(class_name)
        if class_candidates:
            class_names = {candidate.qualified_name for candidate in class_candidates}
            return [
                method
                for method in self.methods_by_simple_name.get(method_name, [])
                if method.class_qualified_name in class_names
            ]
        return list(self.methods_by_simple_name.get(method_name, []))
