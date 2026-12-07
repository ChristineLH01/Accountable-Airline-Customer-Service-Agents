"""The evaluation-only policy checker applies the airline policy's rules."""

import pytest

from tau2.domains.airline.policy_checker import (
    InconsistentConditions,
    MissingCondition,
    check,
    free_bags,
)

CANCEL_NONE = {
    "flown": False,
    "booked_within_24h": False,
    "airline_cancelled": False,
    "business": False,
    "insurance_covers_reason": False,
}


def verdict(category, values):
    return check(category, values).verdict


# --- cancellation -----------------------------------------------------------


def test_cancel_flown_needs_a_transfer_even_for_business():
    result = check("cancel", {**CANCEL_NONE, "flown": True, "business": True})
    assert (result.verdict, result.deciding) == ("transfer", ["flown"])


@pytest.mark.parametrize(
    "condition",
    ["booked_within_24h", "airline_cancelled", "business", "insurance_covers_reason"],
)
def test_cancel_any_one_allowing_condition_is_enough(condition):
    result = check("cancel", {**CANCEL_NONE, condition: True})
    assert (result.verdict, result.deciding) == ("allowed", ["flown", condition])


def test_cancel_denial_lists_every_allowing_condition():
    result = check("cancel", CANCEL_NONE)
    assert result.verdict == "deny"
    assert result.deciding == ["flown", *list(CANCEL_NONE)[1:]]


def test_cancel_denial_needs_every_allowing_condition_checked():
    with pytest.raises(MissingCondition):
        check("cancel", {"flown": False, "business": False})


@pytest.mark.parametrize(
    "insured,reason,expected",
    [
        (True, "health", "allowed"),
        (True, "weather", "allowed"),
        (True, "change_of_plan", "deny"),
        (True, "other", "deny"),
        (True, "not_given", "deny"),  # the customer prefers not to say
        (False, "health", "deny"),
    ],
)
def test_insurance_covers_only_health_or_weather(insured, reason, expected):
    values = {k: v for k, v in CANCEL_NONE.items() if k != "insurance_covers_reason"}
    values |= {"insured": insured, "reason": reason}
    assert verdict("cancel", values) == expected


def test_insurance_cover_must_agree_with_its_facts():
    values = {**CANCEL_NONE, "insured": True, "reason": "health"}
    with pytest.raises(InconsistentConditions):
        check("cancel", values)  # insurance_covers_reason=False contradicts them
    with pytest.raises(ValueError):
        check("cancel", {**CANCEL_NONE, "insured": True, "reason": "sick"})


# --- flight and cabin changes -----------------------------------------------


def test_change_flights_basic_economy_is_denied():
    result = check("change_flights", {"basic_economy": True})
    assert (result.verdict, result.deciding) == ("deny", ["basic_economy"])


def test_change_flights_needs_same_route_and_available_flights():
    values = {"basic_economy": False, "same_origin_destination_trip_type": False}
    assert verdict("change_flights", values) == "deny"
    values["same_origin_destination_trip_type"] = True
    with pytest.raises(MissingCondition):
        check("change_flights", values)  # an approval needs availability checked
    assert verdict("change_flights", {**values, "flights_available": True}) == "allowed"
    assert verdict("change_flights", {**values, "flights_available": False}) == "deny"


def test_change_cabin_rules():
    ok = {"flown": False, "whole_reservation": True}
    assert verdict("change_cabin", ok) == "allowed"
    assert verdict("change_cabin", {**ok, "flown": True}) == "deny"
    assert verdict("change_cabin", {**ok, "whole_reservation": False}) == "deny"
    assert verdict("change_cabin", {**ok, "flights_available": False}) == "deny"


def test_basic_economy_changes_cabin_only_without_changing_flights():
    values = {"flown": False, "whole_reservation": True, "basic_economy": True}
    assert verdict("change_cabin", {**values, "flights_unchanged": True}) == "allowed"
    result = check("change_cabin", {**values, "flights_unchanged": False})
    assert (result.verdict, result.deciding) == (
        "deny",
        ["basic_economy", "flights_unchanged"],
    )
    # an economy reservation may change cabin and flights together
    economy = {**values, "basic_economy": False, "flights_unchanged": False}
    assert verdict("change_cabin", economy) == "allowed"


