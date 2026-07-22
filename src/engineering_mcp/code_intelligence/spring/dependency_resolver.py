"""Extract Spring dependency injection metadata."""

from __future__ import annotations

from engineering_mcp.code_intelligence.models import InjectionCandidate, JavaAnalysisResult
from engineering_mcp.code_intelligence.spring.annotation_parser import has_annotation


class SpringDependencyResolver:
    def extract_injections(self, analysis: JavaAnalysisResult) -> list[InjectionCandidate]:
        candidates: list[InjectionCandidate] = []
        for field in analysis.fields:
            confidence = 0.75 if has_annotation(field.annotations, "Autowired") else 0.55
            candidates.append(
                InjectionCandidate(
                    owner_class=field.class_qualified_name,
                    dependency_name=field.name,
                    dependency_type=field.type_name,
                    source_file=field.file,
                    source_line=field.start_line,
                    confidence=confidence,
                )
            )
        for method in analysis.methods:
            if method.constructor and method.parameters:
                for parameter in method.parameters:
                    candidates.append(
                        InjectionCandidate(
                            owner_class=method.class_qualified_name,
                            dependency_name=parameter.name,
                            dependency_type=parameter.type_name,
                            source_file=method.file,
                            source_line=method.start_line,
                            confidence=0.85,
                        )
                    )
        return candidates
