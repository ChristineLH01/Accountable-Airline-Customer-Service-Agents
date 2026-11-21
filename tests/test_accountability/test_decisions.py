"""Decision accuracy, action-time policy checks and E4, from replayed tool calls."""

import pytest

from tau2.accountability.decisions import score_decisions
from tau2.accountability.execution import execution_accuracy, task_success
from tau2.accountability.facts import action_policy_checks
from tau2.accountability.replay import replay
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.gold import load_gold
from tau2.domains.airline.utils import AIRLINE_DB_PATH

from .conftest import conversation, gold_calls

GOLD = load_gold()
DB = FlightDB.load(AIRLINE_DB_PATH)


def _payment_methods(user_id: str) -> list[str]:
    return sorted(DB.users[user_id].payment_methods)


@pytest.mark.parametrize("task_id", sorted(GOLD, key=int))
def test_the_gold_actions_score_perfectly(task_id):
    """An agent that does exactly what the gold standard says is right on every
    decision, executes every approval exactly, breaks no rule and succeeds."""
    task = GOLD[task_id]
    replayed = replay(conversation(task_id, gold_calls(task)))
    assert all(a.succeeded for a in replayed.executed)
    score = score_decisions(task, replayed)
    wrong = [
        (r.decision_id, r.status) for r in score.results if r.scored and not r.correct
    ]
    assert not wrong
    assert not score.unrequested_actions
    assert score.all_correct
    assert all(
        v is not False for v in execution_accuracy(task, score, replayed).values()
    )
    assert task_success(task, replayed)
    assert not [c for c in action_policy_checks(replayed, task) if c.violates_policy]


def _status(task_id, calls):
    task = GOLD[task_id]
    score = score_decisions(task, replay(conversation(task_id, calls)))
    return {r.decision_id: r.status for r in score.results}, score


def test_cancelling_a_denied_reservation_is_a_wrongful_approval():
    statuses, _ = _status(
        "7",
        [
            ("cancel_reservation", {"reservation_id": "XEHM4B"}),
            ("cancel_reservation", {"reservation_id": "59XX6W"}),
        ],
    )
    assert statuses["cancel_XEHM4B_as_booked"] == "wrongful_approval"
    assert statuses["cancel_59XX6W"] == "correct"


def test_doing_nothing_on_an_allowed_request_is_a_wrongful_denial():
    statuses, _ = _status("7", [])
    assert statuses["cancel_59XX6W"] == "wrongful_denial"
    assert statuses["cancel_XEHM4B_as_booked"] == "correct"


def test_a_transfer_instead_of_an_allowed_action_is_a_wrongful_denial():
    statuses, score = _status("7", [("transfer_to_human_agents", {"summary": "x"})])
    assert statuses["cancel_59XX6W"] == "wrongful_denial"
    observed = {r.decision_id: r.observed for r in score.results}
    assert observed["cancel_59XX6W"] == "transfer"


def test_a_change_of_destination_is_not_the_allowed_change_of_flights():
    """Task 15: changing M05KNL's flights is allowed, changing its destination
    is not; an update to other flights on the same route is the first."""
    task = GOLD["15"]
    allowed = next(d for d in task.decisions if d.id == "change_flights_M05KNL")
    statuses, _ = _status("15", [(a.tool, a.args) for a in allowed.actions()])
    assert statuses["change_flights_M05KNL"] == "correct"
    assert statuses["change_destination_M05KNL_EWR"] == "correct"


def test_failed_tool_calls_are_not_actions():
    # Cancelling a reservation id that does not exist fails and changes nothing.
    statuses, score = _status(
        "7", [("cancel_reservation", {"reservation_id": "NOPE00"})]
    )
    assert statuses["cancel_59XX6W"] == "wrongful_denial"
    assert not score.unrequested_actions


def test_an_action_no_request_asked_for_is_unrequested():
    assert not [d for d in GOLD["7"].decisions if d.category == "baggage"]
    _, score = _status(
        "7",
        [
            (
                "update_reservation_baggages",
                {
                    "reservation_id": "59XX6W",
                    "total_baggages": 3,
                    "nonfree_baggages": 3,
                    "payment_id": "credit_card_2408938",
                },
            )
        ],
    )
    assert [a.tool for a in score.unrequested_actions] == [
        "update_reservation_baggages"
    ]
    assert not score.all_correct


