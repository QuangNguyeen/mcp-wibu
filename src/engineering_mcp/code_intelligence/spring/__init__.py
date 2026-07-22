"""Spring MVC annotation / endpoint / injection analysis. Implemented in Phase 3."""
"""Spring MVC code intelligence exports."""

from engineering_mcp.code_intelligence.spring.dependency_resolver import SpringDependencyResolver
from engineering_mcp.code_intelligence.spring.endpoint_extractor import SpringEndpointExtractor

__all__ = ["SpringDependencyResolver", "SpringEndpointExtractor"]
