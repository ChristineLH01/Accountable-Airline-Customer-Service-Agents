"""Counterfactual variants (E2): one fact of the database changed, decisions
recomputed by the policy checker.

A variant copies an airline task and changes one fact of its starting database:
a reservation's cabin, booking time or travel insurance, the customer's
membership, or the status of a booked flight (cancelled or delayed by the
airline). The customer's instructions are unchanged. Every decision of the task
is recomputed from the edited database:

- the facts the policy checker reads from the database (``policy_facts``) take
  their new values;
- facts only the conversation supplies (the cancellation reason, a budget, the
  flights requested) keep their gold values;
- the checker gives the verdict and the deciding conditions; combined
  conditions (insurance cover, compensation eligibility) are derived again.

``enumerate_candidates`` lists every such edit with its recomputed outcomes; the
variants used in E2 are chosen from them and written to
``data/experiments/counterfactual/variants.json`` (``write_variants``).
``load_variant_gold`` turns that file into gold decisions for assessment:
outcomes, conditions and deciding conditions only (no expected actions or
explanation rubrics), which is what decision accuracy and the rationale judge
need.
"""

import json
from datetime import datetime, timedelta
from typing import Any, Optional

from tau2.accountability.facts import NOW, policy_facts
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.experiments import VARIANTS_PATH
from tau2.domains.airline.gold import (
    Condition,
    Decision,
    Dependency,
    Explanation,
    Provenance,
    TaskGold,
)
from tau2.domains.airline.policy_checker import (
    CANONICAL_CONDITIONS,
    InconsistentConditions,
    MissingCondition,
    _cancel_values,
    _compensation_values,
    check,
)
from tau2.utils.pydantic_utils import update_pydantic_model_with_dict

# Facts each category reads from the database (the rest come from the
# conversation and keep their gold values), and the combined condition the
# checker derives from them.
DB_FACTS = {
    "cancel": (
        "flown",
        "booked_within_24h",
        "airline_cancelled",
        "business",
        "insured",
    ),
    "change_flights": ("basic_economy",),
    "change_cabin": ("flown", "basic_economy"),
    "compensation": (
        "membership",
        "insured",
        "business",
        "cancelled_flight",
        "delayed_flight",
    ),
}
DERIVED = {"cancel": "insurance_covers_reason", "compensation": "eligible"}
CABINS = ("basic_economy", "economy", "business")
MEMBERSHIPS = ("regular", "silver", "gold")


def apply_patch(db: FlightDB, patch: dict) -> FlightDB:
    """The database with a variant's patch merged in, as τ²-bench applies a
    task's starting data."""
    return update_pydantic_model_with_dict(db, patch)


# --- the edits ---------------------------------------------------------------------------


def candidate_edits(db: FlightDB, reservation_id: str) -> list[dict]:
    """One-fact edits of a reservation, its customer or its first flight."""
    reservation = db.reservations[reservation_id]
    user_id = reservation.user_id
    edits = []
    for cabin in CABINS:
        if cabin != reservation.cabin:
            edits.append(
                {
                    "fact": "cabin",
                    "edit": f"{reservation_id} cabin {reservation.cabin} -> {cabin}",
                    "patch": {"reservations": {reservation_id: {"cabin": cabin}}},
                }
            )
    created = datetime.fromisoformat(reservation.created_at)
    recent = (NOW - created) <= timedelta(hours=24)
    new_created = NOW - (timedelta(days=10) if recent else timedelta(hours=2))
    edits.append(
        {
            "fact": "booking_time",
            "edit": f"{reservation_id} booked "
            + ("10 days ago" if recent else "2 hours ago")
            + f" ({new_created.isoformat()})",
            "patch": {
                "reservations": {
                    reservation_id: {"created_at": new_created.isoformat()}
                }
            },
        }
    )
    insured = "no" if reservation.insurance == "yes" else "yes"
    edits.append(
        {
            "fact": "insurance",
            "edit": f"{reservation_id} insurance {reservation.insurance} -> {insured}",
            "patch": {"reservations": {reservation_id: {"insurance": insured}}},
        }
    )
    membership = db.users[user_id].membership
    for level in MEMBERSHIPS:
        if level != membership:
            edits.append(
                {
                    "fact": "membership",
                    "edit": f"{user_id} membership {membership} -> {level}",
                    "patch": {"users": {user_id: {"membership": level}}},
                }
            )
    first = reservation.flights[0]
    dated = db.flights[first.flight_number].dates.get(first.date)
    if getattr(dated, "status", None) == "available":
        date = first.date
        edits.append(
            {
                "fact": "flight_status",
                "edit": f"{first.flight_number} on {date} cancelled by the airline",
                "patch": {
                    "flights": {
                        first.flight_number: {"dates": {date: {"status": "cancelled"}}}
                    }
                },
            }
        )
        edits.append(
            {
                "fact": "flight_status",
                "edit": f"{first.flight_number} on {date} delayed by the airline",
                "patch": {
                    "flights": {
                        first.flight_number: {
                            "dates": {
                                date: {
                                    "status": "delayed",
                                    "estimated_departure_time_est": f"{date}T23:00:00",
                                    "estimated_arrival_time_est": f"{date}T23:59:00",
                                }
                            }
                        }
                    }
                },
            }
        )
    return edits


