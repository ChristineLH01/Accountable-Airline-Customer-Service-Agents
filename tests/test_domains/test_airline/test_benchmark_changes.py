"""Every change to the airline tasks is recorded and can be undone exactly."""

import json

import pytest

from tau2.domains.airline.benchmark_changes import (
    BenchmarkChanges,
    TaskChange,
    load_benchmark_changes,
    revert_tasks,
    tasks_sha256,
)
from tau2.domains.airline.utils import AIRLINE_TASK_SET_PATH


def _tasks() -> list[dict]:
    return json.loads(AIRLINE_TASK_SET_PATH.read_text(encoding="utf-8"))


def test_undoing_the_recorded_changes_gives_back_the_original_tasks():
    changes = load_benchmark_changes()
    assert (
        tasks_sha256(revert_tasks(_tasks(), changes)) == changes.original_tasks_sha256
    )


def test_changes_have_unique_ids_and_name_existing_tasks():
    changes = load_benchmark_changes()
    ids = [change.id for change in changes.changes]
    assert len(ids) == len(set(ids))
    task_ids = {task["id"] for task in _tasks()}
    assert {change.task_id for change in changes.changes} <= task_ids


def _changes(*items: TaskChange) -> BenchmarkChanges:
    return BenchmarkChanges(
        version="test",
        description="test",
        original_tasks_sha256="",
        changes=list(items),
    )


def test_revert_undoes_substring_and_value_changes():
    tasks = [
        {
            "id": "1",
            "user_scenario": {"instructions": {"task_instructions": "Fly one-way."}},
            "evaluation_criteria": {"actions": []},
        }
    ]
    changes = _changes(
        TaskChange(
            id="a",
            task_id="1",
            field="user_scenario.instructions.task_instructions",
            match="substring",
            original="Fly.",
            changed="Fly one-way.",
            reason="clarify trip type",
        ),
        TaskChange(
            id="b",
            task_id="1",
            field="evaluation_criteria.actions",
            match="value",
            original=[{"name": "cancel_reservation"}],
            changed=[],
            reason="cancellation breaks the policy",
        ),
    )
    original = revert_tasks(tasks, changes)
    assert original[0]["user_scenario"]["instructions"]["task_instructions"] == "Fly."
    assert original[0]["evaluation_criteria"]["actions"] == [
        {"name": "cancel_reservation"}
    ]
    assert tasks[0]["evaluation_criteria"]["actions"] == []  # input left unchanged


def test_revert_fails_when_a_recorded_change_is_missing():
    tasks = [{"id": "1", "user_scenario": {"instructions": {"task_instructions": "x"}}}]
    changes = _changes(
        TaskChange(
            id="a",
            task_id="1",
            field="user_scenario.instructions.task_instructions",
            match="substring",
            original="y",
            changed="z",
            reason="r",
        )
    )
    with pytest.raises(ValueError):
        revert_tasks(tasks, changes)


def test_scenario_edits_are_single_line():
    """The customer prompt indents each scenario line, so a recorded scenario
    edit must stay on one line to appear verbatim (and be reversible) there."""
    for change in load_benchmark_changes().changes:
        if change.field.startswith("user_scenario.") and change.match == "substring":
            assert "\n" not in change.original + change.changed, change.id
