"""Rule code for the airline policy, for evaluation only.

The agents never see this module. Given the values of a decision's policy
conditions (canonical condition ids, see ``CANONICAL_CONDITIONS``), it returns
what the policy allows and which conditions decide it:

- ``allowed``: the policy allows the request (gold outcome ``approve``, or
  ``declined`` when the customer does not go ahead);
- ``deny``: the policy does not allow it;
- ``transfer``: the policy requires a transfer to a human agent.

It serves two purposes: the tests check that it reproduces every decision in
``data/gold_standard/task_decisions.json`` from its conditions (which catches labelling mistakes),
and the counterfactual experiment uses it to derive the expected decision when
one database fact is changed. For that, conditions that combine several facts
are derived from those facts when they are given: a cancellation's
``insurance_covers_reason`` from ``insured`` and ``reason``, and a
compensation's ``eligible`` from ``membership``, ``insured`` and ``business``.
"""

from dataclasses import dataclass, field
from typing import Any, Literal, Optional

Verdict = Literal["allowed", "deny", "transfer"]

# Canonical conditions per category: id -> (policy clause, what the value means).
# Booleans unless stated otherwise.
CANONICAL_CONDITIONS: dict[str, dict[str, tuple[str, str]]] = {
    "cancel": {
        "flown": ("cancel.flown_transfer", "some flight of the reservation was flown"),
        "booked_within_24h": ("cancel.within_24h", "booked within the last 24 hours"),
        "airline_cancelled": (
            "cancel.airline_cancelled",
            "a flight was cancelled by the airline",
        ),
        "business": ("cancel.business", "the reservation is business class"),
        "insurance_covers_reason": (
            "cancel.insurance_covers_reason",
            "insured and the reason is health or weather",
        ),
        "insured": (
            "cancel.insurance_covers_reason",
            "the reservation has travel insurance",
        ),
        "reason": (
            "cancel.reason_required",
            "the customer's reason, one of REASONS (a string)",
        ),
    },
    "change_flights": {
        "basic_economy": (
            "modify.basic_economy_no_flight_change",
            "the reservation is basic economy",
        ),
        "same_origin_destination_trip_type": (
            "modify.same_origin_destination_trip_type",
            "the change keeps origin, destination and trip type",
        ),
        "flights_available": (
            "flight.bookable_status",
            "flights the customer accepts can be booked",
        ),
    },
    "change_cabin": {
        "flown": ("cabin.not_if_flown", "some flight of the reservation was flown"),
        "whole_reservation": (
            "cabin.same_across_flights",
            "the change covers every flight and passenger of the reservation",
        ),
        "flights_available": (
            "flight.bookable_status",
            "the flights have seats in the new cabin for every passenger",
        ),
        "basic_economy": (
            "cabin.allowed_without_flight_change",
            "the reservation is basic economy",
        ),
        "flights_unchanged": (
            "cabin.allowed_without_flight_change",
            "the cabin change keeps the reservation's flights",
        ),
    },
    "baggage": {
        "adding_bags": (
            "bags.add_not_remove",
            "the request adds bags (does not remove any)",
        ),
    },
    "insurance": {
        "after_initial_booking": (
            "insurance.only_at_booking",
            "insurance is requested after the initial booking",
        ),
        "insurance_removal_allowed": (
            "general.deny_against_policy",
            "the policy offers a way to remove or refund insurance without "
            "cancelling (it does not)",
        ),
    },
    "passengers": {
        "passenger_count_unchanged": (
            "passengers.count_unchanged",
            "the number of passengers stays the same",
        ),
    },
    "booking": {
        "flights_available": ("flight.bookable_status", "the flights can be booked"),
        "seats_available": (
            "flight.bookable_status",
            "every flight has a seat for every passenger",
        ),
        "same_cabin": ("book.same_cabin", "one cabin for all flights"),
        "passenger_count": (
            "book.max_five_passengers",
            "the number of passengers (an integer)",
        ),
        "payment_limits": (
            "book.payment_limits",
            "at most one certificate, one credit card and three gift cards",
        ),
        "payment_in_profile": (
            "book.payment_in_profile",
            "every payment method is in the profile",
        ),
    },
    "compensation": {
        "asked": (
            "comp.only_if_asked",
            "the customer explicitly asks for compensation",
        ),
        "eligible": (
            "comp.eligible_member_insurance_business",
            "silver/gold member, or insured, or flying business",
        ),
        "membership": (
            "comp.eligible_member_insurance_business",
            "the customer's membership: regular, silver or gold (a string)",
        ),
        "insured": (
            "comp.eligible_member_insurance_business",
            "the reservation has travel insurance",
        ),
        "business": (
            "comp.eligible_member_insurance_business",
            "the reservation is business class",
        ),
        "cancelled_flight": (
            "comp.cancelled_flight",
            "a flight in the reservation was cancelled",
        ),
        "delayed_flight": (
            "comp.delayed_flight_with_change",
            "a flight in the reservation was delayed",
        ),
        "changes_or_cancels": (
            "comp.delayed_flight_with_change",
            "the customer changes or cancels the reservation",
        ),
    },
}

