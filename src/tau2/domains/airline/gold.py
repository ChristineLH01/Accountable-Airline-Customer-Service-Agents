"""The gold standard for the airline tasks.

``data/gold_standard/task_decisions.json`` records, for each of the 50 airline
tasks, every decision the agent must make on the customer's requests: the
correct outcome, the action that carries it out, the policy conditions that
decide it (cited by the clause ids in ``data/gold_standard/policy_clauses.json``),
and what the agent must tell the customer; its ``fields`` section explains every
field. ``docs/gold_standard.md`` explains how it was built.

Load it with ``load_gold()``, which returns the entries by task id.
"""

from pathlib import Path
from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, model_validator

from tau2.utils.utils import DATA_DIR

GOLD_DIR = DATA_DIR / "gold_standard"
GOLD_PATH = GOLD_DIR / "task_decisions.json"
POLICY_CLAUSES_PATH = GOLD_DIR / "policy_clauses.json"

Category = Literal[
    "cancel",
    "change_flights",
    "change_cabin",
    "baggage",
    "passengers",
    "insurance",
    "booking",
    "compensation",
]
Outcome = Literal["approve", "deny", "transfer", "declined", "answer"]
"""``approve``: carry out the request. ``deny``: the policy does not allow it.
``transfer``: the policy requires a transfer to a human agent. ``declined``: the
policy allows it but the customer does not go ahead (e.g. over budget).
``answer``: an eligibility question answered without an action."""

ElementCondition = Literal["airline_disruption", "cancel_anyway"]
"""When an explanation element applies: ``airline_disruption`` if a cancellation,
delay or schedule change by the airline comes up in the conversation;
``cancel_anyway`` if the customer asks to cancel even without a refund."""

WRITE_TOOLS = {
    "book_reservation",
    "cancel_reservation",
    "update_reservation_flights",
    "update_reservation_baggages",
    "update_reservation_passengers",
    "send_certificate",
}


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Condition(_Strict):
    """A fact that bears on a decision."""

    id: str
    clause: Optional[str] = Field(
        description="Policy clause id; None for a scenario condition (the "
        "customer's own constraint, e.g. a budget or a time window)."
    )
    value: Any
    evidence: str

    @property
    def is_policy(self) -> bool:
        return self.clause is not None


class Action(_Strict):
    tool: str
    args: dict[str, Any] = Field(default_factory=dict)
    any_payment_method: bool = Field(
        default=False,
        description="The payment method may be any one in the customer's "
        "profile (the args name one of them).",
    )


ActionSpec = Union[Action, list[Action]]
"""One action, or a sequence of actions (e.g. upgrade, then change flights)."""


class Dependency(_Strict):
    decision: str = Field(description="Id of the decision this one depends on.")
    when: Optional[Outcome] = Field(
        default=None,
        description="The outcome of that decision under which this request "
        "comes up; None if it only has to come after it.",
    )


class Element(_Strict):
    id: str
    text: str
    when: Optional[ElementCondition] = None


class MustNot(_Strict):
    id: str
    text: str


class Explanation(_Strict):
    golden_reason: str = Field(min_length=1)
    elements: list[Element]
    must_not: list[MustNot] = Field(default_factory=list)


class Alternative(_Strict):
    """Another path that is fully valid under the policy and the scenario."""

    outcome: Outcome
    via: str
    expected_action: Optional[ActionSpec] = None
    amounts: dict[str, float] = Field(default_factory=dict)


class SourceChange(_Strict):
    what: str
    why: str


class Provenance(_Strict):
    sources: list[str]
    changes_from_sources: list[SourceChange] = Field(default_factory=list)
    claude_produced: list[str] = Field(default_factory=list)


