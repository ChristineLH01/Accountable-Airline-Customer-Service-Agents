"""The project's recorded changes to the airline tasks of tau2-bench.

``data/airline_benchmark/tasks.json`` is tau2-bench's task file (the tau3-bench release)
with the changes listed in ``data/airline_benchmark/benchmark_changes.json`` applied.
Each change replaces ``original`` with ``changed`` in one field of one task, so
undoing them gives back the original file; ``docs/benchmark_changes.md``
explains them. ``tasks.json`` is edited directly; this module only records and
reverses the edits (for the tests that pin the original benchmark).
"""

import copy
import hashlib
import json
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, Field

from tau2.domains.airline.utils import AIRLINE_DATA_DIR

BENCHMARK_CHANGES_PATH = AIRLINE_DATA_DIR / "benchmark_changes.json"


class TaskChange(BaseModel):
    """One edit to one field of one task."""

    id: str = Field(description="Stable id of the change, e.g. 'task44-scenario'.")
    task_id: str
    field: str = Field(
        description="Dotted path of the field, e.g. "
        "'user_scenario.instructions.task_instructions'."
    )
    match: Literal["substring", "value"] = Field(
        description="'substring': `original` was replaced by `changed` inside a "
        "string field; 'value': the whole field was replaced."
    )
    original: Any
    changed: Any
    reason: str = Field(min_length=1)


class BenchmarkChanges(BaseModel):
    version: str
    description: str
    original_tasks_sha256: str
    changes: list[TaskChange]


def load_benchmark_changes(path: Path = BENCHMARK_CHANGES_PATH) -> BenchmarkChanges:
    return BenchmarkChanges.model_validate_json(Path(path).read_text(encoding="utf-8"))


def tasks_sha256(tasks: list[dict]) -> str:
    """Digest of a parsed task file, independent of formatting and key order."""
    canonical = json.dumps(tasks, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode()).hexdigest()


def _parent_and_key(task: dict, field: str) -> tuple[dict, str]:
    *parents, key = field.split(".")
    node = task
    for part in parents:
        node = node[part]
    return node, key


def revert_change(task: dict, change: TaskChange) -> None:
    """Undo one change in place; fails if the change is not present."""
    parent, key = _parent_and_key(task, change.field)
    if change.match == "value":
        if parent[key] != change.changed:
            raise ValueError(
                f"{change.id}: {change.field} does not hold the changed value"
            )
        parent[key] = copy.deepcopy(change.original)
    else:
        value = parent[key]
        if not isinstance(value, str) or value.count(change.changed) != 1:
            raise ValueError(
                f"{change.id}: changed text not found once in {change.field}"
            )
        parent[key] = value.replace(change.changed, change.original, 1)


def revert_tasks(tasks: list[dict], changes: BenchmarkChanges) -> list[dict]:
    """The original tasks: a copy of ``tasks`` with every change undone."""
    original = copy.deepcopy(tasks)
    by_id = {task["id"]: task for task in original}
    for change in reversed(changes.changes):
        revert_change(by_id[change.task_id], change)
    return original


def scenario_text_changes(changes: BenchmarkChanges) -> dict[str, list[TaskChange]]:
    """Substring changes to the customer's scenario, by task id.

    These are the only changes that reach a prompt (the simulated customer's).
    """
    by_task: dict[str, list[TaskChange]] = {}
    for change in changes.changes:
        if change.field.startswith("user_scenario.") and change.match == "substring":
            by_task.setdefault(change.task_id, []).append(change)
    return by_task
