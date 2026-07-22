"""Tibero SQL normalization helpers."""

from __future__ import annotations

import re


def normalize_tibero_sql(sql: str) -> str:
    normalized = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    normalized = re.sub(r"--[^\n\r]*", " ", normalized)
    normalized = normalized.replace("#{", ":mybatis_{").replace("${", ":mybatis_${")
    return re.sub(r"\s+", " ", normalized).strip()


def normalize_identifier(identifier: str) -> str:
    cleaned = identifier.strip().strip('"')
    return cleaned.upper()