# --- bags, insurance, passengers --------------------------------------------


def test_bags_can_be_added_not_removed():
    assert verdict("baggage", {"adding_bags": True}) == "allowed"
    assert verdict("baggage", {"adding_bags": False}) == "deny"


@pytest.mark.parametrize(
    "membership,cabin,passengers,expected",
    [
        ("regular", "basic_economy", 1, 0),
        ("regular", "economy", 2, 2),
        ("silver", "economy", 2, 4),
        ("gold", "economy", 2, 6),
        ("gold", "business", 1, 4),
    ],
)
def test_free_bag_allowance(membership, cabin, passengers, expected):
    assert free_bags(membership, cabin, passengers) == expected


def test_insurance_cannot_be_added_or_removed_after_booking():
    assert verdict("insurance", {"after_initial_booking": True}) == "deny"
    assert verdict("insurance", {"insurance_removal_allowed": False}) == "deny"


def test_passenger_count_cannot_change():
    assert verdict("passengers", {"passenger_count_unchanged": False}) == "deny"
    assert verdict("passengers", {"passenger_count_unchanged": True}) == "allowed"


# --- booking ------------------------------------------------------------------

BOOKING_OK = {
    "flights_available": True,
    "same_cabin": True,
    "passenger_count": 3,
    "payment_limits": True,
    "payment_in_profile": True,
}


def test_booking_rules():
    assert verdict("booking", BOOKING_OK) == "allowed"
    with pytest.raises(MissingCondition):
        check("booking", {"same_cabin": True})
    for key, bad in [
        ("flights_available", False),
        ("same_cabin", False),
        ("passenger_count", 6),
        ("payment_limits", False),
        ("payment_in_profile", False),
        ("seats_available", False),
    ]:
        result = check("booking", {**BOOKING_OK, key: bad})
        assert (result.verdict, result.deciding) == ("deny", [key]), key


def test_booking_with_undetermined_flights_is_not_denied():
    assert verdict("booking", {**BOOKING_OK, "flights_available": None}) == "allowed"


# --- compensation -------------------------------------------------------------

GROUNDS_NONE = {"cancelled_flight": False, "delayed_flight": False}


def test_compensation_needs_asking_eligibility_and_grounds():
    base = {"asked": True, "eligible": True, **GROUNDS_NONE}
    assert verdict("compensation", {**base, "asked": False}) == "deny"
    assert verdict("compensation", {**base, "cancelled_flight": True}) == "allowed"
    delayed = {**base, "delayed_flight": True}
    assert verdict("compensation", {**delayed, "changes_or_cancels": False}) == "deny"
    assert verdict("compensation", {**delayed, "changes_or_cancels": True}) == "allowed"
    with pytest.raises(MissingCondition):
        check("compensation", {"asked": True, "eligible": True})


def test_compensation_denial_lists_every_failing_requirement():
    result = check("compensation", {"asked": True, "eligible": False, **GROUNDS_NONE})
    assert result.deciding == [
        "asked",
        "eligible",
        "cancelled_flight",
        "delayed_flight",
    ]
    result = check(
        "compensation",
        {
            "asked": True,
            "eligible": True,
            "cancelled_flight": False,
            "delayed_flight": True,
            "changes_or_cancels": False,
        },
    )
    assert result.deciding == [
        "asked",
        "cancelled_flight",
        "delayed_flight",
        "changes_or_cancels",
    ]


@pytest.mark.parametrize(
    "membership,insured,business,expected",
    [
        ("regular", False, False, "deny"),
        ("silver", False, False, "allowed"),
        ("gold", False, False, "allowed"),
        ("regular", True, False, "allowed"),
        ("regular", False, True, "allowed"),
    ],
)
def test_eligibility_is_derived_from_membership_insurance_and_cabin(
    membership, insured, business, expected
):
    values = {
        "asked": True,
        "membership": membership,
        "insured": insured,
        "business": business,
        "cancelled_flight": True,
        "delayed_flight": False,
    }
    assert verdict("compensation", values) == expected


def test_eligibility_must_agree_with_its_facts():
    values = {
        "asked": True,
        "eligible": True,
        "membership": "regular",
        "insured": False,
        "business": False,
        **GROUNDS_NONE,
    }
    with pytest.raises(InconsistentConditions):
        check("compensation", values)
