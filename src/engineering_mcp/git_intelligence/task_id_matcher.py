"""Task ID normalization and matching."""

from __future__ import annotations

import re

from engineering_mcp.domain.errors import TaskIdValidationError
from engineering_mcp.git_intelligence.models import TaskId


class TaskIdMatcher:
    def normalize(self, task_id: str) -> TaskId:
        raw = task_id.strip()
        if not raw:
            raise TaskIdValidationError("Task ID cannot be empty.")
        match = re.search(r"(?i)(?:TASK[-_ ]?)?([A-Z]*\d+[A-Z0-9_-]*)", raw)
        if not match:
            raise TaskIdValidationError(f"Invalid task ID: {task_id}")
        suffix = match.group(1).upper().replace("_", "-")
        normalized = suffix if suffix.startswith("TASK-") else f"TASK-{suffix}"
        return TaskId(raw=task_id, normalized=normalized)

    def pattern(self, task_id: str) -> re.Pattern[str]:
        normalized = self.normalize(task_id).normalized
        suffix = normalized.removeprefix("TASK-")
        return re.compile(rf"(?i)\bTASK[-_ ]?{re.escape(suffix)}\b")

    def matches(self, task_id: str, text: str) -> bool:
        return bool(self.pattern(task_id).search(text))
