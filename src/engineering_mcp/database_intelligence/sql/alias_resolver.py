"""Small alias resolver helper."""

from __future__ import annotations


def resolve_alias(alias: str, aliases: dict[str, str]) -> str:
    return aliases.get(alias.upper(), alias.upper())
