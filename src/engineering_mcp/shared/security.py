"""Security helpers shared by infrastructure and application services."""

from __future__ import annotations

import re
from pathlib import Path

from engineering_mcp.domain.errors import RepositoryPathNotAllowedError

_SECRET_PATTERNS = [
    re.compile(r"(?i)(password|passwd|pwd|secret|token)=([^;\s]+)"),
    re.compile(r"(?i)(password|passwd|pwd|secret|token)['\"]?\s*:\s*['\"]([^'\"]+)"),
]


def mask_secret(value: str | None) -> str | None:
    """Mask a secret string for safe display."""

    if value is None:
        return None
    if not value:
        return ""
    return "********"


def sanitize_error_message(message: str) -> str:
    """Remove common secret-looking values from exception text."""

    sanitized = message
    for pattern in _SECRET_PATTERNS:
        sanitized = pattern.sub(lambda match: f"{match.group(1)}=********", sanitized)
    return sanitized


def resolve_allowed_path(
    path: str | Path,
    allowed_roots: tuple[Path, ...],
    *,
    purpose: str = "path",
    must_exist: bool = True,
) -> Path:
    """Resolve a user-supplied path and require it to live under an allow-listed root."""

    resolved_path = Path(path).expanduser().resolve()
    roots = allowed_roots or (Path.cwd().resolve(),)
    resolved_roots = tuple(root.expanduser().resolve() for root in roots)
    if not any(_is_relative_to(resolved_path, root) for root in resolved_roots):
        raise RepositoryPathNotAllowedError(
            f"{purpose} is outside the configured allow-list."
        )
    if must_exist and not resolved_path.exists():
        raise FileNotFoundError(f"{purpose} does not exist.")
    return resolved_path


def _is_relative_to(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False
