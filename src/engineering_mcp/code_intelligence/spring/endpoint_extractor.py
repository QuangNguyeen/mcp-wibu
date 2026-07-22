"""Extract Spring MVC endpoint metadata from Java analyzer output."""

from __future__ import annotations

from engineering_mcp.code_intelligence.models import JavaAnalysisResult, SpringEndpoint
from engineering_mcp.code_intelligence.spring.annotation_parser import (
    annotation,
    combine_paths,
    has_annotation,
    mapping_methods,
    mapping_paths,
)
from engineering_mcp.shared.identifiers import endpoint_id


class SpringEndpointExtractor:
    def extract(self, project_id: str, analysis: JavaAnalysisResult) -> list[SpringEndpoint]:
        classes = {item.qualified_name: item for item in analysis.classes}
        endpoints: list[SpringEndpoint] = []
        for method in analysis.methods:
            controller = classes.get(method.class_qualified_name)
            if controller is None:
                continue
            if not has_annotation(controller.annotations, "RestController", "Controller"):
                continue
            method_mapping = annotation(
                method.annotations,
                "GetMapping",
                "PostMapping",
                "PutMapping",
                "PatchMapping",
                "DeleteMapping",
                "RequestMapping",
            )
            if method_mapping is None:
                continue
            class_mapping = annotation(controller.annotations, "RequestMapping")
            for class_path in mapping_paths(class_mapping):
                for method_path in mapping_paths(method_mapping):
                    path = combine_paths(class_path, method_path)
                    for http_method in mapping_methods(method_mapping):
                        endpoints.append(
                            SpringEndpoint(
                                id=endpoint_id(project_id, http_method, path),
                                project_id=project_id,
                                http_method=http_method,
                                path=path,
                                controller_class=controller.qualified_name,
                                controller_method=method.name,
                                method_signature=method.signature,
                                source_file=method.file,
                                source_line=method.start_line,
                            )
                        )
        return endpoints
