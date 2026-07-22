"""Conservative pure-Python SQL tokenizer."""

from __future__ import annotations

import re

from engineering_mcp.database_intelligence.sql.tokens import KEYWORDS, Token, TokenType


class SqlTokenizer:
    def tokenize(self, sql: str) -> list[Token]:
        sql = _remove_comments(sql)
        tokens: list[Token] = []
        i = 0
        while i < len(sql):
            ch = sql[i]
            if ch.isspace():
                i += 1
                continue
            if ch == ",":
                tokens.append(Token(TokenType.COMMA, ch, i))
                i += 1
                continue
            if ch == ".":
                tokens.append(Token(TokenType.DOT, ch, i))
                i += 1
                continue
            if ch == "(":
                tokens.append(Token(TokenType.OPEN_PAREN, ch, i))
                i += 1
                continue
            if ch == ")":
                tokens.append(Token(TokenType.CLOSE_PAREN, ch, i))
                i += 1
                continue
            if ch in {"'", '"'}:
                token, i = self._quoted(sql, i)
                tokens.append(token)
                continue
            if ch == "#" and i + 1 < len(sql) and sql[i + 1] == "{":
                value, i = self._braced(sql, i)
                tokens.append(Token(TokenType.BIND_PARAMETER, value, i))
                continue
            if ch == "$" and i + 1 < len(sql) and sql[i + 1] == "{":
                value, i = self._braced(sql, i)
                tokens.append(Token(TokenType.BIND_PARAMETER, value, i))
                continue
            if ch == ":":
                start = i
                i += 1
                while i < len(sql) and (sql[i].isalnum() or sql[i] in {"_", "$"}):
                    i += 1
                tokens.append(Token(TokenType.BIND_PARAMETER, sql[start:i], start))
                continue
            if ch.isdigit():
                start = i
                i += 1
                while i < len(sql) and (sql[i].isdigit() or sql[i] == "."):
                    i += 1
                tokens.append(Token(TokenType.NUMBER, sql[start:i], start))
                continue
            if ch.isalpha() or ch in {"_", "$"}:
                start = i
                i += 1
                while i < len(sql) and (sql[i].isalnum() or sql[i] in {"_", "$", "#"}):
                    i += 1
                value = sql[start:i]
                token_type = TokenType.KEYWORD if value.upper() in KEYWORDS else TokenType.IDENTIFIER
                tokens.append(Token(token_type, value, start))
                continue
            tokens.append(Token(TokenType.OPERATOR, ch, i))
            i += 1
        return tokens

    def _quoted(self, sql: str, start: int) -> tuple[Token, int]:
        quote = sql[start]
        i = start + 1
        value = [quote]
        while i < len(sql):
            ch = sql[i]
            value.append(ch)
            i += 1
            if ch == quote:
                if i < len(sql) and sql[i] == quote:
                    value.append(sql[i])
                    i += 1
                    continue
                break
        token_type = TokenType.STRING if quote == "'" else TokenType.QUOTED_IDENTIFIER
        return Token(token_type, "".join(value), start), i

    def _braced(self, sql: str, start: int) -> tuple[str, int]:
        i = start + 2
        depth = 1
        while i < len(sql) and depth:
            if sql[i] == "{":
                depth += 1
            elif sql[i] == "}":
                depth -= 1
            i += 1
        return sql[start:i], i


def _remove_comments(sql: str) -> str:
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    return re.sub(r"--[^\n\r]*", " ", sql)
