"""Deterministic requirement extraction heuristics."""

from __future__ import annotations

import re
from pathlib import Path

from engineering_mcp.requirement_intelligence.models import (
    AcceptanceCriterion,
    Requirement,
    RequirementDocument,
)


REQ_RE = re.compile(r"(?im)^\s*(REQ-[A-Z0-9_-]+|TASK-[A-Z0-9_-]+|BR-[A-Z0-9_-]+)\s*[:\-]?\s*(.*)$")
AC_RE = re.compile(r"(?im)^\s*(?:AC(?:[-_ ]?\d+)?|Acceptance Criteria?)\s*[:#-]\s*(.*)$")


class RequirementExtractor:
    def extract(self, document: RequirementDocument) -> list[Requirement]:
        matches = list(REQ_RE.finditer(document.text))
        if not matches:
            return []
        requirements: list[Requirement] = []
        for index, match in enumerate(matches):
            start = match.start()
            end = matches[index + 1].start() if index + 1 < len(matches) else len(document.text)
            block = document.text[start:end].strip()
            external_id = match.group(1).upper()
            title = match.group(2).strip() or external_id
            requirements.append(
                Requirement(
                    requirement_id=external_id,
                    title=title,
                    original_text=block,
                    document_name=Path(document.path).name,
                    page_number=_page_for_offset(document, start),
                    acceptance_criteria=_criteria(block),
                    confidence=0.85,
                )
            )
        return requirements


def _criteria(block: str) -> tuple[AcceptanceCriterion, ...]:
    values: list[AcceptanceCriterion] = []
    for ordinal, match in enumerate(AC_RE.finditer(block), start=1):
        text = match.group(1).strip()
        if text:
            values.append(AcceptanceCriterion(ordinal=ordinal, text=text))
    if not values:
        for ordinal, line in enumerate(
            [line.strip("-* \t") for line in block.splitlines() if line.strip().startswith(("-", "*"))],
            start=1,
        ):
            if line:
                values.append(AcceptanceCriterion(ordinal=ordinal, text=line, confidence=0.6))
    return tuple(values)


def _page_for_offset(document: RequirementDocument, offset: int) -> int | None:
    if not document.pages:
        return None
    consumed = 0
    for page, text in document.pages.items():
        consumed += len(text)
        if offset <= consumed:
            return page
    return None
