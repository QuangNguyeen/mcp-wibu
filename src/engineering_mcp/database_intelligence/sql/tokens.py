"""SQL token definitions."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class TokenType(StrEnum):
    KEYWORD = "KEYWORD"
    IDENTIFIER = "IDENTIFIER"
    QUOTED_IDENTIFIER = "QUOTED_IDENTIFIER"
    STRING = "STRING"
    NUMBER = "NUMBER"
    OPERATOR = "OPERATOR"
    COMMA = "COMMA"
    DOT = "DOT"
    OPEN_PAREN = "OPEN_PAREN"
    CLOSE_PAREN = "CLOSE_PAREN"
    BIND_PARAMETER = "BIND_PARAMETER"


KEYWORDS = {
    "SELECT",
    "FROM",
    "WHERE",
    "JOIN",
    "INNER",
    "LEFT",
    "RIGHT",
    "FULL",
    "OUTER",
    "ON",
    "INSERT",
    "INTO",
    "VALUES",
    "UPDATE",
    "SET",
    "DELETE",
    "MERGE",
    "USING",
    "WHEN",
    "MATCHED",
    "THEN",
    "NOT",
    "AND",
    "OR",
    "GROUP",
    "ORDER",
    "BY",
    "HAVING",
    "WITH",
    "AS",
    "UNION",
    "ALL",
    "DISTINCT",
}


@dataclass(frozen=True, slots=True)
class Token:
    type: TokenType
    value: str
    position: int

    @property
    def upper(self) -> str:
        return self.value.upper()