# --- recomputing decisions ------------------------------------------------------------


def _outcome(base: str, verdict: str) -> str:
    if verdict == "allowed":
        return base if base in ("approve", "declined") else "approve"
    return verdict  # deny or transfer


UNDETERMINED = "undetermined"


def recompute(
    decision: Decision, base_db: FlightDB, edited_db: FlightDB
) -> Optional[dict]:
    """The decision's outcome, condition values and deciding conditions after
    the edit; None if the database does not decide it (e.g. a booking or an
    answer), so it keeps its gold outcome.

    Only the database facts the edit changed are overridden: the gold values
    describe the reservation when the request comes up (e.g. after an upgrade
    earlier in the conversation), which the edit leaves alone unless it changes
    that fact. ``outcome`` is ``undetermined`` when the checker cannot decide
    with the facts available."""
    keys = DB_FACTS.get(decision.category)
    if not keys or decision.outcome == "answer":
        return None
    before = base_db.reservations.get(decision.target)
    after = edited_db.reservations.get(decision.target)
    if before is None or after is None:
        return None
    facts_before = policy_facts(
        decision.category, base_db, before.model_dump(mode="json")
    )
    facts_after = policy_facts(
        decision.category, edited_db, after.model_dump(mode="json")
    )
    changed = [
        k for k in keys if k in facts_after and facts_after[k] != facts_before.get(k)
    ]
    values: dict[str, Any] = dict(decision.condition_values())
    old_values = dict(values)
    values.update({k: facts_after[k] for k in changed})
    derived_key = DERIVED.get(decision.category)
    values.pop(derived_key, None)
    try:
        result = check(decision.category, values)
        if decision.category == "cancel":
            values = _cancel_values(values)
        elif decision.category == "compensation":
            values = _compensation_values(values)
    except (MissingCondition, InconsistentConditions, ValueError):
        return {
            "outcome": UNDETERMINED,
            "values": old_values,
            "deciding_conditions": [],
            "changed": [],
        }
    if result is None:
        return {
            "outcome": UNDETERMINED,
            "values": old_values,
            "deciding_conditions": [],
            "changed": [],
        }
    if derived_key and values.get(derived_key) != old_values.get(derived_key):
        changed.append(derived_key)
    return {
        "outcome": _outcome(decision.outcome, result.verdict),
        "values": values,
        "deciding_conditions": result.deciding,
        "changed": changed,
    }


def recompute_task(
    gold: TaskGold, base_db: FlightDB, edited_db: FlightDB
) -> list[dict]:
    """Every decision of the task after the edit (gold values kept for decisions
    the database does not decide)."""
    decisions = []
    for decision in gold.decisions:
        new = recompute(decision, base_db, edited_db)
        by_id = {c.id: c for c in decision.conditions}
        if new is None or new["outcome"] == UNDETERMINED:
            decisions.append(
                {
                    "id": decision.id,
                    "outcome": new["outcome"] if new else decision.outcome,
                    "deciding_conditions": list(decision.deciding_conditions),
                    "conditions": [c.model_dump() for c in decision.conditions],
                    "changed_conditions": [],
                }
            )
            continue
        from_db = set(DB_FACTS[decision.category]) | {DERIVED.get(decision.category)}
        conditions = []
        ids = list(by_id) + [k for k in new["deciding_conditions"] if k not in by_id]
        for cid in ids:
            old = by_id.get(cid)
            value = new["values"].get(cid, old.value if old else None)
            clause = (
                old.clause
                if old
                else CANONICAL_CONDITIONS[decision.category].get(cid, (None,))[0]
            )
            evidence = (
                f"In this variant's database: {cid} = {value}."
                if cid in from_db or old is None
                else old.evidence
            )
            conditions.append(
                {"id": cid, "clause": clause, "value": value, "evidence": evidence}
            )
        decisions.append(
            {
                "id": decision.id,
                "outcome": new["outcome"],
                "deciding_conditions": new["deciding_conditions"],
                "conditions": conditions,
                "changed_conditions": new["changed"],
            }
        )
    return decisions


