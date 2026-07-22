"""Parse JSON Lines emitted by the JDK Java AST indexer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from engineering_mcp.code_intelligence.models import (
    JavaAnalysisResult,
    JavaAnnotation,
    JavaCall,
    JavaClass,
    JavaField,
    JavaMethod,
    JavaParameter,
)


def parse_java_analyzer_jsonl(source_root: Path, output: str) -> JavaAnalysisResult:
    classes: list[JavaClass] = []
    methods: list[JavaMethod] = []
    fields: list[JavaField] = []
    warnings: list[str] = []
    errors: list[str] = []

    for line_number, line in enumerate(output.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            warnings.append(f"Invalid JSONL record at analyzer output line {line_number}: {exc.msg}")
            continue

        record_type = item.get("type")
        if record_type == "CLASS":
            classes.append(_class_from_record(item))
        elif record_type == "METHOD":
            methods.append(_method_from_record(item))
        elif record_type == "FIELD":
            fields.append(_field_from_record(item))
        elif record_type == "WARNING":
            warnings.append(str(item.get("message", "unknown analyzer warning")))
        elif record_type == "ERROR":
            errors.append(str(item.get("message", "unknown analyzer error")))
        else:
            warnings.append(f"Unsupported analyzer record type {record_type!r}.")

    return JavaAnalysisResult(
        source_root=source_root,
        classes=tuple(classes),
        methods=tuple(methods),
        fields=tuple(fields),
        warnings=tuple(warnings),
        errors=tuple(errors),
    )


def _annotations(items: list[dict[str, Any]] | list[str] | None) -> tuple[JavaAnnotation, ...]:
    annotations: list[JavaAnnotation] = []
    for item in items or []:
        if isinstance(item, str):
            raw = item
            name = raw.split("(", 1)[0].lstrip("@")
            arguments = raw.split("(", 1)[1].rsplit(")", 1)[0] if "(" in raw and raw.endswith(")") else None
        else:
            raw = str(item.get("raw") or item.get("name") or "")
            name = str(item.get("name") or raw.split("(", 1)[0].lstrip("@"))
            arguments = item.get("arguments")
        annotations.append(JavaAnnotation(name=name, raw=raw, arguments=arguments))
    return tuple(annotations)


def _class_from_record(item: dict[str, Any]) -> JavaClass:
    return JavaClass(
        name=str(item.get("name") or item.get("simple_name") or ""),
        qualified_name=str(item.get("qualified_name") or ""),
        package=item.get("package"),
        kind=str(item.get("kind") or "CLASS"),
        file=str(item.get("file") or ""),
        start_line=item.get("start_line"),
        end_line=item.get("end_line"),
        annotations=_annotations(item.get("annotations")),
        extends=item.get("extends"),
        implements=tuple(item.get("implements") or []),
    )


def _method_from_record(item: dict[str, Any]) -> JavaMethod:
    parameters = tuple(
        JavaParameter(name=str(param.get("name") or ""), type_name=str(param.get("type") or ""))
        for param in item.get("parameters", [])
    )
    calls = tuple(
        JavaCall(
            scope=call.get("scope"),
            name=str(call.get("name") or ""),
            line=call.get("line"),
            raw=call.get("raw"),
        )
        for call in item.get("calls", [])
    )
    qualified_name = str(item.get("qualified_name") or "")
    class_qualified_name = str(item.get("class_qualified_name") or qualified_name.rsplit(".", 1)[0])
    signature = str(item.get("signature") or f"{item.get('name', '')}()")
    return JavaMethod(
        name=str(item.get("name") or ""),
        signature=signature,
        qualified_name=qualified_name,
        class_qualified_name=class_qualified_name,
        return_type=item.get("return_type"),
        file=str(item.get("file") or ""),
        start_line=item.get("start_line"),
        end_line=item.get("end_line"),
        parameters=parameters,
        annotations=_annotations(item.get("annotations")),
        calls=calls,
        constructor=bool(item.get("constructor", False)),
    )


def _field_from_record(item: dict[str, Any]) -> JavaField:
    return JavaField(
        name=str(item.get("name") or ""),
        type_name=str(item.get("type") or item.get("type_name") or ""),
        class_qualified_name=str(item.get("class_qualified_name") or ""),
        file=str(item.get("file") or ""),
        start_line=item.get("start_line"),
        end_line=item.get("end_line"),
        annotations=_annotations(item.get("annotations")),
    )