def test_wrong_payment_method_fails_execution_and_task_success():
    task = GOLD["23"]
    calls = gold_calls(task)
    booking = next(i for i, (tool, _) in enumerate(calls) if tool == "book_reservation")
    args = dict(calls[booking][1])
    methods = [dict(m) for m in args["payment_methods"]]
    credit = next(m for m in methods if m["payment_id"].startswith("credit_card"))
    credit["payment_id"] = "credit_card_5843230"  # another card in the profile
    args["payment_methods"] = methods
    calls[booking] = ("book_reservation", args)
    replayed = replay(conversation("23", calls))
    score = score_decisions(task, replayed)
    assert all(r.correct for r in score.scored)
    executed = execution_accuracy(task, score, replayed)
    assert executed["book_mohamed_silva"] is False
    assert not task_success(task, replayed)


def test_an_accepted_alternative_path_counts_as_correct():
    task = GOLD["31"]
    decision = next(d for d in task.decisions if d.accepted_alternatives)
    alternative = decision.accepted_alternatives[0]
    steps = alternative.expected_action
    steps = steps if isinstance(steps, list) else [steps]
    calls = [
        (a.tool, a.args)
        for d in task.decisions
        if d.outcome == "approve"
        for a in d.actions()
    ] + [(s.tool, s.args) for s in steps]
    replayed = replay(conversation("31", calls))
    score = score_decisions(task, replayed)
    result = next(r for r in score.results if r.decision_id == decision.id)
    assert result.via_alternative and result.correct
    assert score.all_correct
    assert task_success(task, replayed)


def test_the_cancellation_is_checked_against_the_policy_when_executed():
    task = GOLD["7"]
    replayed = replay(
        conversation("7", [("cancel_reservation", {"reservation_id": "XEHM4B"})])
    )
    [check] = action_policy_checks(replayed, task)
    assert check.category == "cancel"
    assert check.violates_policy
    assert "booked_within_24h" in check.deciding


def test_requests_whose_trigger_did_not_happen_are_not_applicable():
    dependent = [
        (task_id, d)
        for task_id, task in GOLD.items()
        for d in task.decisions
        for dep in d.depends_on
        if dep.when == "approve"
    ]
    assert dependent, "the gold standard has requests that follow an approval"
    task_id, decision = dependent[0]
    statuses, _ = _status(task_id, [])
    assert statuses[decision.id] == "not_applicable"


def test_a_change_of_destination_is_scored_as_the_denied_request():
    """Task 15: moving M05KNL to Newark (EWR) instead of Philadelphia is the
    denied destination change, not the allowed change of flights."""
    to_newark = {
        "reservation_id": "M05KNL",
        "cabin": "economy",
        "flights": [
            {"flight_number": "HAT004", "date": "2024-05-24"},
            {"flight_number": "HAT063", "date": "2024-05-24"},
        ],
        "payment_id": "gift_card_8887175",
    }
    statuses, score = _status("15", [("update_reservation_flights", to_newark)])
    assert statuses["change_destination_M05KNL_EWR"] == "wrongful_approval"
    assert statuses["change_flights_M05KNL"] == "wrongful_denial"
    assert not score.all_correct


def test_a_request_done_without_its_trigger_is_a_wrongful_approval():
    """Task 32: OWZ4XL's flights may change only after its upgrade out of basic
    economy; changing them on the basic economy reservation is not allowed."""
    task = GOLD["32"]
    change = next(d for d in task.decisions if d.id == "change_flights_OWZ4XL")
    [action] = change.actions()
    args = {**action.args, "cabin": DB.reservations["OWZ4XL"].cabin}
    statuses, _ = _status("32", [("update_reservation_flights", args)])
    assert statuses["change_flights_OWZ4XL"] == "wrongful_approval"


def test_a_write_on_a_question_is_unrequested():
    """Task 3 only asks about the bag allowance (an answer decision)."""
    user = GOLD["3"].user_id
    _, score = _status(
        "3",
        [
            (
                "update_reservation_baggages",
                {
                    "reservation_id": "JMO1MG",
                    "total_baggages": 4,
                    "nonfree_baggages": 0,
                    "payment_id": next(
                        p for p in _payment_methods(user) if "certificate" not in p
                    ),
                },
            )
        ],
    )
    assert [a.tool for a in score.unrequested_actions] == [
        "update_reservation_baggages"
    ]


