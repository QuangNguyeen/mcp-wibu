"""Pydantic response models returned by application services and MCP tools."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class StorageStatus(BaseModel):
    backend: Literal["sqlite", "sqlite_graph"]
    configured: bool
    available: bool
    detail: str | None = None


class GraphConnectivityStatus(BaseModel):
    configured: bool
    available: bool
    uri: str | None = None
    database: str | None = None
    checked_at: datetime
    detail: str | None = None


class ServerInfoResponse(BaseModel):
    name: str = "Engineering Intelligence MCP"
    version: str
    environment: str
    transport: str
    capabilities: list[str]
    storage: list[StorageStatus]
    graph: GraphConnectivityStatus
    warnings: list[str] = Field(default_factory=list)


class IndexRunStatusResponse(BaseModel):
    id: int
    status: str
    repository_id: str | None = None
    commit_hash: str | None = None
    branch_name: str | None = None
    indexer_version: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    files_scanned: int
    symbols_found: int
    error_message: str | None = None


class ProjectIndexStatusResponse(BaseModel):
    project_id: str
    project_exists: bool
    status: str
    latest_index_run: IndexRunStatusResponse | None = None
    warnings: list[str] = Field(default_factory=list)
