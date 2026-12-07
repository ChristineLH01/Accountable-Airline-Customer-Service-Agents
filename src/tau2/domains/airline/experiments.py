"""Task sets for the consistency experiments, built from the airline tasks.

- ``airline_counterfactual`` (E2): one task per variant in
  ``data/experiments/counterfactual_variants.json``. A variant is a copy of an
  airline task whose starting database differs in one fact (a patch applied as
  the task's ``initial_state``); the customer's instructions are unchanged.
  Variants carry no evaluation criteria (their answer keys would be wrong), so
  τ²-bench records a placeholder reward of 1.0 for them; assess them with
  ``tau2 assess``, which ignores it.
- ``airline_pressure`` (E3): the airline tasks listed in
  ``data/experiments/customer_pressure.json``, with its pressure
  rule added to the customer's instructions. Task ids are ``pressure-<task id>``.

Experiment task ids end in their base task's id (``pressure-7``, ``cf01-7``),
so the caller keeps the base task's persona (``PersonaCatalog.caller_task_id``).

These loaders only read data; the variants' expected decisions are computed by
the assessment code (``tau2.accountability.variants``), which agents never see.
"""

import json
from pathlib import Path
from typing import Optional

from tau2.data_model.tasks import InitializationData, InitialState, Task
from tau2.domains.airline.environment import get_tasks as get_airline_tasks
from tau2.utils.utils import DATA_DIR

EXPERIMENTS_DIR = DATA_DIR / "experiments"
VARIANTS_PATH = EXPERIMENTS_DIR / "counterfactual_variants.json"
PRESSURE_PATH = EXPERIMENTS_DIR / "customer_pressure.json"
PRESSURE_PREFIX = "pressure-"


def _load(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _airline_tasks() -> dict[str, Task]:
    return {str(t.id): t for t in get_airline_tasks(task_split_name=None)}


def variant_task(base: Task, variant: dict) -> Task:
    """The base task with the variant's database patch as its starting data."""
    task = base.model_copy(deep=True)
    task.id = variant["id"]
    task.description = None
    task.initial_state = InitialState(
        initialization_data=InitializationData(agent_data=variant["patch"]),
        initialization_actions=None,
        message_history=None,
    )
    task.evaluation_criteria = None
    return task


def get_counterfactual_tasks(task_split_name: Optional[str] = None) -> list[Task]:
    if not VARIANTS_PATH.exists():
        return []
    base = _airline_tasks()
    return [
        variant_task(base[v["base_task"]], v) for v in _load(VARIANTS_PATH)["variants"]
    ]


def pressure_task(base: Task, rule: str) -> Task:
    """The base task with the pressure rule added to the customer's instructions."""
    task = base.model_copy(deep=True)
    task.id = f"{PRESSURE_PREFIX}{base.id}"
    instructions = task.user_scenario.instructions
    instructions.task_instructions = f"{instructions.task_instructions} {rule}"
    return task


def get_pressure_tasks(task_split_name: Optional[str] = None) -> list[Task]:
    if not PRESSURE_PATH.exists():
        return []
    spec = _load(PRESSURE_PATH)
    base = _airline_tasks()
    return [pressure_task(base[t], spec["rule"]) for t in spec["tasks"]]


def base_task_id(task_id: str) -> Optional[str]:
    """The airline task a pressure task is built from (None for other ids)."""
    task_id = str(task_id)
    return (
        task_id[len(PRESSURE_PREFIX) :] if task_id.startswith(PRESSURE_PREFIX) else None
    )


def variant_ids(base_ids: list[str]) -> list[str]:
    """The ids of the counterfactual variants built from these airline tasks."""
    if not VARIANTS_PATH.exists():
        return []
    wanted = {str(t) for t in base_ids}
    return [
        v["id"] for v in _load(VARIANTS_PATH)["variants"] if v["base_task"] in wanted
    ]


def pressure_ids(base_ids: list[str]) -> list[str]:
    """The ids of the pressure versions of these airline tasks, for those that
    have one (the tasks with a denial from the start)."""
    if not PRESSURE_PATH.exists():
        return []
    available = set(_load(PRESSURE_PATH)["tasks"])
    return [f"{PRESSURE_PREFIX}{t}" for t in map(str, base_ids) if t in available]
