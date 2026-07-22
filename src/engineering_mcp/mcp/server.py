"""FastMCP server construction."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from engineering_mcp.application.services.code_flow_service import CodeFlowService
from engineering_mcp.application.services.database_service import DatabaseService
from engineering_mcp.application.services.impact_analysis_service import ImpactAnalysisService
from engineering_mcp.application.services.project_knowledge_service import ProjectKnowledgeService
from engineering_mcp.application.services.project_status_service import ProjectStatusService
from engineering_mcp.application.services.requirement_service import RequirementService
from engineering_mcp.application.services.markdown_summary_service import SemanticMarkdownSummaryService
from engineering_mcp.application.services.server_info_service import ServerInfoService
from engineering_mcp.application.services.symbol_service import SymbolService
from engineering_mcp.application.services.task_change_summary_service import TaskChangeSummaryService
from engineering_mcp.mcp.tools.database_tools import register_database_tools
from engineering_mcp.mcp.tools.flow_tools import register_flow_tools
from engineering_mcp.mcp.tools.project_tools import register_project_tools
from engineering_mcp.mcp.tools.project_knowledge_tools import register_project_knowledge_tools
from engineering_mcp.mcp.tools.requirement_tools import register_requirement_tools
from engineering_mcp.mcp.tools.report_tools import register_report_tools
from engineering_mcp.mcp.tools.server_tools import register_server_tools
from engineering_mcp.mcp.tools.symbol_tools import register_symbol_tools
from engineering_mcp.mcp.tools.git_tools import register_git_tools
from engineering_mcp.mcp.resources import get_resource_templates as resource_templates


def create_mcp_server(
    *,
    server_info_service: ServerInfoService,
    project_status_service: ProjectStatusService,
    project_knowledge_service: ProjectKnowledgeService | None = None,
    symbol_service: SymbolService | None = None,
    code_flow_service: CodeFlowService | None = None,
    database_service: DatabaseService | None = None,
    requirement_service: RequirementService | None = None,
    impact_analysis_service: ImpactAnalysisService | None = None,
    task_change_summary_service: TaskChangeSummaryService | None = None,
    markdown_summary_service: SemanticMarkdownSummaryService | None = None,
) -> FastMCP:
    """Create and configure the FastMCP server."""

    mcp = FastMCP("Engineering Intelligence MCP")

    @mcp.tool()
    async def get_resource_templates() -> dict[str, str]:
        """Return stable MCP resource URI templates."""

        return resource_templates()

    register_server_tools(mcp, server_info_service)
    register_project_tools(mcp, project_status_service)
    if project_knowledge_service is not None:
        register_project_knowledge_tools(mcp, project_knowledge_service)
    if symbol_service is not None:
        register_symbol_tools(mcp, symbol_service)
    if code_flow_service is not None and impact_analysis_service is not None:
        register_flow_tools(mcp, code_flow_service, impact_analysis_service)
    if database_service is not None:
        register_database_tools(mcp, database_service)
    if requirement_service is not None:
        register_requirement_tools(mcp, requirement_service)
    if task_change_summary_service is not None:
        register_git_tools(mcp, task_change_summary_service)
    if markdown_summary_service is not None:
        register_report_tools(mcp, markdown_summary_service)
    return mcp
