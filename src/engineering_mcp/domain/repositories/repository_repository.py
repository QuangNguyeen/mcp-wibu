"""Repository configuration repository protocol."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class RepositoryMetadata:
    id: str
    project_id: str
    name: str
    path: str
    default_branch: str | None = None


class RepositoryConfigurationRepository(Protocol):
    def get(self, repository_id: str) -> RepositoryMetadata | None:
        ...

    def get_for_project(self, project_id: str) -> list[RepositoryMetadata]:
        ...

    def save(self, repository: RepositoryMetadata) -> None:
        ...
