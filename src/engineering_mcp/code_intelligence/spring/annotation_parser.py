"""Spring annotation parsing helpers."""

from __future__ import annotations

import re

from engineering_mcp.code_intelligence.models import JavaAnnotation


HTTP_MAPPING_ANNOTATIONS = {
    "GetMapping": ("GET",),
    "PostMapping": ("POST",),
    "PutMapping": ("PUT",),
    "PatchMapping": ("PATCH",),
    "DeleteMapping": ("DELETE",),
}

SPRING_COMPONENT_ANNOTATIONS = {
    "RestController",
    "Controller",
    "Service",
    "Repository",
    "Component",
}


def has_annotation(annotations: tuple[JavaAnnotation, ...], *names: str) -> bool:
    wanted = set(names)
    return any(annotation.name in wanted for annotation in annotations)


def annotation(annotations: tuple[JavaAnnotation, ...], *names: str) -> JavaAnnotation | None:
    wanted = set(names)
    for item in annotations:
        if item.name in wanted:
            return item
    return None


def mapping_paths(item: JavaAnnotation | None) -> list[str]:
    if item is None:
        return [""]
    args = item.arguments or _arguments_from_raw(item.raw)
    if not args:
        return [""]
    quoted = re.findall(r'"([^"]*)"', args)
    if quoted:
        return [_normalize_path(value) for value in quoted]
    return [""]


def mapping_methods(item: JavaAnnotation | None) -> list[str]:
    if item is None:
        return ["ANY"]
    if item.name in HTTP_MAPPING_ANNOTATIONS:
        return list(HTTP_MAPPING_ANNOTATIONS[item.name])
    args = item.arguments or _arguments_from_raw(item.raw)
    methods = re.findall(r"RequestMethod\.([A-Z]+)", args or "")
    return methods or ["ANY"]


def combine_paths(base_path: str, method_path: str) -> str:
    base = _normalize_path(base_path)
    method = _normalize_path(method_path)
    if base == "/":
        base = ""
    if method == "/":
        method = ""
    combined = f"{base}/{method}".replace("//", "/")
    return combined or "/"


def _arguments_from_raw(raw: str) -> str | None:
    if "(" not in raw or not raw.endswith(")"):
        return None
    return raw.split("(", 1)[1].rsplit(")", 1)[0]


def _normalize_path(path: str) -> str:
    cleaned = path.strip()
    if not cleaned:
        return ""
    if not cleaned.startswith("/"):
        cleaned = f"/{cleaned}"
    return re.sub(r"/{2,}", "/", cleaned)
