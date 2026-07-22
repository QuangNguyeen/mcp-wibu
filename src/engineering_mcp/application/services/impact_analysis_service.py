"""Application service for graph-backed impact analysis."""

from __future__ import annotations

from typing import Any

from engineering_mcp.application.services.code_flow_service import CodeFlowService
from engineering_mcp.domain.repositories.graph_repository import GraphHealthRepository


class ImpactAnalysisService:
    def __init__(self, graph_repository: GraphHealthRepository) -> None:
        self._flow_service = CodeFlowService(graph_repository)

    async def analyze_change_impact(self, start_node_id: str, max_depth: int = 6) -> dict[str, Any]:
        flow = await self._flow_service.trace_code_flow(start_node_id, max_depth=max_depth)
        if not flow.get("available"):
            return flow
        impacted = []
        for path in flow.get("paths", []):
            for node in path.get("nodes", []):
                labels = set(node.get("labels", []))
                category = "POSSIBLE"
                if {"Endpoint", "Method", "SqlStatement", "Table", "Column"} & labels:
                    category = "LIKELY"
                impacted.append({"node": node, "impact": category, "evidence": "Graph traversal path"})
        return {
            "available": True,
            "start_node_id": start_node_id,
            "impact": impacted,
            "warnings": ["Transitive dependencies are not all definitely affected."],
        }

    async def suggest_affected_tests(self, start_node_id: str, max_depth: int = 8) -> dict[str, Any]:
        impact = await self.analyze_change_impact(start_node_id, max_depth=max_depth)
        if not impact.get("available"):
            return impact
        tests = [
            item
            for item in impact.get("impact", [])
            if "TestCase" in item.get("node", {}).get("labels", [])
            or "Test" in item.get("node", {}).get("labels", [])
        ]
        return {
            "available": True,
            "start_node_id": start_node_id,
            "tests": tests,
            "warnings": impact.get("warnings", []),
        }
