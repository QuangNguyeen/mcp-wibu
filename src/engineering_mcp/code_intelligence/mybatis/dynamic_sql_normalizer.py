"""Normalize MyBatis dynamic SQL without expanding every branch."""

from __future__ import annotations

import re

from lxml import etree

DYNAMIC_TAGS = {"if", "where", "set", "choose", "when", "otherwise", "foreach", "trim", "bind", "include"}


class MyBatisDynamicSqlNormalizer:
    def normalize(self, element: etree._Element) -> tuple[str, bool, tuple[str, ...]]:
        tags: list[str] = []
        text = self._collect(element, tags)
        text = re.sub(r"\s+", " ", text).strip()
        return text, bool(tags), tuple(dict.fromkeys(tags))

    def _collect(self, element: etree._Element, tags: list[str]) -> str:
        parts: list[str] = []
        if element.text:
            parts.append(element.text)
        for child in element:
            tag = etree.QName(child).localname
            if tag in DYNAMIC_TAGS:
                tags.append(tag)
            if tag == "bind":
                continue
            if tag == "foreach":
                parts.append("(")
                parts.append(self._collect(child, tags))
                parts.append(")")
            elif tag in {"where", "trim"}:
                parts.append(" WHERE ")
                parts.append(self._collect(child, tags))
            elif tag == "set":
                parts.append(" SET ")
                parts.append(self._collect(child, tags))
            else:
                parts.append(self._collect(child, tags))
            if child.tail:
                parts.append(child.tail)
        return " ".join(part for part in parts if part)
