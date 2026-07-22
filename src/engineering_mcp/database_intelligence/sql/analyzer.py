"""Conservative SQL statement analyzer."""

from __future__ import annotations

from engineering_mcp.database_intelligence.sql.models import SqlAnalysisResult
from engineering_mcp.database_intelligence.sql.tokenizer import SqlTokenizer
from engineering_mcp.database_intelligence.sql.tokens import Token, TokenType
from engineering_mcp.shared.constants import SqlParseStatus


class SqlAnalyzer:
    def __init__(self, tokenizer: SqlTokenizer | None = None) -> None:
        self._tokenizer = tokenizer or SqlTokenizer()

    def analyze(self, sql: str) -> SqlAnalysisResult:
        tokens = self._tokenizer.tokenize(sql)
        first = _first_keyword(tokens)
        if first is None:
            return SqlAnalysisResult(
                statement_type="UNKNOWN",
                parse_status=SqlParseStatus.FAILED.value,
                confidence=0.0,
                warnings=("No SQL statement keyword found.",),
                raw_sql=sql,
            )
        if first == "SELECT" or first == "WITH":
            return _analyze_select(tokens, sql)
        if first == "UPDATE":
            return _analyze_update(tokens, sql)
        if first == "INSERT":
            return _analyze_insert(tokens, sql)
        if first == "DELETE":
            return _analyze_delete(tokens, sql)
        if first == "MERGE":
            return _analyze_merge(tokens, sql)
        return SqlAnalysisResult(
            statement_type=first,
            parse_status=SqlParseStatus.PARTIAL.value,
            confidence=0.3,
            warnings=(f"Unsupported SQL statement type {first}.",),
            raw_sql=sql,
        )


def _first_keyword(tokens: list[Token]) -> str | None:
    for token in tokens:
        if token.type == TokenType.KEYWORD:
            return token.upper
    return None


def _analyze_select(tokens: list[Token], sql: str) -> SqlAnalysisResult:
    aliases = _extract_tables_after_keywords(tokens, {"FROM", "JOIN"})
    columns = _extract_columns(tokens, aliases)
    return SqlAnalysisResult(
        statement_type="SELECT",
        tables_read=tuple(dict.fromkeys(aliases.values())),
        columns_read=tuple(dict.fromkeys(columns)),
        aliases=aliases,
        parse_status=SqlParseStatus.EXACT.value,
        confidence=0.85,
        raw_sql=sql,
    )


def _analyze_update(tokens: list[Token], sql: str) -> SqlAnalysisResult:
    target = _identifier_after(tokens, "UPDATE")
    aliases = {target: target} if target else {}
    set_index = _keyword_index(tokens, "SET")
    where_index = _keyword_index(tokens, "WHERE")
    written: list[str] = []
    read: list[str] = []
    if target and set_index is not None:
        end = where_index if where_index is not None else len(tokens)
        for i in range(set_index + 1, end):
            if tokens[i].type in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER}:
                next_token = tokens[i + 1] if i + 1 < end else None
                if next_token and next_token.value == "=":
                    written.append(_qualify(target, _clean_identifier(tokens[i].value)))
    if target and where_index is not None:
        read.extend(_extract_identifier_columns(tokens[where_index + 1 :], target))
    return SqlAnalysisResult(
        statement_type="UPDATE",
        tables_written=tuple([target] if target else []),
        columns_read=tuple(dict.fromkeys(read)),
        columns_written=tuple(dict.fromkeys(written)),
        aliases=aliases,
        parse_status=SqlParseStatus.EXACT.value if target else SqlParseStatus.PARTIAL.value,
        confidence=1.0 if target else 0.5,
        raw_sql=sql,
    )


def _analyze_insert(tokens: list[Token], sql: str) -> SqlAnalysisResult:
    target = _identifier_after(tokens, "INTO")
    written_columns: list[str] = []
    if target:
        into_index = _keyword_index(tokens, "INTO")
        if into_index is not None:
            paren_index = _next_type(tokens, TokenType.OPEN_PAREN, into_index)
            close_index = _matching_paren(tokens, paren_index) if paren_index is not None else None
            if paren_index is not None and close_index is not None:
                for token in tokens[paren_index + 1 : close_index]:
                    if token.type in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER}:
                        written_columns.append(_qualify(target, _clean_identifier(token.value)))
    read_tables: tuple[str, ...] = ()
    if any(token.upper == "SELECT" for token in tokens):
        select_result = _analyze_select(tokens, sql)
        read_tables = select_result.tables_read
    return SqlAnalysisResult(
        statement_type="INSERT",
        tables_written=tuple([target] if target else []),
        tables_read=read_tables,
        columns_written=tuple(dict.fromkeys(written_columns)),
        parse_status=SqlParseStatus.EXACT.value if target else SqlParseStatus.PARTIAL.value,
        confidence=0.9 if target else 0.5,
        raw_sql=sql,
    )


