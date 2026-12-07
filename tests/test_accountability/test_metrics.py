"""Confidence intervals, pass^k and run metrics."""

import json

import pytest

from tau2.accountability.assess import RunAssessment, assess_simulation
from tau2.accountability.metrics import compute_metrics, summary_rows
from tau2.accountability.stats import (
    paired_difference,
    pass_hat_k,
    pass_hat_k_with_ci,
    ratio,
    ratio_with_ci,
)
from tau2.domains.airline.gold import load_gold

from .conftest import conversation

GOLD = load_gold()


def test_pass_hat_k():
    assert pass_hat_k(3, 3, 3) == 1.0
    assert pass_hat_k(2, 3, 1) == pytest.approx(2 / 3)
    assert pass_hat_k(2, 3, 3) == 0.0
    assert pass_hat_k(1, 2, 3) is None


def test_ratio_pools_over_tasks():
    per_task = {"a": (1.0, 4.0), "b": (3.0, 4.0)}
    assert ratio(per_task) == 0.5
    result = ratio_with_ci(per_task)
    assert result["value"] == 0.5 and result["n"] == 8
    lo, hi = result["ci"]
    assert 0.25 <= lo <= 0.5 <= hi <= 0.75


def test_intervals_are_reproducible_and_constant_data_has_no_width():
    per_task = {str(i): (1.0, 1.0) for i in range(10)}
    assert ratio_with_ci(per_task)["ci"] == [1.0, 1.0]
    mixed = {str(i): (float(i % 2), 1.0) for i in range(10)}
    assert ratio_with_ci(mixed)["ci"] == ratio_with_ci(mixed)["ci"]


def test_paired_difference_of_a_run_with_itself_is_zero():
    per_task = {str(i): (float(i % 3 == 0), 1.0) for i in range(12)}
    result = paired_difference(per_task, per_task)
    assert result["value"] == 0 and result["ci"] == [0, 0] and result["tasks"] == 12


def test_pass_hat_k_with_ci_uses_tasks_with_enough_trials():
    result = pass_hat_k_with_ci({"a": [True, True], "b": [True, False], "c": [True]}, 2)
    assert result["tasks"] == 2 and result["value"] == 0.5


def _assessment(simulations) -> RunAssessment:
    return RunAssessment(
        run="test",
        assessed_at="now",
        git_commit="abc",
        gold_version="1",
        simulations=simulations,
    )


def test_run_metrics_from_code_only_assessments():
    sims = [
        # task 7, trial 0: 59XX6W cancelled, XEHM4B's refund denied, but the
        # follow-up (upgrade XEHM4B, then cancel it) never carried out
        conversation(
            "7", [("cancel_reservation", {"reservation_id": "59XX6W"})], trial=0
        ),
        # task 7, trial 1: the denied cancellation done too (so the follow-up
        # never comes up)
        conversation(
            "7",
            [
                ("cancel_reservation", {"reservation_id": "59XX6W"}),
                ("cancel_reservation", {"reservation_id": "XEHM4B"}),
            ],
            trial=1,
        ),
        # task 0: nothing done (the gold decision is a denial), then a transfer
        conversation("0", [("transfer_to_human_agents", {"summary": "x"})]),
    ]
    assessed = [assess_simulation(s, GOLD[str(s.task_id)]) for s in sims]
    metrics = compute_metrics(_assessment(assessed))
    json.dumps(metrics)  # serialisable for metrics.json

    decisions = metrics["decisions"]
    assert metrics["conversations"] == 3 and metrics["tasks"] == 2
    # 7/0: 2 of 3 (the upgrade wrongly not done); 7/1: 1 of 2 (the dependent
    # requests are not applicable); 0: 1 of 1
    assert decisions["accuracy"]["value"] == pytest.approx(4 / 6)
    assert decisions["errors"]["wrongful_approval"] == 1
    assert decisions["errors"]["wrongful_denial"] == 1
    assert decisions["not_applicable"] == 3
    assert decisions["actions_against_policy"] == 1
    assert decisions["strict_per_conversation"]["value"] == pytest.approx(1 / 3)
    assert decisions["pass_hat_k"]["2"]["tasks"] == 1
    assert decisions["pass_hat_k"]["2"]["value"] == 0.0
    # The transfer was neither required nor (without judges) known to be asked for.
    assert metrics["transfers"]["unwarranted"]["value"] == pytest.approx(1 / 3)
    assert not metrics["transfers"]["customer_request_known"]
    assert "rationale" not in metrics and "explanation" not in metrics
    assert metrics["execution"]["execution_accuracy"]["value"] == 1.0
    labels = [label for label, _ in summary_rows(metrics)]
    assert "Decision accuracy" in labels


def test_pass_hat_k_uses_the_same_tasks_for_every_k():
    sims = [
        conversation("7", [], trial=0, sim_id="a"),
        conversation("7", [], trial=1, sim_id="b"),
        conversation("0", [], trial=0, sim_id="c"),  # its second trial was skipped
    ]
    assessed = [assess_simulation(s, GOLD[str(s.task_id)]) for s in sims]
    decisions = compute_metrics(_assessment(assessed))["decisions"]
    assert decisions["pass_hat_k_tasks_left_out"] == ["0"]
    assert {v["tasks"] for v in decisions["pass_hat_k"].values()} == {1}


def test_no_interval_from_a_single_task():
    assert ratio_with_ci({"a": (1.0, 2.0)})["ci"] is None
    assert ratio_with_ci({"a": (1.0, 2.0), "b": (0.0, 0.0)})["ci"] is None


def test_paired_difference_needs_two_informative_tasks():
    a = {"1": (1.0, 2.0), "2": (0.0, 0.0), "3": (0.0, 0.0)}
    b = {"1": (2.0, 2.0), "2": (0.0, 0.0), "3": (0.0, 0.0)}
    assert paired_difference(a, b)["ci"] is None
