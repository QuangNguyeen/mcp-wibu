"""Stable MCP resource URI templates."""

from __future__ import annotations

RESOURCE_TEMPLATES = {
    "project": "engineering://projects/{project_id}",
    "knowledge_schema": "engineering://knowledge/schema",
    "project_knowledge_map": "engineering://projects/{project_id}/knowledge-map",
    "project_graph_export": "engineering://projects/{project_id}/graph-export",
    "symbol": "code://{project_id}/symbols/{symbol_id}",
    "source_file": "code://{project_id}/files/{file_path}",
    "endpoint": "flow://{project_id}/endpoints/{http_method}/{path}",
    "database_table": "database://{project_id}/{schema}/{table}",
    "requirement": "requirement://{project_id}/{requirement_id}",
    "git_commit": "git://{project_id}/commits/{commit_sha}",
    "task": "task://{project_id}/{task_id}",
}


def get_resource_templates() -> dict[str, str]:
    return dict(RESOURCE_TEMPLATES)
