"""The gold standard is complete, well formed and consistent with the policy,
the database and the (corrected) answer key."""

import collections
import json
import re
from datetime import datetime

import pytest

from tau2.domains.airline.gold import WRITE_TOOLS, load_gold, load_policy_clause_ids
from tau2.domains.airline.policy_checker import (
    CANONICAL_CONDITIONS,
    MissingCondition,
    check,
    consistent,
)
from tau2.domains.airline.utils import AIRLINE_DB_PATH, AIRLINE_TASK_SET_PATH

NOW = datetime(2024, 5, 15, 15, 0, 0)  # the policy's current time
RESERVATION_ID = re.compile(r"^[A-Z0-9]{6}$")


@pytest.fixture(scope="module")
def gold():
    return load_gold()


@pytest.fixture(scope="module")
def tasks():
    return {t["id"]: t for t in json.loads(AIRLINE_TASK_SET_PATH.read_text())}


@pytest.fixture(scope="module")
def db():
    return json.loads(AIRLINE_DB_PATH.read_text())


def test_gold_covers_every_task_and_customer(gold, tasks):
    assert set(gold) == set(tasks)
    for task_id, entry in gold.items():
        scenario = json.dumps(tasks[task_id]["user_scenario"])
        # Scenarios write the id as "is X", "is: X", "is  X" or "is 'X'".
        assert re.search(rf"user id is:?\s*'?{entry.user_id}\b", scenario), task_id


def test_conditions_cite_existing_policy_clauses(gold):
    clause_ids = load_policy_clause_ids()
    for entry in gold.values():
        for decision in entry.decisions:
            for condition in decision.conditions:
                assert condition.clause is None or condition.clause in clause_ids, (
                    decision.id,
                    condition.clause,
                )


def test_canonical_conditions_cite_their_clause(gold):
    """A canonical condition name means the same rule in every decision."""
    for entry in gold.values():
        for decision in entry.decisions:
            canonical = CANONICAL_CONDITIONS[decision.category]
            for condition in decision.conditions:
                if condition.id in canonical and condition.is_policy:
                    assert condition.clause == canonical[condition.id][0], (
                        entry.task_id,
                        decision.id,
                        condition.id,
                    )


def test_policy_checker_reproduces_every_decision(gold):
    for entry in gold.values():
        for decision in entry.decisions:
            if decision.outcome == "answer":
                continue
            values = {c.id: c.value for c in decision.conditions if c.is_policy}
            try:
                result = check(decision.category, values)
            except MissingCondition as missing:  # pragma: no cover - reported
                pytest.fail(f"{entry.task_id} {decision.id}: missing {missing}")
            assert result is not None, decision.id
            assert consistent(decision.outcome, result.verdict), (
                entry.task_id,
                decision.id,
                decision.outcome,
                result.verdict,
            )
            policy_deciding = [k for k in decision.deciding_conditions if k in values]
            assert policy_deciding == result.deciding, (entry.task_id, decision.id)


def _action_key(tool: str, args: dict) -> tuple:
    flights = tuple(
        sorted((f["flight_number"], f["date"]) for f in args.get("flights", []))
    )
    if tool == "book_reservation":
        return (tool, args.get("origin"), args.get("destination"), flights)
    if tool == "update_reservation_flights":
        return (tool, args.get("reservation_id"), args.get("cabin"), flights)
    return (tool, args.get("reservation_id"))


def test_approvals_match_the_answer_key(gold, tasks):
    """Every approved action is in the answer key and every answer-key write is
    approved (one call may carry two decisions, e.g. flights and cabin)."""
    for task_id, entry in gold.items():
        expected = {
            _action_key(a["name"], a["arguments"])
            for a in tasks[task_id]["evaluation_criteria"]["actions"]
            if a["name"] in WRITE_TOOLS
        }
        approved = {
            _action_key(action.tool, action.args)
            for decision in entry.decisions
            if decision.outcome == "approve"
            for action in decision.actions()
        }
        assert approved == expected, task_id


def _changed_by_earlier_step(entry, decision) -> bool:
    """Whether an approved decision this one depends on changes its reservation
    first (e.g. an upgrade before a cancellation), so the database's starting
    state no longer describes it."""
    by_id = {d.id: d for d in entry.decisions}
    return any(
        by_id[dep.decision].outcome == "approve"
        and by_id[dep.decision].target == decision.target
        for dep in decision.depends_on
    )


def test_conditions_match_the_database(gold, db):
    for entry in gold.values():
        for decision in entry.decisions:
            if not RESERVATION_ID.match(decision.target):
                continue
            reservation = db["reservations"][decision.target]
            assert reservation["user_id"] == entry.user_id, decision.id
            if _changed_by_earlier_step(entry, decision):
                continue
            statuses = [
                db["flights"][f["flight_number"]]["dates"][f["date"]]["status"]
                for f in reservation["flights"]
            ]
            created = datetime.fromisoformat(reservation["created_at"])
            facts = {
                "flown": any(s in ("landed", "flying") for s in statuses),
                "airline_cancelled": "cancelled" in statuses,
                "business": reservation["cabin"] == "business",
                "booked_within_24h": (NOW - created).total_seconds() <= 24 * 3600,
                "basic_economy": reservation["cabin"] == "basic_economy",
            }
            checked = {
                "cancel": [
                    "flown",
                    "airline_cancelled",
                    "business",
                    "booked_within_24h",
                ],
                "change_flights": ["basic_economy"],
                "change_cabin": ["flown", "basic_economy"],
            }.get(decision.category, [])
            values = decision.condition_values()
            for name in checked:
                if name in values:
                    assert values[name] == facts[name], (decision.id, name)
            if decision.category == "cancel":
                assert values["insured"] == (reservation["insurance"] == "yes"), (
                    decision.id
                )
            if decision.category == "compensation" and "eligible" in values:
                user = db["users"][entry.user_id]
                eligible = (
                    user["membership"] in ("silver", "gold")
                    or reservation["insurance"] == "yes"
                    or reservation["cabin"] == "business"
                )
                assert values["eligible"] == eligible, decision.id


def test_outcomes_have_explanations(gold):
    counts = collections.Counter()
    for entry in gold.values():
        for decision in entry.decisions:
            counts[decision.outcome] += 1
            if decision.outcome in ("deny", "approve", "transfer", "answer"):
                assert decision.explanation.elements, decision.id
    assert counts["approve"] and counts["deny"] and counts["transfer"]


def test_the_field_guide_covers_every_field():
    """The gold file's ``fields`` section explains exactly the fields it has."""
    from tau2.domains.airline import gold as g

    guide = json.loads(g.GOLD_PATH.read_text(encoding="utf-8"))["fields"]
    models = {
        "task": g.TaskGold,
        "decision": g.Decision,
        "condition": g.Condition,
        "action": g.Action,
        "depends_on": g.Dependency,
        "accepted_alternative": g.Alternative,
        "explanation": g.Explanation,
        "element": g.Element,
        "must_not": g.MustNot,
        "not_decision": g.NotDecision,
        "provenance": g.Provenance,
        "source_change": g.SourceChange,
    }
    assert set(guide) == set(models)
    for kind, model in models.items():
        assert set(guide[kind]) == set(model.model_fields), kind