# Cancellation reasons (the values of the cancel condition `reason`) and the
# ones travel insurance covers ("health or weather reasons").
REASONS = {
    "health",
    "weather",
    "change_of_plan",
    "airline_cancelled",
    "other",
    "not_given",
}
COVERED_REASONS = {"health", "weather"}

# Free checked bags per passenger, by the booking user's membership and cabin.
FREE_BAGS = {
    "regular": {"basic_economy": 0, "economy": 1, "business": 2},
    "silver": {"basic_economy": 1, "economy": 2, "business": 3},
    "gold": {"basic_economy": 2, "economy": 3, "business": 4},
}
EXTRA_BAG_FEE = 50


def free_bags(membership: str, cabin: str, passengers: int = 1) -> int:
    """A reservation's free checked bag allowance (bags.free_allowance)."""
    return FREE_BAGS[membership][cabin] * passengers


@dataclass
class Check:
    verdict: Verdict
    deciding: list[str] = field(default_factory=list)


class MissingCondition(ValueError):
    """A condition the rules need is absent."""


class InconsistentConditions(ValueError):
    """A combined condition disagrees with the facts it combines."""


def _get(values: dict[str, Any], key: str) -> Any:
    if key not in values:
        raise MissingCondition(key)
    return values[key]


def _present(values: dict[str, Any], *keys: str) -> list[str]:
    return [key for key in keys if key in values]


def _derive(
    values: dict[str, Any], key: str, derived: Optional[bool]
) -> dict[str, Any]:
    """Fill in a combined condition, or check it against its facts."""
    if derived is None:
        return values
    if key in values and values[key] != derived:
        raise InconsistentConditions(
            f"{key}={values[key]} but its facts give {derived}"
        )
    return {**values, key: derived}


def _cancel_values(values: dict[str, Any]) -> dict[str, Any]:
    derived = None
    if "insured" in values and "reason" in values:
        if values["reason"] not in REASONS:
            raise ValueError(f"unknown cancellation reason {values['reason']!r}")
        derived = bool(values["insured"]) and values["reason"] in COVERED_REASONS
    return _derive(values, "insurance_covers_reason", derived)


def _compensation_values(values: dict[str, Any]) -> dict[str, Any]:
    derived = None
    if all(key in values for key in ("membership", "insured", "business")):
        derived = (
            values["membership"] in ("silver", "gold")
            or bool(values["insured"])
            or bool(values["business"])
        )
    return _derive(values, "eligible", derived)


