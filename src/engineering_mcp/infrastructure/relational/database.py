"""SQLAlchemy engine and schema initialization."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url

from engineering_mcp.infrastructure.relational.base import Base
import engineering_mcp.infrastructure.relational.models as _models  # noqa: F401

_PROJECT_ROOT = Path(__file__).resolve().parents[4]


def _normalize_sqlite_database_url(database_url: str) -> str:
    url = make_url(database_url)
    if url.get_backend_name() != "sqlite":
        return database_url

    database_path = url.database
    if not database_path or database_path == ":memory:":
        return database_url

    resolved_path = Path(database_path).expanduser()
    if not resolved_path.is_absolute():
        resolved_path = (_PROJECT_ROOT / resolved_path).resolve()
    resolved_path.parent.mkdir(parents=True, exist_ok=True)
    return str(url.set(database=str(resolved_path)))


def create_sqlalchemy_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine for the configured metadata database."""

    normalized_url = _normalize_sqlite_database_url(database_url)
    connect_args = {"check_same_thread": False} if normalized_url.startswith("sqlite") else {}
    return create_engine(normalized_url, connect_args=connect_args, future=True)


def initialize_database(engine: Engine) -> None:
    """Create relational metadata tables if they do not already exist."""

    Base.metadata.create_all(engine)
