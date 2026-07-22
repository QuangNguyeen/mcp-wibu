"""Read-only Tibero JDBC connector."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol

from engineering_mcp.config import Settings
from engineering_mcp.domain.errors import DatabaseConnectionError


class DatabaseConnector(Protocol):
    def connect(self) -> Any:
        ...


@dataclass(slots=True)
class TiberoJdbcConnector:
    settings: Settings

    def connect(self) -> Any:
        missing = [
            name
            for name, value in {
                "TIBERO_HOST": self.settings.tibero_host,
                "TIBERO_SID": self.settings.tibero_sid,
                "TIBERO_USERNAME": self.settings.tibero_username,
                "TIBERO_JDBC_JAR": self.settings.tibero_jdbc_jar,
            }.items()
            if not value
        ]
        if missing:
            raise DatabaseConnectionError(f"Tibero configuration is incomplete: {', '.join(missing)}")
        try:
            import jaydebeapi
        except ImportError as exc:
            raise DatabaseConnectionError("JayDeBeApi is not installed.") from exc

        url = (
            f"jdbc:tibero:thin:@{self.settings.tibero_host}:"
            f"{self.settings.tibero_port}:{self.settings.tibero_sid}"
        )
        password = self.settings.tibero_password.get_secret_value()
        try:
            connection = jaydebeapi.connect(
                "com.tmax.tibero.jdbc.TbDriver",
                url,
                [self.settings.tibero_username, password],
                self.settings.tibero_jdbc_jar,
            )
            try:
                _enable_jdbc_read_only(connection)
            except Exception:
                try:
                    connection.close()
                finally:
                    raise
            return connection
        except DatabaseConnectionError:
            raise
        except Exception as exc:
            raise DatabaseConnectionError(f"Tibero connection failed: {exc.__class__.__name__}") from exc


def _enable_jdbc_read_only(connection: Any) -> None:
    jconn = getattr(connection, "jconn", None)
    if jconn is None:
        raise DatabaseConnectionError("JDBC connection does not expose read-only controls.")
    try:
        jconn.setReadOnly(True)
    except Exception as exc:
        raise DatabaseConnectionError(
            f"Failed to enable JDBC read-only mode: {exc.__class__.__name__}"
        ) from exc
    try:
        is_read_only = getattr(jconn, "isReadOnly", None)
        if callable(is_read_only) and not bool(is_read_only()):
            raise DatabaseConnectionError("JDBC connection did not enter read-only mode.")
    except DatabaseConnectionError:
        raise
    except Exception as exc:
        raise DatabaseConnectionError(
            f"Failed to verify JDBC read-only mode: {exc.__class__.__name__}"
        ) from exc
