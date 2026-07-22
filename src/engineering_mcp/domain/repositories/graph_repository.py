"""Graph repository protocols."""

from __future__ import annotations

from typing import Protocol

from engineering_mcp.domain.models.responses import GraphConnectivityStatus
from engineering_mcp.knowledge.repositories import KnowledgeGraphRepository


class GraphHealthRepository(KnowledgeGraphRepository, Protocol):
    def verify_connectivity(self) -> GraphConnectivityStatus:
        """Return graph storage connectivity without raising implementation-specific exceptions."""

    def close(self) -> None:
        """Release graph storage resources."""
