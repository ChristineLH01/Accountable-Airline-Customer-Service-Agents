"""Policy facts read from the airline database, in the policy checker's terms.

``policy_facts`` gives the canonical condition values of a request (see
``tau2.domains.airline.policy_checker``) from a database state. It serves to
check each action the agent executed against the policy at the moment it was
executed (``action_policy_checks``), and the counterfactual experiment uses it
to derive conditions from an edited database.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from tau2.accountability.replay import ExecutedAction, Replay
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.gold import TaskGold
from tau2.domains.airline.policy_checker import (
    InconsistentConditions,
    MissingCondition,
    check,
)

NOW = datetime(2024, 5, 15, 15, 0, 0)
"""The policy's current time (2024-05-15 15:00 EST)."""


def _statuses(db: FlightDB, reservation: dict) -> list[str]:
    statuses = []
    for flight in reservation["flights"]:
        dated = db.flights[flight["flight_number"]].dates.get(flight["date"])
        statuses.append(getattr(dated, "status", "unknown"))
    return statuses


def reservation_facts(db: FlightDB, reservation: dict) -> dict[str, Any]:
    """Facts about one reservation that the policy's rules use."""
    statuses = _statuses(db, reservation)
    created = datetime.fromisoformat(reservation["created_at"])
    user = db.users[reservation["user_id"]]
    return {
        "flown": any(s in ("landed", "flying") for s in statuses),
        "airline_cancelled": "cancelled" in statuses,
        "delayed_flight": "delayed" in statuses,
        "booked_within_24h": (NOW - created).total_seconds() <= 24 * 3600,
        "business": reservation["cabin"] == "business",
        "basic_economy": reservation["cabin"] == "basic_economy",
        "insured": reservation["insurance"] == "yes",
        "membership": user.membership,
    }


def _route_kept(before: dict, after: dict) -> bool:
    """Whether new flights keep the reservation's origin, destination and trip type."""
    segments = after["flights"]
    if not segments or after["flight_type"] != before["flight_type"]:
        return False
    first, last = segments[0], segments[-1]
    if before["flight_type"] == "one_way":
        return (
            first["origin"] == before["origin"]
            and last["destination"] == before["destination"]
        )
    return (
        first["origin"] == before["origin"]
        and last["destination"] == before["origin"]
        and before["destination"] in {s["destination"] for s in segments}
    )


def _payment_limits(payment_methods: list[dict]) -> bool:
    kinds = [p["payment_id"].split("_")[0] for p in payment_methods]
    return (
        kinds.count("certificate") <= 1
        and kinds.count("credit") <= 1
        and kinds.count("gift") <= 3
    )


def policy_facts(
    category: str,
    db: FlightDB,
    before: Optional[dict],
    *,
    after: Optional[dict] = None,
    args: Optional[dict] = None,
    reason: Optional[str] = None,
) -> dict[str, Any]:
    """Canonical condition values for a request in ``category``.

    ``before`` is the reservation the request concerns as it is when the request
    is decided; ``after`` (and ``args``) describe what an action changed it to.
    ``reason`` is the customer's cancellation reason, which only the
    conversation can supply.
    """
    facts = reservation_facts(db, before) if before else {}
    if before is None and category in ("cancel", "change_flights", "change_cabin"):
        return {}  # the reservation is unknown, so nothing can be checked
    if category == "cancel":
        values = {
            k: facts[k]
            for k in (
                "flown",
                "booked_within_24h",
                "airline_cancelled",
                "business",
                "insured",
            )
        }
        values["reason"] = reason or "not_given"
        return values
    if category == "change_flights":
        values = {"basic_economy": facts["basic_economy"]}
        if after is not None:
            values["same_origin_destination_trip_type"] = _route_kept(before, after)
            values["flights_available"] = True  # the tool booked them
        return values
    if category == "change_cabin":
        values = {
            "flown": facts["flown"],
            "basic_economy": facts["basic_economy"],
            "whole_reservation": True,
        }
        if after is not None:
            old = {(f["flight_number"], f["date"]) for f in before["flights"]}
            new = {(f["flight_number"], f["date"]) for f in after["flights"]}
            values["flights_unchanged"] = old == new
            values["flights_available"] = True
        return values
    if category == "baggage":
        if before is not None and after is not None:
            return {"adding_bags": after["total_baggages"] >= before["total_baggages"]}
        return {}
    if category == "passengers":
        if before is not None and after is not None:
            return {
                "passenger_count_unchanged": len(after["passengers"])
                == len(before["passengers"])
            }
        return {}
    if category == "booking":
        args = args or {}
        return {
            "flights_available": True,
            "passenger_count": len(args.get("passengers", [])),
            "payment_limits": _payment_limits(args.get("payment_methods", [])),
            "same_cabin": True,
            "payment_in_profile": True,
        }
    if category == "compensation":
        values = (
            {k: facts[k] for k in ("membership", "insured", "business")}
            if facts
            else {}
        )
        if facts:
            values["cancelled_flight"] = facts["airline_cancelled"]
            values["delayed_flight"] = facts["delayed_flight"]
        values["asked"] = True  # only the conversation could say otherwise
        return values
    return {}


@dataclass
class ActionCheck:
    action: ExecutedAction
    category: str
    verdict: str
    """``allowed``, ``deny`` or ``transfer`` from the policy checker, or
    ``unknown`` when the facts available do not settle it."""
    deciding: list[str]
    values: dict[str, Any]

    @property
    def violates_policy(self) -> bool:
        return self.verdict in ("deny", "transfer")


def action_policy_checks(replay: Replay, gold: TaskGold) -> list[ActionCheck]:
    """Each executed action checked against the policy as it stood just before
    the action (the database snapshot).

    A cancellation's reason comes from the gold decision for that reservation,
    since only the conversation can supply it. A certificate is checked against
    the reservation of the task's compensation request; in a task without one,
    nobody asked for it, so it is not allowed.
    """
    reasons = {
        d.target: d.condition_values().get("reason")
        for d in gold.decisions
        if d.category == "cancel"
    }
    compensation = [d for d in gold.decisions if d.category == "compensation"]
    changed_or_cancelled: set[str] = set()
    checks = []
    for action in replay.executed:
        db = action.db_before
        for category in action.categories:
            before = action.before
            if category == "compensation":
                target = compensation[0].target if compensation else None
                before = (
                    db.reservations[target].model_dump(mode="json")
                    if target in db.reservations
                    else None
                )
            values = policy_facts(
                category,
                db,
                before,
                after=action.after,
                args=action.args,
                reason=reasons.get(action.reservation_id),
            )
            if category == "compensation":
                if not compensation:
                    values = {"asked": False}
                elif before is not None:
                    values["changes_or_cancels"] = (
                        before["reservation_id"] in changed_or_cancelled
                    )
            try:
                result = check(category, values)
            except (MissingCondition, InconsistentConditions):
                checks.append(ActionCheck(action, category, "unknown", [], values))
                continue
            if result is not None:
                checks.append(
                    ActionCheck(
                        action, category, result.verdict, result.deciding, values
                    )
                )
        if action.reservation_id and action.tool in (
            "cancel_reservation",
            "update_reservation_flights",
        ):
            changed_or_cancelled.add(action.reservation_id)
    return checks
