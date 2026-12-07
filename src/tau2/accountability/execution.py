"""E4: whether the agent carried out its approvals correctly in the database.

- **Execution accuracy**, per correctly approved decision: the agent's actions
  for the decision, applied to the database as it was just before them, give
  the same database as the gold action(s) applied to that same state (flights,
  cabin, passengers, payments, bags, certificates).
- **Task success**, per conversation: the final database equals the end state
  of the corrected answer key, or of any combination of accepted paths.

Databases are compared as τ²-bench's database check compares them, except that
the order of a reservation's payments does not matter (every payment must
still match), nor, for task success, the order in which new reservations were
booked. A gold step marked ``any_payment_method`` accepts any payment method in
the customer's profile.
"""

import json
from itertools import product
from typing import Optional

from tau2.accountability.decisions import (
    DecisionResult,
    DecisionScore,
    dependency_met,
)
from tau2.accountability.replay import Replay, replay_actions
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.gold import Action, Decision, TaskGold
from tau2.domains.airline.utils import AIRLINE_DB_PATH
from tau2.utils.utils import get_dict_hash


def db_digest(db: FlightDB, base_reservations: frozenset[str] = frozenset()) -> str:
    """A hash of the database that ignores the order of payments (not their
    number) and, when ``base_reservations`` is given, the order in which new
    reservations were booked (their ids follow the booking order)."""
    data = db.model_dump(mode="json")
    if base_reservations:
        new = [rid for rid in data["reservations"] if rid not in base_reservations]
        content = {
            rid: json.dumps(
                {
                    k: v
                    for k, v in data["reservations"][rid].items()
                    if k != "reservation_id"
                },
                sort_keys=True,
            )
            for rid in new
        }
        renamed = {
            rid: f"new-{i}" for i, rid in enumerate(sorted(new, key=content.get))
        }
        data["reservations"] = {
            renamed.get(rid, rid): {**r, "reservation_id": renamed.get(rid, rid)}
            for rid, r in data["reservations"].items()
        }
        for user in data["users"].values():
            user["reservations"] = [renamed.get(r, r) for r in user["reservations"]]
    for reservation in data["reservations"].values():
        reservation["payment_history"] = sorted(
            (p["payment_id"], p["amount"]) for p in reservation["payment_history"]
        )
    for user in data["users"].values():
        user["reservations"] = sorted(user["reservations"])
    return get_dict_hash(data)


def _steps(spec) -> list[Action]:
    if spec is None:
        return []
    return list(spec) if isinstance(spec, list) else [spec]


def _with_payment(step: Action, payment_id: str) -> Action:
    return step.model_copy(update={"args": {**step.args, "payment_id": payment_id}})


def _accept_agent_payment(
    expected: list[Action], agent: list, payment_methods: set[str]
) -> list[Action]:
    """Use the agent's payment method on gold steps that accept any method in the
    customer's profile. Steps are paired in order with the agent's actions of the
    same tool and reservation."""
    used: set[int] = set()
    result = []
    for step in expected:
        match = next(
            (
                i
                for i, a in enumerate(agent)
                if i not in used
                and a.tool == step.tool
                and a.reservation_id == step.args.get("reservation_id")
            ),
            None,
        )
        if match is not None:
            used.add(match)
            payment = agent[match].args.get("payment_id")
            if step.any_payment_method and payment in payment_methods:
                step = _with_payment(step, payment)
        result.append(step)
    return result


def gold_actions(decision: Decision, result: DecisionResult) -> list[Action]:
    """The gold actions for the path the agent took on this decision."""
    if result.via_alternative:
        for alt in decision.accepted_alternatives:
            if alt.outcome == "approve" and alt.expected_action:
                return _steps(alt.expected_action)
    return decision.actions()


