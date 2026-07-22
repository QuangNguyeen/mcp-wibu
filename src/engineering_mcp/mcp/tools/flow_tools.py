"""Flow and impact MCP tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.code_flow_service import CodeFlowService
from engineering_mcp.application.services.impact_analysis_service import ImpactAnalysisService


def register_flow_tools(
    mcp: FastMCP,
    flow_service: CodeFlowService,
    impact_service: ImpactAnalysisService,
) -> None:
    @mcp.tool()
    async def trace_code_flow(start_node_id: str, max_depth: int = 6) -> dict[str, Any]:
        """Trace outgoing graph relationships from a code, endpoint, SQL, or database node."""

        return await flow_service.trace_code_flow(start_node_id=start_node_id, max_depth=max_depth)

    @mcp.tool()
    async def explain_endpoint_flow(
        project_id: str,
        http_method: str,
        path: str,
        max_depth: int = 8,
    ) -> dict[str, Any]:
        """Trace an endpoint flow through code and data-access relationships."""

        return await flow_service.explain_endpoint_flow(project_id, http_method, path, max_depth)

    @mcp.tool()
    async def analyze_change_impact(start_node_id: str, max_depth: int = 6) -> dict[str, Any]:
        """Analyze likely transitive impact from a graph node."""

        return await impact_service.analyze_change_impact(start_node_id=start_node_id, max_depth=max_depth)

    @mcp.tool()
    async def trace_sql_to_code(sql_node_id: str, max_depth: int = 6) -> dict[str, Any]:
        """Trace graph relationships starting from an indexed SQL statement node."""

        return await flow_service.trace_code_flow(start_node_id=sql_node_id, max_depth=max_depth)

    @mcp.tool()
    async def suggest_affected_tests(start_node_id: str, max_depth: int = 8) -> dict[str, Any]:
        """Suggest test nodes reached by graph impact traversal."""

        return await impact_service.suggest_affected_tests(start_node_id=start_node_id, max_depth=max_depth)
