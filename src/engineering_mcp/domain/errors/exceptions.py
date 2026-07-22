"""Structured application exceptions.

Phase 1 defines the error vocabulary used by later phases while keeping messages
safe for MCP responses.
"""

from __future__ import annotations


class EngineeringMCPError(Exception):
    """Base class for expected application errors."""

    public_message = "An application error occurred."

    def __init__(self, message: str | None = None) -> None:
        super().__init__(message or self.public_message)


class ProjectNotFoundError(EngineeringMCPError):
    public_message = "Project was not found."


class RepositoryNotFoundError(EngineeringMCPError):
    public_message = "Repository was not found."


class RepositoryPathNotAllowedError(EngineeringMCPError):
    public_message = "Repository path is outside the configured allow-list."


class IndexNotFoundError(EngineeringMCPError):
    public_message = "Index metadata was not found."


class IndexRunFailedError(EngineeringMCPError):
    public_message = "Index run failed."


class SymbolNotFoundError(EngineeringMCPError):
    public_message = "Symbol was not found."


class AmbiguousSymbolError(EngineeringMCPError):
    public_message = "Symbol lookup matched multiple candidates."


class JavaAnalyzerNotAvailableError(EngineeringMCPError):
    public_message = "Java analyzer is not available."


class JavaAnalysisError(EngineeringMCPError):
    public_message = "Java analysis failed."


class JavaAnalysisTimeoutError(JavaAnalysisError):
    public_message = "Java analysis timed out."


class MyBatisParseError(EngineeringMCPError):
    public_message = "MyBatis XML parsing failed."


class SqlTokenizeError(EngineeringMCPError):
    public_message = "SQL tokenization failed."


class SqlParseError(EngineeringMCPError):
    public_message = "SQL parsing failed."


class DatabaseConnectionError(EngineeringMCPError):
    public_message = "Database connection failed."


class DatabaseMetadataPermissionError(EngineeringMCPError):
    public_message = "Database metadata permissions are insufficient."


class DatabaseReadOnlyViolationError(EngineeringMCPError):
    public_message = "External database access must be read-only."


class GraphStorageConnectionError(EngineeringMCPError):
    public_message = "Graph storage connection failed."


class GraphStoragePersistenceError(EngineeringMCPError):
    public_message = "Graph storage persistence failed."


class RequirementParseError(EngineeringMCPError):
    public_message = "Requirement parsing failed."


class GitRepositoryError(EngineeringMCPError):
    public_message = "Git repository operation failed."


class TaskIdValidationError(EngineeringMCPError):
    public_message = "Task ID is invalid."


class TaskCommitNotFoundError(EngineeringMCPError):
    public_message = "No commits were found for the task."


class GitDiffError(EngineeringMCPError):
    public_message = "Git diff extraction failed."


class TraversalLimitExceededError(EngineeringMCPError):
    public_message = "Graph traversal limit was exceeded."