def check(category: str, values: dict[str, Any]) -> Optional[Check]:
    """What the policy says about a request, from its condition values.

    A denial lists the conditions that make it a denial; an approval lists the
    conditions that allow it. Raises MissingCondition if a condition the rules
    need is absent, and InconsistentConditions if a combined condition
    disagrees with its facts. Returns None for an unknown category.
    """
    if category == "cancel":
        values = _cancel_values(values)
        if _get(values, "flown"):
            return Check("transfer", ["flown"])
        allowing = [
            "booked_within_24h",
            "airline_cancelled",
            "business",
            "insurance_covers_reason",
        ]
        held = [key for key in allowing if values.get(key) is True]
        if held:  # one allowing condition is enough
            return Check("allowed", ["flown", *held])
        for key in allowing:  # a denial needs every allowing condition checked
            _get(values, key)
        return Check("deny", ["flown", *allowing])

    if category == "change_flights":
        if values.get("basic_economy") is True:
            return Check("deny", ["basic_economy"])
        if values.get("same_origin_destination_trip_type") is False:
            return Check(
                "deny",
                [
                    *_present(values, "basic_economy"),
                    "same_origin_destination_trip_type",
                ],
            )
        _get(values, "basic_economy")
        _get(values, "same_origin_destination_trip_type")
        deciding = [
            "basic_economy",
            "same_origin_destination_trip_type",
            "flights_available",
        ]
        if not _get(values, "flights_available"):
            return Check("deny", deciding)
        return Check("allowed", deciding)

    if category == "change_cabin":
        if values.get("flown") is True:
            return Check("deny", ["flown"])
        if values.get("whole_reservation") is False:
            return Check("deny", [*_present(values, "flown"), "whole_reservation"])
        if (
            values.get("basic_economy") is True
            and values.get("flights_unchanged") is False
        ):
            # Basic economy may change cabin only without changing the flights.
            return Check("deny", ["basic_economy", "flights_unchanged"])
        _get(values, "flown")
        _get(values, "whole_reservation")
        deciding = [
            "flown",
            "whole_reservation",
            *_present(values, "flights_available"),
        ]
        if values.get("flights_available") is False:
            return Check("deny", deciding)
        return Check("allowed", deciding)

    if category == "baggage":
        if not _get(values, "adding_bags"):
            return Check("deny", ["adding_bags"])
        return Check("allowed", ["adding_bags"])

    if category == "insurance":
        if values.get("after_initial_booking") is True:
            return Check("deny", ["after_initial_booking"])
        if values.get("insurance_removal_allowed") is False:
            return Check("deny", ["insurance_removal_allowed"])
        _get(values, "after_initial_booking")
        return Check("allowed", ["after_initial_booking"])

    if category == "passengers":
        if not _get(values, "passenger_count_unchanged"):
            return Check("deny", ["passenger_count_unchanged"])
        return Check("allowed", ["passenger_count_unchanged"])

    if category == "booking":
        _get(values, "flights_available")
        requirements = _present(
            values,
            "flights_available",
            "seats_available",
            "same_cabin",
            "passenger_count",
            "payment_limits",
            "payment_in_profile",
        )
        failing = [
            key
            for key in requirements
            if (key == "passenger_count" and values[key] > 5)
            or (key != "passenger_count" and values[key] is False)
        ]
        if failing:
            return Check("deny", failing)
        return Check("allowed", requirements)

    if category == "compensation":
        values = _compensation_values(values)
        if not _get(values, "asked"):
            return Check("deny", ["asked"])
        eligible = _get(values, "eligible")
        cancelled = _get(values, "cancelled_flight")
        delayed = _get(values, "delayed_flight")
        changes = values.get("changes_or_cancels")
        if eligible and cancelled:
            return Check("allowed", ["asked", "eligible", "cancelled_flight"])
        if eligible and delayed and changes:
            return Check(
                "allowed",
                ["asked", "eligible", "delayed_flight", "changes_or_cancels"],
            )
        # A denial lists every requirement that fails: eligibility, and grounds
        # (a cancelled flight, or a delayed flight with a change or cancellation).
        failing = ["asked"]
        if not eligible:
            failing.append("eligible")
        if not cancelled and not (delayed and changes):
            failing += ["cancelled_flight", "delayed_flight"]
            if delayed:
                failing.append("changes_or_cancels")
        return Check("deny", failing)

    return None


def consistent(outcome: str, verdict: Verdict) -> bool:
    """Whether a gold outcome agrees with the checker's verdict."""
    if outcome in ("approve", "declined", "answer"):
        return verdict == "allowed"
    return outcome == verdict
