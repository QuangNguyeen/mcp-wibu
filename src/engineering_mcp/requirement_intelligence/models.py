"""Requirement intelligence models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class RequirementDocument:
    path: str
    text: str
    pages: dict[int, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class AcceptanceCriterion:
    ordinal: int
    text: str
    confidence: float = 0.8


@dataclass(frozen=True, slots=True)
class Requirement:
    requirement_id: str
    title: str
    original_text: str
    document_name: str
    section: str | None = None
    page_number: int | None = None
    actor: str | None = None
    preconditions: tuple[str, ...] = ()
    main_flow: tuple[str, ...] = ()
    alternative_flow: tuple[str, ...] = ()
    business_rules: tuple[str, ...] = ()
    acceptance_criteria: tuple[AcceptanceCriterion, ...] = ()
    confidence: float = 0.75


@dataclass(frozen=True, slots=True)
class RequirementLinkSuggestion:
    requirement: Requirement
    target_id: str
    target_label: str
    confidence: float
    evidence: str
    inferred: bool = True