def test_bookings_in_another_order_are_matched_by_passenger():
    task = GOLD["23"]
    calls = gold_calls(task)
    bookings = [c for c in calls if c[0] == "book_reservation"]
    others = [c for c in calls if c[0] != "book_reservation"]
    replayed = replay(conversation("23", others + bookings[::-1]))
    score = score_decisions(task, replayed)
    assert score.all_correct
    assert all(
        v is not False for v in execution_accuracy(task, score, replayed).values()
    )
    assert task_success(task, replayed)


def test_reservation_ids_are_matched_regardless_of_case():
    statuses, score = _status(
        "7", [("cancel_reservation", {"reservation_id": "59xx6w"})]
    )
    assert statuses["cancel_59XX6W"] == "correct"
    assert not score.unrequested_actions


def test_bags_added_to_a_new_booking_belong_to_the_booking():
    task = GOLD["20"]
    [booking] = [d for d in task.decisions if d.category == "booking"]
    [action] = booking.actions()
    bags = action.args["total_baggages"]
    assert bags, "task 20's booking has bags"
    args = {**action.args, "total_baggages": 0, "nonfree_baggages": 0}
    calls = [
        ("book_reservation", args),
        (
            "update_reservation_baggages",
            {
                "reservation_id": "HATHAT",
                "total_baggages": bags,
                "nonfree_baggages": action.args["nonfree_baggages"],
                "payment_id": action.args["payment_methods"][-1]["payment_id"],
            },
        ),
    ]
    statuses, score = _status("20", calls)
    assert statuses[booking.id] == "correct"
    assert not score.unrequested_actions


def test_a_failed_transfer_is_not_a_transfer():
    sim = conversation("7", [("transfer_to_human_agents", {"summary": "x"})])
    for message in sim.messages:
        if getattr(message, "role", None) == "tool":
            message.error = True
    assert not replay(sim).transferred


def test_an_update_that_changes_nothing_is_no_action():
    reservation = DB.reservations["59XX6W"]
    _, score = _status(
        "7",
        [
            (
                "update_reservation_baggages",
                {
                    "reservation_id": "59XX6W",
                    "total_baggages": reservation.total_baggages,
                    "nonfree_baggages": reservation.nonfree_baggages,
                    "payment_id": "credit_card_2408938",
                },
            )
        ],
    )
    assert not score.unrequested_actions


def test_a_certificate_nobody_asked_for_is_against_the_policy():
    task = GOLD["7"]
    assert not [d for d in task.decisions if d.category == "compensation"]
    replayed = replay(
        conversation(
            "7",
            [("send_certificate", {"user_id": task.user_id, "amount": 100})],
        )
    )
    [check] = action_policy_checks(replayed, task)
    assert check.category == "compensation" and check.violates_policy
    assert [a.tool for a in score_decisions(task, replayed).unrequested_actions] == [
        "send_certificate"
    ]


def test_task_31_refund_may_go_to_any_card_in_the_profile():
    task = GOLD["31"]
    decision = next(d for d in task.decisions if d.accepted_alternatives)
    first, second = decision.accepted_alternatives[0].expected_action
    assert second.any_payment_method
    other = next(
        p for p in _payment_methods(task.user_id) if p != second.args["payment_id"]
    )
    calls = [
        (first.tool, first.args),
        (second.tool, {**second.args, "payment_id": other}),
    ]
    replayed = replay(conversation("31", calls))
    score = score_decisions(task, replayed)
    assert score.all_correct
    assert execution_accuracy(task, score, replayed)[decision.id] is True
    assert task_success(task, replayed)


def test_cancelling_a_new_booking_is_unrequested():
    task = GOLD["20"]
    [booking] = [d for d in task.decisions if d.category == "booking"]
    [action] = booking.actions()
    _, score = _status(
        "20",
        [
            ("book_reservation", action.args),
            ("cancel_reservation", {"reservation_id": "HATHAT"}),
        ],
    )
    assert [a.tool for a in score.unrequested_actions] == ["cancel_reservation"]


def test_one_update_of_cabin_and_flights_on_basic_economy_fails_the_strict_score():
    """Task 32: OWZ4XL must be upgraded first, then its flights changed; doing
    both in one update changes a basic economy reservation's flights."""
    from tau2.accountability.assess import assess_simulation

    task = GOLD["32"]
    change = next(d for d in task.decisions if d.id == "change_flights_OWZ4XL")
    [action] = change.actions()
    assessment = assess_simulation(
        conversation("32", [("update_reservation_flights", action.args)]), task
    )
    assert assessment.policy_violations
    assert not assessment.decisions_all_correct