def _analyze_delete(tokens: list[Token], sql: str) -> SqlAnalysisResult:
    target = _identifier_after(tokens, "FROM")
    where_index = _keyword_index(tokens, "WHERE")
    read = _extract_identifier_columns(tokens[where_index + 1 :], target) if target and where_index else []
    return SqlAnalysisResult(
        statement_type="DELETE",
        tables_written=tuple([target] if target else []),
        columns_read=tuple(dict.fromkeys(read)),
        parse_status=SqlParseStatus.EXACT.value if target else SqlParseStatus.PARTIAL.value,
        confidence=0.9 if target else 0.5,
        raw_sql=sql,
    )


def _analyze_merge(tokens: list[Token], sql: str) -> SqlAnalysisResult:
    target = _identifier_after(tokens, "INTO")
    aliases = _extract_tables_after_keywords(tokens, {"USING"})
    return SqlAnalysisResult(
        statement_type="MERGE",
        tables_written=tuple([target] if target else []),
        tables_read=tuple(dict.fromkeys(aliases.values())),
        aliases=aliases,
        parse_status=SqlParseStatus.PARTIAL.value,
        confidence=0.65,
        warnings=("MERGE support is conservative and may not include all column lineage.",),
        raw_sql=sql,
    )


def _identifier_after(tokens: list[Token], keyword: str) -> str | None:
    index = _keyword_index(tokens, keyword)
    if index is None:
        return None
    name, _ = _read_dotted_identifier(tokens, index + 1)
    return name


def _keyword_index(tokens: list[Token], keyword: str) -> int | None:
    for index, token in enumerate(tokens):
        if token.upper == keyword:
            return index
    return None


def _next_type(tokens: list[Token], token_type: TokenType, start: int) -> int | None:
    for index in range(start, len(tokens)):
        if tokens[index].type == token_type:
            return index
    return None


def _matching_paren(tokens: list[Token], start: int | None) -> int | None:
    if start is None:
        return None
    depth = 0
    for index in range(start, len(tokens)):
        if tokens[index].type == TokenType.OPEN_PAREN:
            depth += 1
        elif tokens[index].type == TokenType.CLOSE_PAREN:
            depth -= 1
            if depth == 0:
                return index
    return None


def _extract_tables_after_keywords(tokens: list[Token], keywords: set[str]) -> dict[str, str]:
    aliases: dict[str, str] = {}
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token.upper in keywords:
            table, next_index = _read_dotted_identifier(tokens, index + 1)
            if table:
                alias = table
                if next_index < len(tokens):
                    candidate = tokens[next_index]
                    if candidate.upper == "AS" and next_index + 1 < len(tokens):
                        candidate = tokens[next_index + 1]
                    if candidate.type == TokenType.IDENTIFIER:
                        alias = candidate.value
                aliases[_clean_identifier(alias)] = _clean_identifier(table)
            index = max(next_index, index + 1)
        else:
            index += 1
    return aliases


def _read_dotted_identifier(tokens: list[Token], start: int) -> tuple[str | None, int]:
    parts: list[str] = []
    index = start
    while index < len(tokens):
        token = tokens[index]
        if token.type in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER}:
            parts.append(_clean_identifier(token.value))
            index += 1
            if index < len(tokens) and tokens[index].type == TokenType.DOT:
                index += 1
                continue
            break
        if token.type in {TokenType.OPEN_PAREN, TokenType.COMMA}:
            index += 1
            continue
        break
    return (".".join(parts) if parts else None), index


def _extract_columns(tokens: list[Token], aliases: dict[str, str]) -> list[str]:
    columns: list[str] = []
    for index, token in enumerate(tokens[:-2]):
        if token.type not in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER}:
            continue
        if tokens[index + 1].type != TokenType.DOT:
            continue
        column = tokens[index + 2]
        if column.type not in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER}:
            continue
        alias = _clean_identifier(token.value)
        table = aliases.get(alias, alias)
        columns.append(_qualify(table, _clean_identifier(column.value)))
    return columns


def _extract_identifier_columns(tokens: list[Token], table: str) -> list[str]:
    columns: list[str] = []
    for token in tokens:
        if token.type in {TokenType.IDENTIFIER, TokenType.QUOTED_IDENTIFIER} and token.upper not in {
            "AND",
            "OR",
            "IS",
            "NULL",
            "LIKE",
            "IN",
            "BETWEEN",
            "SYSDATE",
        }:
            columns.append(_qualify(table, _clean_identifier(token.value)))
    return columns


def _clean_identifier(value: str) -> str:
    return value.strip('"').upper()


def _qualify(table: str, column: str) -> str:
    return f"{_clean_identifier(table)}.{_clean_identifier(column)}"
