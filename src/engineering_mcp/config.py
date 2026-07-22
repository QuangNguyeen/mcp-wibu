"""Runtime configuration for the Engineering Intelligence MCP server."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and optional .env files."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    log_level: str = "INFO"

    sqlalchemy_database_url: str = "sqlite:///data/engineering_intelligence.db"
    graph_backend: str = "sqlite"

    tibero_host: str | None = None
    tibero_port: int = 8629
    tibero_sid: str | None = None
    tibero_username: str | None = None
    tibero_password: SecretStr = Field(default_factory=lambda: SecretStr(""))
    tibero_jdbc_jar: str | None = None

    java_command: str = "java"
    javac_command: str = "javac"
    java_analyzer_classpath: str = "tools/java-ast-indexer/build"

    repository_allowed_roots: str = "."
    mcp_transport: str = "stdio"

    @property
    def allowed_repository_roots(self) -> tuple[Path, ...]:
        """Return normalized repository allow-list paths from a comma-separated setting."""

        if not self.repository_allowed_roots.strip():
            return ()
        return tuple(
            Path(value.strip()).expanduser().resolve()
            for value in self.repository_allowed_roots.split(",")
            if value.strip()
        )


def get_settings() -> Settings:
    """Create a Settings instance.

    This function exists to keep settings construction explicit and easy to replace in tests.
    """

    return Settings()
