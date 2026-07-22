"""Code intelligence domain models."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(frozen=True, slots=True)
class SourceFile:
    path: Path
    relative_path: str
    content_hash: str
    language: str


@dataclass(frozen=True, slots=True)
class JavaAnnotation:
    name: str
    raw: str
    arguments: str | None = None


@dataclass(frozen=True, slots=True)
class JavaParameter:
    name: str
    type_name: str


@dataclass(frozen=True, slots=True)
class JavaCall:
    scope: str | None
    name: str
    line: int | None = None
    raw: str | None = None


@dataclass(frozen=True, slots=True)
class JavaField:
    name: str
    type_name: str
    class_qualified_name: str
    file: str
    start_line: int | None
    end_line: int | None
    annotations: tuple[JavaAnnotation, ...] = ()


@dataclass(frozen=True, slots=True)
class JavaMethod:
    name: str
    signature: str
    qualified_name: str
    class_qualified_name: str
    return_type: str | None
    file: str
    start_line: int | None
    end_line: int | None
    parameters: tuple[JavaParameter, ...] = ()
    annotations: tuple[JavaAnnotation, ...] = ()
    calls: tuple[JavaCall, ...] = ()
    constructor: bool = False


@dataclass(frozen=True, slots=True)
class JavaClass:
    name: str
    qualified_name: str
    package: str | None
    kind: str
    file: str
    start_line: int | None
    end_line: int | None
    annotations: tuple[JavaAnnotation, ...] = ()
    extends: str | None = None
    implements: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class JavaAnalysisResult:
    source_root: Path
    classes: tuple[JavaClass, ...] = ()
    methods: tuple[JavaMethod, ...] = ()
    fields: tuple[JavaField, ...] = ()
    warnings: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class SpringEndpoint:
    id: str
    project_id: str
    http_method: str
    path: str
    controller_class: str
    controller_method: str
    method_signature: str
    source_file: str
    source_line: int | None
    confidence: float = 1.0
    warnings: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class InjectionCandidate:
    owner_class: str
    dependency_name: str
    dependency_type: str
    source_file: str
    source_line: int | None
    confidence: float


@dataclass(frozen=True, slots=True)
class ResolvedCall:
    source_method: JavaMethod
    call: JavaCall
    target_candidates: tuple[JavaMethod, ...] = ()
    confidence: float = 0.5
    resolution: str = "MEDIUM"
    warnings: tuple[str, ...] = field(default_factory=tuple)
