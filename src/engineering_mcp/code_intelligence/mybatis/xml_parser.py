"""MyBatis XML parser."""

from __future__ import annotations

from pathlib import Path

from lxml import etree

from engineering_mcp.code_intelligence.mybatis.dynamic_sql_normalizer import (
    MyBatisDynamicSqlNormalizer,
)
from engineering_mcp.code_intelligence.mybatis.include_resolver import MyBatisIncludeResolver
from engineering_mcp.code_intelligence.mybatis.models import (
    MyBatisMapper,
    MyBatisSqlFragment,
    MyBatisStatement,
)
from engineering_mcp.domain.errors import MyBatisParseError


STATEMENT_TAGS = {"select", "insert", "update", "delete"}


class MyBatisXmlParser:
    def __init__(
        self,
        include_resolver: MyBatisIncludeResolver | None = None,
        normalizer: MyBatisDynamicSqlNormalizer | None = None,
    ) -> None:
        self._include_resolver = include_resolver or MyBatisIncludeResolver()
        self._normalizer = normalizer or MyBatisDynamicSqlNormalizer()

    def parse_file(self, path: Path, repository_root: Path | None = None) -> MyBatisMapper:
        parser = etree.XMLParser(remove_blank_text=False, recover=True)
        try:
            tree = etree.parse(str(path), parser)
        except etree.XMLSyntaxError as exc:
            raise MyBatisParseError(f"Failed to parse MyBatis XML {path}: {exc}") from exc
        root = tree.getroot()
        namespace = root.get("namespace")
        if not namespace:
            raise MyBatisParseError(f"MyBatis mapper has no namespace: {path}")
        resolved_root, warnings = self._include_resolver.resolve(root)
        source_file = _relative(path, repository_root)
        fragments = tuple(
            MyBatisSqlFragment(
                id=str(node.get("id")),
                sql=" ".join(node.itertext()).strip(),
                source_file=source_file,
                source_line=node.sourceline,
            )
            for node in root.findall("sql")
            if node.get("id")
        )
        statements: list[MyBatisStatement] = []
        for node in resolved_root:
            tag = etree.QName(node).localname
            if tag not in STATEMENT_TAGS:
                continue
            statement_id = node.get("id")
            if not statement_id:
                warnings.append(f"MyBatis <{tag}> without id in {source_file}.")
                continue
            normalized_sql, dynamic, dynamic_tags = self._normalizer.normalize(node)
            raw_sql = " ".join(node.itertext()).strip()
            statements.append(
                MyBatisStatement(
                    namespace=namespace,
                    statement_id=statement_id,
                    statement_type=tag.upper(),
                    raw_sql=raw_sql,
                    normalized_sql=normalized_sql,
                    source_file=source_file,
                    start_line=node.sourceline,
                    end_line=node.sourceline,
                    parameter_type=node.get("parameterType"),
                    result_type=node.get("resultType"),
                    result_map=node.get("resultMap"),
                    dynamic=dynamic,
                    dynamic_tags=dynamic_tags,
                    parse_status="PARTIAL" if dynamic else "EXACT",
                    warnings=tuple(warnings),
                )
            )
        return MyBatisMapper(
            namespace=namespace,
            source_file=source_file,
            statements=tuple(statements),
            fragments=fragments,
            warnings=tuple(warnings),
        )


def _relative(path: Path, root: Path | None) -> str:
    if root is None:
        return path.as_posix()
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()
