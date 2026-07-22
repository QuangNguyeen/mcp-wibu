"""Application service for requirement processing."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from engineering_mcp.application.services._graph_helpers import graph_available, node_to_dict, unavailable
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository
from engineering_mcp.knowledge.repositories import Evidence, KnowledgeNode, KnowledgeRelationship
from engineering_mcp.requirement_intelligence import (
    RequirementDocumentReader,
    RequirementExtractor,
    RequirementTraceabilityLinker,
)
from engineering_mcp.shared.identifiers import acceptance_criterion_id, requirement_id
from engineering_mcp.shared.security import resolve_allowed_path


class RequirementService:
    def __init__(
        self,
        graph_repository: GraphHealthRepository,
        allowed_roots: tuple[Path, ...] = (),
    ) -> None:
        self._graph_repository = graph_repository
        self._reader = RequirementDocumentReader()
        self._extractor = RequirementExtractor()
        self._linker = RequirementTraceabilityLinker()
        self._allowed_roots = allowed_roots

    async def search_requirements(self, project_id: str, query: str, limit: int = 20) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("search_requirements", detail)
        nodes = await asyncio.to_thread(self._graph_repository.search_symbols, project_id, query, limit)
        requirement_nodes = [node for node in nodes if "Requirement" in node.labels]
        return {
            "available": True,
            "project_id": project_id,
            "query": query,
            "results": [node_to_dict(node) for node in requirement_nodes],
            "warnings": [],
        }

    async def get_requirement(self, project_id: str, external_requirement_id: str) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("get_requirement", detail)
        node_id = requirement_id(project_id, external_requirement_id)
        node = await asyncio.to_thread(self._graph_repository.get_node, node_id)
        return {
            "available": True,
            "requirement": node_to_dict(node) if node else None,
            "warnings": [] if node else ["Requirement was not found."],
        }

    async def trace_requirement(
        self, project_id: str, external_requirement_id: str, max_depth: int = 6
    ) -> dict[str, Any]:
        available, detail = await graph_available(self._graph_repository)
        if not available:
            return unavailable("trace_requirement", detail)
        node_id = requirement_id(project_id, external_requirement_id)
        result = await asyncio.to_thread(self._graph_repository.trace_flow, node_id, max_depth)
        from engineering_mcp.application.services._graph_helpers import path_result_to_dict

        return {"available": True, **path_result_to_dict(result)}

    async def extract_requirements(self, path: str) -> dict[str, Any]:
        document_path = resolve_allowed_path(path, self._allowed_roots, purpose="requirement document path")
        document = await asyncio.to_thread(self._reader.read, document_path)
        requirements = await asyncio.to_thread(self._extractor.extract, document)
        return {
            "document": document.path,
            "requirements": [
                {
                    "requirement_id": requirement.requirement_id,
                    "title": requirement.title,
                    "document_name": requirement.document_name,
                    "page_number": requirement.page_number,
                    "acceptance_criteria": [
                        {"ordinal": criterion.ordinal, "text": criterion.text, "confidence": criterion.confidence}
                        for criterion in requirement.acceptance_criteria
                    ],
                    "confidence": requirement.confidence,
                }
                for requirement in requirements
            ],
            "warnings": [],
        }

    async def index_requirements(self, project_id: str, path: str) -> dict[str, Any]:
        document_path = resolve_allowed_path(path, self._allowed_roots, purpose="requirement document path")
        document = await asyncio.to_thread(self._reader.read, document_path)
        requirements = await asyncio.to_thread(self._extractor.extract, document)
        nodes: list[KnowledgeNode] = []
        relationships: list[KnowledgeRelationship] = []
        for requirement in requirements:
            req_node_id = requirement_id(project_id, requirement.requirement_id)
            evidence = Evidence(source_file=document.path, source_line=None, extractor="requirement-extractor-v1")
            nodes.append(
                KnowledgeNode(
                    id=req_node_id,
                    labels=("Requirement", "Symbol"),
                    properties={
                        "projectId": project_id,
                        "requirementId": requirement.requirement_id,
                        "title": requirement.title,
                        "documentName": requirement.document_name,
                        "confidence": requirement.confidence,
                    },
                    evidence=evidence,
                )
            )
            for criterion in requirement.acceptance_criteria:
                criterion_id = acceptance_criterion_id(project_id, requirement.requirement_id, criterion.ordinal)
                nodes.append(
                    KnowledgeNode(
                        id=criterion_id,
                        labels=("AcceptanceCriterion", "Symbol"),
                        properties={
                            "projectId": project_id,
                            "text": criterion.text,
                            "ordinal": criterion.ordinal,
                            "confidence": criterion.confidence,
                        },
                        evidence=evidence,
                    )
                )
                relationships.append(KnowledgeRelationship(req_node_id, criterion_id, "CONTAINS", evidence=evidence))
        await asyncio.to_thread(self._graph_repository.save_nodes, nodes)
        await asyncio.to_thread(self._graph_repository.save_relationships, relationships)
        return {
            "indexed": len(requirements),
            "nodes": [node_to_dict(node) for node in nodes],
            "warnings": [],
        }
