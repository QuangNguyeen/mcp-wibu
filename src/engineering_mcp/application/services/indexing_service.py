"""Repository indexing orchestration service."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engineering_mcp.code_intelligence.java.call_resolver import JavaCallResolver
from engineering_mcp.code_intelligence.java.jdk_cli_analyzer import JdkCliJavaAnalyzer
from engineering_mcp.code_intelligence.mybatis import MyBatisMapperLinker, MyBatisSqlExtractor
from engineering_mcp.code_intelligence.scanner import RepositoryScanner
from engineering_mcp.code_intelligence.spring import SpringDependencyResolver, SpringEndpointExtractor
from engineering_mcp.database_intelligence.lineage_builder import SqlLineageBuilder
from engineering_mcp.database_intelligence.sql import SqlAnalyzer
from engineering_mcp.domain.models.metadata import IndexRunMetadata, IndexStatistics
from engineering_mcp.domain.repositories import (
    IndexRunRepository,
    SourceFileMetadata,
    SourceFileRepository,
)
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.knowledge.repositories import Evidence, KnowledgeNode, KnowledgeRelationship
from engineering_mcp.shared.identifiers import (
    class_id,
    endpoint_id,
    field_id,
    interface_id,
    method_id,
    mybatis_id,
    source_file_id,
)
from engineering_mcp.shared.security import resolve_allowed_path


class IndexingService:
    def __init__(
        self,
        index_run_repository: IndexRunRepository,
        source_file_repository: SourceFileRepository,
        graph_repository: GraphHealthRepository,
        java_analyzer: JdkCliJavaAnalyzer,
        allowed_roots: tuple[Path, ...] = (),
    ) -> None:
        self._index_runs = index_run_repository
        self._source_files = source_file_repository
        self._graph = graph_repository
        self._java_analyzer = java_analyzer
        self._scanner = RepositoryScanner()
        self._allowed_roots = allowed_roots

    async def index_repository(
        self,
        project_id: str,
        repository_id: str,
        repository_path: str,
        commit_hash: str | None = None,
        branch_name: str | None = None,
    ) -> dict[str, Any]:
        index_run = await asyncio.to_thread(
            self._index_runs.create,
            IndexRunMetadata(
                id=0,
                project_id=project_id,
                repository_id=repository_id,
                commit_hash=commit_hash,
                branch_name=branch_name,
                indexer_version="mvp-all-phases-v1",
                status="RUNNING",
                started_at=datetime.now(UTC),
            ),
        )
        try:
            result = await asyncio.to_thread(
                self._index_repository_sync,
                project_id,
                repository_id,
                resolve_allowed_path(
                    repository_path,
                    self._allowed_roots,
                    purpose="repository path",
                ),
                commit_hash,
            )
            await asyncio.to_thread(
                self._index_runs.mark_completed,
                index_run.id,
                IndexStatistics(
                    files_scanned=result["files_scanned"],
                    symbols_found=result["symbols_found"],
                ),
            )
            result["index_run_id"] = index_run.id
            result["status"] = "COMPLETED"
            return result
        except Exception as exc:
            await asyncio.to_thread(self._index_runs.mark_failed, index_run.id, str(exc))
            return {
                "index_run_id": index_run.id,
                "status": "FAILED",
                "warnings": [f"Repository indexing failed: {exc.__class__.__name__}"],
            }

    def _index_repository_sync(
        self,
        project_id: str,
        repository_id: str,
        repository_path: Path,
        commit_hash: str | None,
    ) -> dict[str, Any]:
        files = self._scanner.scan(repository_path)
        self._source_files.upsert_many(
            [
                SourceFileMetadata(
                    project_id=project_id,
                    repository_id=repository_id,
                    path=file.relative_path,
                    content_hash=file.content_hash,
                    last_indexed_commit=commit_hash,
                )
                for file in files
            ]
        )
        java_result = self._java_analyzer.analyze(repository_path)
        mybatis_statements = MyBatisSqlExtractor().extract(repository_path)
        nodes, relationships = self._build_graph(project_id, java_result, mybatis_statements, commit_hash)
        self._graph.save_nodes(nodes)
        self._graph.save_relationships(relationships)
        return {
            "files_scanned": len(files),
            "symbols_found": len(nodes),
            "warnings": list(java_result.warnings) + list(java_result.errors),
        }

    def _build_graph(self, project_id: str, java_result, mybatis_statements, commit_hash):
        nodes: list[KnowledgeNode] = []
        relationships: list[KnowledgeRelationship] = []
        owner_node_ids: dict[str, str] = {}
        for cls in java_result.classes:
            node_id = interface_id(project_id, cls.qualified_name) if cls.kind == "INTERFACE" else class_id(project_id, cls.qualified_name)
            owner_node_ids[cls.qualified_name] = node_id
            evidence = Evidence(cls.file, cls.start_line, cls.end_line, commit_hash, "jdk-java-analyzer-v1")
            nodes.append(
                KnowledgeNode(
                    id=node_id,
                    labels=(
                        "JavaInterface" if cls.kind == "INTERFACE" else "JavaClass",
                        "Interface" if cls.kind == "INTERFACE" else "Class",
                        "Symbol",
                    ),
                    properties={
                        "projectId": project_id,
                        "name": cls.name,
                        "qualifiedName": cls.qualified_name,
                        "kind": cls.kind,
                        "sourceFile": cls.file,
                        "startLine": cls.start_line,
                        "endLine": cls.end_line,
                        "annotations": [ann.raw for ann in cls.annotations],
                    },
                    evidence=evidence,
                )
            )
            file_node_id = source_file_id(project_id, cls.file)
            nodes.append(
                KnowledgeNode(
                    id=file_node_id,
                    labels=("SourceFile",),
                    properties={"projectId": project_id, "path": cls.file},
                    evidence=evidence,
                )
            )
            relationships.append(KnowledgeRelationship(file_node_id, node_id, "DECLARES", evidence=evidence))
        for method in java_result.methods:
            node_id = method_id(project_id, method.class_qualified_name, method.signature)
            owner_id = owner_node_ids.get(method.class_qualified_name, class_id(project_id, method.class_qualified_name))
            evidence = Evidence(method.file, method.start_line, method.end_line, commit_hash, "jdk-java-analyzer-v1")
            nodes.append(
                KnowledgeNode(
                    id=node_id,
                    labels=("JavaMethod", "Method", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "name": method.name,
                        "qualifiedName": method.qualified_name,
                        "signature": method.signature,
                        "sourceFile": method.file,
                        "startLine": method.start_line,
                        "endLine": method.end_line,
                        "annotations": [ann.raw for ann in method.annotations],
                    },
                    evidence=evidence,
                )
            )
            relationships.append(KnowledgeRelationship(owner_id, node_id, "DECLARES", evidence=evidence))
        for field in java_result.fields:
            node_id = field_id(project_id, field.class_qualified_name, field.name)
            owner_id = owner_node_ids.get(field.class_qualified_name, class_id(project_id, field.class_qualified_name))
            evidence = Evidence(field.file, field.start_line, field.end_line, commit_hash, "jdk-java-analyzer-v1")
            nodes.append(
                KnowledgeNode(
                    id=node_id,
                    labels=("JavaField", "Field", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "name": field.name,
                        "type": field.type_name,
                        "sourceFile": field.file,
                    },
                    evidence=evidence,
                )
            )
            relationships.append(KnowledgeRelationship(owner_id, node_id, "DECLARES", evidence=evidence))
        for resolved in JavaCallResolver(java_result).resolve_calls():
            source_id = method_id(
                project_id, resolved.source_method.class_qualified_name, resolved.source_method.signature
            )
            for target in resolved.target_candidates:
                relationships.append(
                    KnowledgeRelationship(
                        source_id,
                        method_id(project_id, target.class_qualified_name, target.signature),
                        "CALLS",
                        confidence=resolved.confidence,
                        resolution=resolved.resolution,
                        evidence=Evidence(
                            resolved.source_method.file,
                            resolved.call.line,
                            None,
                            commit_hash,
                            "java-call-resolver-v1",
                        ),
                    )
                )
        for endpoint in SpringEndpointExtractor().extract(project_id, java_result):
            controller_method_id = method_id(project_id, endpoint.controller_class, endpoint.method_signature)
            evidence = Evidence(endpoint.source_file, endpoint.source_line, None, commit_hash, "spring-endpoint-v1")
            nodes.append(
                KnowledgeNode(
                    id=endpoint.id,
                    labels=("Endpoint", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "httpMethod": endpoint.http_method,
                        "path": endpoint.path,
                        "name": f"{endpoint.http_method} {endpoint.path}",
                    },
                    evidence=evidence,
                )
            )
            relationships.append(KnowledgeRelationship(endpoint.id, controller_method_id, "HANDLED_BY", evidence=evidence))
        for injection in SpringDependencyResolver().extract_injections(java_result):
            relationships.append(
                KnowledgeRelationship(
                    class_id(project_id, injection.owner_class),
                    class_id(project_id, injection.dependency_type),
                    "INJECTS",
                    confidence=injection.confidence,
                    resolution="MEDIUM",
                    evidence=Evidence(injection.source_file, injection.source_line, None, commit_hash, "spring-di-v1"),
                )
            )
        linker = MyBatisMapperLinker()
        for link in linker.link(project_id, java_result, mybatis_statements):
            stmt = link.statement
            stmt_id = mybatis_id(project_id, stmt.namespace, stmt.statement_id)
            evidence = Evidence(stmt.source_file, stmt.start_line, stmt.end_line, commit_hash, "mybatis-parser-v1")
            nodes.append(
                KnowledgeNode(
                    id=stmt_id,
                    labels=("MyBatisStatement", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "namespace": stmt.namespace,
                        "name": stmt.statement_id,
                        "statementType": stmt.statement_type,
                        "dynamic": stmt.dynamic,
                        "parseStatus": stmt.parse_status,
                    },
                    evidence=evidence,
                )
            )
            if link.mapper_method_id:
                relationships.append(
                    KnowledgeRelationship(
                        link.mapper_method_id,
                        stmt_id,
                        "EXECUTES",
                        confidence=link.confidence,
                        resolution=link.resolution,
                        evidence=evidence,
                    )
                )
            sql_analysis = SqlAnalyzer().analyze(stmt.normalized_sql)
            sql_nodes, sql_rels = SqlLineageBuilder().build(
                project_id,
                stmt.namespace,
                stmt.statement_id,
                sql_analysis,
                source_file=stmt.source_file,
                source_line=stmt.start_line,
            )
            nodes.extend(sql_nodes)
            relationships.extend(sql_rels)
            relationships.append(
                KnowledgeRelationship(
                    stmt_id,
                    sql_nodes[0].id,
                    "EXECUTES",
                    confidence=sql_analysis.confidence,
                    resolution=sql_analysis.parse_status,
                    evidence=evidence,
                )
            )
        return _dedupe_nodes(nodes), relationships


def _dedupe_nodes(nodes: list[KnowledgeNode]) -> list[KnowledgeNode]:
    return list({node.id: node for node in nodes}.values())
