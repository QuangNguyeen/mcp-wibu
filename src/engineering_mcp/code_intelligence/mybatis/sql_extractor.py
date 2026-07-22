"""Extract SQL statements from MyBatis mapper files."""

from __future__ import annotations

from pathlib import Path

from engineering_mcp.code_intelligence.mybatis.models import MyBatisStatement
from engineering_mcp.code_intelligence.mybatis.xml_parser import MyBatisXmlParser


class MyBatisSqlExtractor:
    def __init__(self, parser: MyBatisXmlParser | None = None) -> None:
        self._parser = parser or MyBatisXmlParser()

    def extract(self, repository_root: Path) -> list[MyBatisStatement]:
        statements: list[MyBatisStatement] = []
        for path in repository_root.rglob("*.xml"):
            if ".git" in path.parts or "target" in path.parts:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "<mapper" not in text:
                continue
            mapper = self._parser.parse_file(path, repository_root)
            statements.extend(mapper.statements)
        return statements