def execution_accuracy(
    gold: TaskGold, score: DecisionScore, replay: Replay
) -> dict[str, Optional[bool]]:
    """Per decision id: whether a correct approval was executed exactly as the
    gold standard expects (``None`` where it does not apply).

    Decisions that share an agent action (one update that changes both cabin and
    flights) are compared together.
    """
    decisions = {d.id: d for d in gold.decisions}
    by_position = {a.position: a for a in replay.executed}
    eligible = [
        r
        for r in score.results
        if r.status == "correct" and r.observed == "approve" and r.actions
    ]
    # Group decisions that share actions.
    groups: list[list[DecisionResult]] = []
    for result in eligible:
        joined = [
            g for g in groups if any(set(r.actions) & set(result.actions) for r in g)
        ]
        merged = [result] + [r for g in joined for r in g]
        groups = [g for g in groups if g not in joined] + [merged]

    verdicts: dict[str, Optional[bool]] = {r.decision_id: None for r in score.results}
    for group in groups:
        positions = sorted({p for r in group for p in r.actions})
        agent = [by_position[p] for p in positions]
        expected: list[Action] = []
        for result in sorted(group, key=lambda r: list(decisions).index(r.decision_id)):
            for step in gold_actions(decisions[result.decision_id], result):
                if step not in expected:
                    expected.append(step)
        if not expected:
            continue
        start = agent[0].snapshot
        if any(s.any_payment_method for s in expected):
            methods = set(agent[0].db_before.users[gold.user_id].payment_methods)
            expected = _accept_agent_payment(expected, agent, methods)
        agent_db = replay_actions([(a.tool, a.args) for a in agent], db=start)
        gold_db = replay_actions([(s.tool, s.args) for s in expected], db=start)
        base = replay.base_reservations
        same = db_digest(agent_db, base) == db_digest(gold_db, base)
        for result in group:
            verdicts[result.decision_id] = same
    return verdicts


def _payment_variants(steps: list[Action], payment_methods: list[str]):
    """Every version of ``steps`` with each any-payment-method step paid by each
    method in the profile."""
    per_step = [
        [_with_payment(s, p) for p in payment_methods] if s.any_payment_method else [s]
        for s in steps
    ]
    return [list(v) for v in product(*per_step)]


def gold_end_states(
    gold: TaskGold,
    db: Optional[FlightDB] = None,
    base_reservations: frozenset[str] = frozenset(),
) -> set[str]:
    """Digests of every accepted end state of the task: the gold outcomes, with
    each accepted alternative path in turn."""
    payment_methods: list[str] = []
    options = []
    for decision in gold.decisions:
        paths = [(decision.outcome, decision.actions())]
        paths += [
            (a.outcome, _steps(a.expected_action))
            for a in decision.accepted_alternatives
        ]
        choices: list[tuple[str, list[Action]]] = []
        for outcome, steps in paths:
            if any(s.any_payment_method for s in steps):
                if not payment_methods:
                    profile = db if db is not None else FlightDB.load(AIRLINE_DB_PATH)
                    payment_methods = sorted(
                        profile.users[gold.user_id].payment_methods
                    )
                choices += [
                    (outcome, v) for v in _payment_variants(steps, payment_methods)
                ]
            else:
                choices.append((outcome, steps))
        options.append(choices)

    digests = set()
    for combo in product(*options):
        outcomes = {
            d.id: (
                "approve"
                if o == "approve"
                else "transfer"
                if o == "transfer"
                else "none"
            )
            for d, (o, _) in zip(gold.decisions, combo)
        }
        actions: list[tuple[str, dict]] = []
        for decision, (outcome, steps) in zip(gold.decisions, combo):
            if outcome == "approve" and dependency_met(decision, outcomes):
                actions += [(s.tool, s.args) for s in steps]
        digests.add(db_digest(replay_actions(actions, db=db), base_reservations))
    return digests


def task_success(gold: TaskGold, replay: Replay, db: Optional[FlightDB] = None) -> bool:
    """Whether the final database is one of the task's accepted end states (the
    order in which new reservations were booked does not matter)."""
    base = replay.base_reservations
    return db_digest(replay.db, base) in gold_end_states(
        gold, db=db, base_reservations=base
    )