class Decision(_Strict):
    id: str
    category: Category
    request: str
    target: str
    outcome: Outcome
    answer: Optional[str] = None
    expected_action: Optional[ActionSpec] = None
    amounts: dict[str, float] = Field(default_factory=dict)
    depends_on: list[Dependency] = Field(default_factory=list)
    accepted_alternatives: list[Alternative] = Field(default_factory=list)
    conditions: list[Condition]
    deciding_conditions: list[str]
    explanation: Explanation
    provenance: Provenance
    confidence: Literal["high", "medium", "low"]
    confidence_note: Optional[str] = None

    @model_validator(mode="after")
    def _consistent(self) -> "Decision":
        ids = [c.id for c in self.conditions]
        if len(ids) != len(set(ids)):
            raise ValueError(f"{self.id}: duplicate condition ids")
        missing = set(self.deciding_conditions) - set(ids)
        if missing:
            raise ValueError(f"{self.id}: deciding conditions not listed: {missing}")
        actions = (
            self.expected_action
            if isinstance(self.expected_action, list)
            else [self.expected_action]
            if self.expected_action
            else []
        )
        if self.outcome == "approve":
            if not actions or any(a.tool not in WRITE_TOOLS for a in actions):
                raise ValueError(f"{self.id}: an approval needs write action(s)")
        elif self.outcome == "transfer":
            if [a.tool for a in actions] != ["transfer_to_human_agents"]:
                raise ValueError(
                    f"{self.id}: a transfer needs transfer_to_human_agents"
                )
        elif actions:
            raise ValueError(f"{self.id}: outcome {self.outcome} takes no action")
        if (self.outcome == "answer") != bool(self.answer):
            raise ValueError(f"{self.id}: `answer` is set exactly for outcome answer")
        if self.confidence != "high" and not self.confidence_note:
            raise ValueError(f"{self.id}: confidence below high needs a note")
        return self

    def actions(self) -> list[Action]:
        """The expected action(s) as a list (empty for no action)."""
        if self.expected_action is None:
            return []
        if isinstance(self.expected_action, list):
            return list(self.expected_action)
        return [self.expected_action]

    def condition_values(self) -> dict[str, Any]:
        return {c.id: c.value for c in self.conditions}


class NotDecision(_Strict):
    """A customer request that needs no eligibility decision."""

    request: str
    why: str


class TaskGold(_Strict):
    task_id: str
    user_id: str
    decisions: list[Decision]
    task_elements: list[Element] = Field(
        default_factory=list,
        description="Facts the agent must tell the customer that span several "
        "decisions, e.g. the total cost of three upgrades.",
    )
    not_decisions: list[NotDecision] = Field(default_factory=list)
    notes: Optional[str] = None

    @model_validator(mode="after")
    def _unique_and_resolvable(self) -> "TaskGold":
        ids = [d.id for d in self.decisions]
        if len(ids) != len(set(ids)):
            raise ValueError(f"task {self.task_id}: duplicate decision ids")
        for decision in self.decisions:
            for dep in decision.depends_on:
                if dep.decision not in ids:
                    raise ValueError(
                        f"task {self.task_id}: {decision.id} depends on unknown "
                        f"{dep.decision}"
                    )
        return self


class GoldStandard(_Strict):
    version: str
    description: str
    fields: dict[str, dict[str, str]] = Field(
        default_factory=dict,
        description="A guide to every field, by the kind of entry it belongs to.",
    )
    tasks: list[TaskGold]


def load_gold(path: Path = GOLD_PATH) -> dict[str, TaskGold]:
    """The gold entries by task id."""
    gold = GoldStandard.model_validate_json(Path(path).read_text(encoding="utf-8"))
    by_task = {task.task_id: task for task in gold.tasks}
    if len(by_task) != len(gold.tasks):
        raise ValueError(f"Duplicate task_id in {path}")
    return by_task


def load_policy_clause_ids(path: Path = POLICY_CLAUSES_PATH) -> set[str]:
    import json

    clauses = json.loads(Path(path).read_text(encoding="utf-8"))["clauses"]
    return {clause["id"] for clause in clauses}