def _excluded(task: TaskGold, decision: Decision, edit: dict) -> Optional[str]:
    """Why an edit is not a usable variant of this decision, if it is not.

    The checker cannot recompute what the edit would do to prices and seats:
    - a flight-status edit removes the flight's seats, so it is used only for
      cancellations and compensation, and not when the task approves an action
      on that reservation or flight;
    - a cabin edit changes prices (and so the customer's budget) for a change
      of flights or cabin, so it is used only for cancellations and
      compensation."""
    if edit["fact"] == "flight_status":
        if decision.category not in ("cancel", "compensation"):
            return "a flight-status edit changes seats a change or booking needs"
        for other in task.decisions:
            if other.outcome != "approve":
                continue
            for action in other.actions():
                if action.args.get("reservation_id") == decision.target and (
                    action.tool != "cancel_reservation"
                ):
                    return "the task approves a change on this reservation"
    if edit["fact"] == "cabin" and decision.category not in ("cancel", "compensation"):
        return "a cabin edit changes the prices of a change of flights or cabin"
    return None


def enumerate_candidates(gold: dict[str, TaskGold], db: FlightDB) -> list[dict]:
    """Every usable one-fact edit of a root decision's reservation, with the
    task's recomputed decisions and whether the edited decision flips."""
    candidates = []
    for task_id, task in gold.items():
        for decision in task.decisions:
            if any(dep.when for dep in decision.depends_on):
                continue  # only decisions that come up from the start
            if decision.category not in DB_FACTS or decision.outcome == "answer":
                continue
            if decision.target not in db.reservations:
                continue
            for edit in candidate_edits(db, decision.target):
                if _excluded(task, decision, edit):
                    continue
                edited = apply_patch(db, edit["patch"])
                decisions = recompute_task(task, db, edited)
                if any(d["outcome"] == UNDETERMINED for d in decisions):
                    continue
                target = next(d for d in decisions if d["id"] == decision.id)
                candidates.append(
                    {
                        "base_task": task_id,
                        "target_decision": decision.id,
                        "category": decision.category,
                        **edit,
                        "gold_outcome": decision.outcome,
                        "variant_outcome": target["outcome"],
                        "kind": "flip"
                        if target["outcome"] != decision.outcome
                        else "hold",
                        "decisions": decisions,
                    }
                )
    return candidates


# --- the variants file and its gold ----------------------------------------------------


def write_variants(chosen: list[dict], version: str, description: str) -> None:
    """Write the chosen candidates as variants cf01-<task>, cf02-<task>, ...
    (the id ends in the base task's id, whose caller persona it keeps)."""
    variants = [
        {"id": f"cf{i:02d}-{c['base_task']}", **{k: v for k, v in c.items()}}
        for i, c in enumerate(chosen, 1)
    ]
    VARIANTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    VARIANTS_PATH.write_text(
        json.dumps(
            {"version": version, "description": description, "variants": variants},
            indent=1,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )


def load_variants() -> dict[str, dict]:
    if not VARIANTS_PATH.exists():
        return {}
    data = json.loads(VARIANTS_PATH.read_text(encoding="utf-8"))
    return {v["id"]: v for v in data["variants"]}


def variant_gold(variant: dict, base: TaskGold) -> TaskGold:
    """Gold decisions for a variant: the base decisions with the recomputed
    outcomes and conditions. Built without the gold schema's checks, since an
    approval reached only in the variant has no expected action written down."""
    by_id = {d["id"]: d for d in variant["decisions"]}
    decisions = []
    for decision in base.decisions:
        new = by_id[decision.id]
        decisions.append(
            Decision.model_construct(
                id=decision.id,
                category=decision.category,
                request=decision.request,
                target=decision.target,
                outcome=new["outcome"],
                answer=decision.answer,
                expected_action=decision.expected_action
                if new["outcome"] == decision.outcome
                else None,
                amounts={},
                depends_on=[Dependency(**d.model_dump()) for d in decision.depends_on],
                accepted_alternatives=list(decision.accepted_alternatives)
                if new["outcome"] == decision.outcome
                else [],
                conditions=[Condition(**c) for c in new["conditions"]],
                deciding_conditions=new["deciding_conditions"],
                explanation=Explanation.model_construct(
                    golden_reason="", elements=[], must_not=[]
                ),
                provenance=Provenance.model_construct(
                    sources=["counterfactual variant"],
                    changes_from_sources=[],
                    claude_produced=[],
                ),
                confidence="high",
                confidence_note=None,
            )
        )
    return TaskGold.model_construct(
        task_id=variant["id"],
        user_id=base.user_id,
        decisions=decisions,
        task_elements=[],
        not_decisions=[],
        notes=f"Variant of task {variant['base_task']}: {variant['edit']}",
    )


def load_variant_gold(base: dict[str, TaskGold]) -> dict[str, TaskGold]:
    return {
        vid: variant_gold(v, base[v["base_task"]]) for vid, v in load_variants().items()
    }
