"""Link MyBatis XML statements to Java mapper methods."""

from __future__ import annotations

from engineering_mcp.code_intelligence.models import JavaAnalysisResult
from engineering_mcp.code_intelligence.mybatis.models import MapperLink, MyBatisStatement
from engineering_mcp.shared.constants import Resolution
from engineering_mcp.shared.identifiers import method_id


class MyBatisMapperLinker:
    def link(
        self,
        project_id: str,
        analysis: JavaAnalysisResult,
        statements: list[MyBatisStatement],
    ) -> list[MapperLink]:
        methods_by_key = {
            (method.class_qualified_name, method.name): method
            for method in analysis.methods
            if method.class_qualified_name
        }
        links: list[MapperLink] = []
        for statement in statements:
            method = methods_by_key.get((statement.namespace, statement.statement_id))
            if method is None:
                links.append(
                    MapperLink(
                        mapper_method_id="",
                        statement=statement,
                        confidence=0.0,
                        resolution=Resolution.UNRESOLVED.value,
                        warnings=("Mapper interface method was not found.",),
                    )
                )
                continue
            links.append(
                MapperLink(
                    mapper_method_id=method_id(
                        project_id,
                        method.class_qualified_name,
                        method.signature,
                    ),
                    statement=statement,
                    confidence=1.0,
                    resolution=Resolution.EXACT.value,
                )
            )
        return links
