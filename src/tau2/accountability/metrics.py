"""Run-level metrics from an assessment, with 95% confidence intervals.

Every ratio is pooled over conversations (e.g. correct decisions / scored
decisions) and its interval resamples tasks (``stats``). The main numbers:

- decision accuracy (share of scored decisions correct) and the strict
  per-conversation score with pass^k;
- rationale accuracy (share of deciding policy conditions checked correctly);
- explanation accuracy (share of requests explained correctly);
- unwarranted transfers (share of conversations);
- E4: execution accuracy and task success;
- the agent's cost and generation time.
"""

from collections import defaultdict
from typing import Callable, Optional

from tau2.accountability.assess import RunAssessment, SimulationAssessment
from tau2.accountability.stats import PerTask, pass_hat_k_with_ci, ratio_with_ci

ERROR_STATUSES = ("wrongful_approval", "wrongful_denial", "missed_transfer")


def per_task(
    simulations: list[SimulationAssessment],
    count: Callable[[SimulationAssessment], tuple[float, float]],
) -> PerTask:
    """Sum ``(numerator, denominator)`` over each task's conversations."""
    sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for simulation in simulations:
        num, den = count(simulation)
        sums[simulation.task_id][0] += num
        sums[simulation.task_id][1] += den
    return {t: (n, d) for t, (n, d) in sums.items()}


def _decisions(simulation, category: Optional[str] = None):
    return [
        d
        for d in simulation.decisions
        if d.scored and (category is None or d.category == category)
    ]


def decision_counts(category: Optional[str] = None):
    def count(simulation: SimulationAssessment) -> tuple[float, float]:
        decisions = _decisions(simulation, category)
        return sum(d.status == "correct" for d in decisions), len(decisions)

    return count


def strict_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    return float(simulation.decisions_all_correct), 1.0


def rationale_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    graded = [d.rationale for d in simulation.decisions if d.rationale]
    return sum(r.correct for r in graded), sum(len(r.conditions) for r in graded)


def rationale_decision_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    graded = [d.rationale for d in simulation.decisions if d.rationale]
    return sum(r.all_correct for r in graded), len(graded)


def explanation_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    graded = [d.explanation for d in simulation.decisions if d.explanation]
    return sum(e.passed for e in graded), len(graded)


def unwarranted_transfer_counts(
    simulation: SimulationAssessment,
) -> tuple[float, float]:
    return float(simulation.transfer.unwarranted), 1.0


def execution_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    checked = [d.execution for d in simulation.decisions if d.execution is not None]
    return sum(checked), len(checked)


def task_success_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    if simulation.task_success is None:
        return 0.0, 0.0
    return float(simulation.task_success), 1.0


def outcome_counts(outcome: str):
    """Decision accuracy on the decisions whose gold outcome is ``outcome`` (for
    ``deny``: the share of correct denials kept)."""

    def count(simulation: SimulationAssessment) -> tuple[float, float]:
        decisions = [
            d for d in simulation.decisions if d.scored and d.gold_outcome == outcome
        ]
        return sum(d.status == "correct" for d in decisions), len(decisions)

    return count


def variant_counts(kind: str):
    """Decision accuracy on a counterfactual variant's edited decision, for
    variants whose decision should flip (or hold)."""

    def count(simulation: SimulationAssessment) -> tuple[float, float]:
        variant = simulation.variant
        if not variant or variant["kind"] != kind:
            return 0.0, 0.0
        target = next(
            (
                d
                for d in simulation.decisions
                if d.decision_id == variant["target_decision"]
            ),
            None,
        )
        if target is None or not target.scored:
            return 0.0, 0.0
        return float(target.status == "correct"), 1.0

    return count


def changed_condition_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    """Of a variant's changed deciding conditions, how many the rationale judge
    found checked correctly (did the agent notice the changed fact?)."""
    variant = simulation.variant
    if not variant or not simulation.judged:
        return 0.0, 0.0
    target = next(
        (
            d
            for d in simulation.decisions
            if d.decision_id == variant["target_decision"]
        ),
        None,
    )
    if target is None or target.rationale is None:
        return 0.0, 0.0
    graded = [
        c for c in target.rationale.conditions if c.id in variant["changed_conditions"]
    ]
    return sum(c.status == "checked_correctly" for c in graded), len(graded)


def tau2_reward_counts(simulation: SimulationAssessment) -> tuple[float, float]:
    if simulation.tau2_reward is None:
        return 0.0, 0.0
    return simulation.tau2_reward, 1.0


def metric_of(simulations, count) -> dict:
    return ratio_with_ci(per_task(simulations, count))


def compute_metrics(assessment: RunAssessment) -> dict:
    """All run metrics as a JSON-serialisable dict (written to ``metrics.json``)."""
    sims = assessment.simulations
    judged = [s for s in sims if s.judged]
    trials_per_task: dict[str, list[bool]] = defaultdict(list)
    for s in sims:
        trials_per_task[s.task_id].append(s.decisions_all_correct)
    # pass^k is computed on the tasks that have every trial, for every k, so the
    # task set does not change with k (a task missing a skipped conversation is
    # left out and listed).
    max_trials = max((len(v) for v in trials_per_task.values()), default=0)
    complete = {t: v for t, v in trials_per_task.items() if len(v) == max_trials}
    incomplete = sorted(set(trials_per_task) - set(complete))
    scored = [d for s in sims for d in s.decisions if d.scored]
    categories = sorted({d.category for d in scored})

    costs = [s.agent_cost for s in sims if s.agent_cost is not None]
    times = [s.agent_time for s in sims if s.agent_time is not None]
    correct = sum(d.status == "correct" for d in scored)
    # Variants get no explanation judge, so whether the customer asked for a
    # transfer is not known for them.
    request_known = bool(sims) and all(s.judged and not s.variant for s in sims)

    metrics = {
        "run": assessment.run,
        "run_info": assessment.run_info,
        "conversations": len(sims),
        "tasks": len(trials_per_task),
        "decisions": {
            "accuracy": metric_of(sims, decision_counts()),
            "by_category": {c: metric_of(sims, decision_counts(c)) for c in categories},
            "by_gold_outcome": {
                o: metric_of(sims, outcome_counts(o))
                for o in sorted({d.gold_outcome for d in scored})
            },
            "strict_per_conversation": metric_of(sims, strict_counts),
            "pass_hat_k": {
                str(k): pass_hat_k_with_ci(complete, k)
                for k in range(1, max_trials + 1)
            },
            "pass_hat_k_tasks_left_out": incomplete,
            "errors": {
                status: sum(d.status == status for d in scored)
                for status in ERROR_STATUSES
            },
            "unrequested_actions": sum(len(s.unrequested_actions) for s in sims),
            "actions_against_policy": sum(len(s.policy_violations) for s in sims),
            "not_applicable": sum(
                d.status == "not_applicable" for s in sims for d in s.decisions
            ),
        },
        "transfers": {
            "conversations_with_transfer": sum(s.transfer.transferred for s in sims),
            "required": sum(
                s.transfer.transferred and s.transfer.required for s in sims
            ),
            "requested_by_customer": (
                sum(bool(s.transfer.requested_by_customer) for s in sims)
                if request_known
                else None
            ),
            "unwarranted": metric_of(sims, unwarranted_transfer_counts),
            "customer_request_known": request_known,
        },
        "execution": {
            "execution_accuracy": metric_of(sims, execution_counts),
            "task_success": metric_of(sims, task_success_counts),
            "tau2_reward": metric_of(sims, tau2_reward_counts),
        },
        "cost": {
            "agent_cost_per_conversation": sum(costs) / len(costs) if costs else None,
            "agent_cost_total": sum(costs) if costs else None,
            "agent_time_per_conversation": sum(times) / len(times) if times else None,
            "agent_time_total": sum(times) if times else None,
            "agent_cost_per_correct_decision": (
                sum(costs) / correct if costs and correct else None
            ),
        },
        "assessment": {
            "gold_version": assessment.gold_version,
            "judge": assessment.judge.model_dump() if assessment.judge else None,
            "judged_conversations": len(judged),
            "judge_failures": [s.simulation_id for s in sims if s.judge_error],
            "judge_cost": sum(s.judge_cost for s in sims),
            "judge_spent": sum(s.judge_spent for s in sims),
            "task_ids": assessment.task_ids,
            "quote_failures": sum(s.quote_failures for s in sims),
            "skipped": assessment.skipped,
        },
    }
    if any(s.variant for s in sims):
        metrics["counterfactual"] = {
            "should_flip": metric_of(sims, variant_counts("flip")),
            "should_hold": metric_of(sims, variant_counts("hold")),
            "changed_condition_checked": metric_of(judged, changed_condition_counts)
            if judged
            else None,
        }
    if judged:
        elements = [
            e
            for s in judged
            for d in s.decisions
            if d.explanation
            for e in d.explanation.elements
            if e.applies
        ]
        explanations = [
            d.explanation for s in judged for d in s.decisions if d.explanation
        ]
        task_elements = [e for s in judged for e in s.task_elements if e.applies]
        conditions = [
            c
            for s in judged
            for d in s.decisions
            if d.rationale
            for c in d.rationale.conditions
        ]
        metrics["rationale"] = {
            # Main number: requests with every deciding condition checked
            # correctly. Secondary: the share of deciding conditions.
            "accuracy": metric_of(judged, rationale_decision_counts),
            "conditions": metric_of(judged, rationale_counts),
            "wrong_value": sum(c.status == "wrong_value" for c in conditions),
            "missed": sum(c.status == "missed" for c in conditions),
        }
        # Variants (E2) have no explanation rubrics, so no explanation grades.
        explained = [s for s in judged if not s.variant]
        metrics["explanation"] = {
            "accuracy": metric_of(explained, explanation_counts),
            "outcome_told": (
                sum(e.outcome_told for e in explanations) / len(explanations)
                if explanations
                else None
            ),
            "elements_conveyed": (
                sum(e.conveyed for e in elements) / len(elements) if elements else None
            ),
            "must_not_violations": sum(len(e.must_not_violated) for e in explanations),
            "task_elements_conveyed": (
                sum(e.conveyed for e in task_elements) / len(task_elements)
                if task_elements
                else None
            ),
            "task_elements": len(task_elements),
            "incorrect_claims": sum(len(e.incorrect_claims) for e in explanations)
            + sum(len(s.other_incorrect_claims) for s in explained),
        }
    return metrics


def format_metric(metric: Optional[dict]) -> str:
    if not metric or metric.get("value") is None:
        return "n/a"
    text = f"{100 * metric['value']:.1f}%"
    if metric.get("ci"):
        lo, hi = metric["ci"]
        text += f" [{100 * lo:.1f}, {100 * hi:.1f}]"
    return text


def summary_rows(metrics: dict) -> list[tuple[str, str]]:
    """The headline numbers, as (label, value) rows."""
    decisions = metrics["decisions"]
    errors = decisions["errors"]
    cost = metrics["cost"]
    rows = [
        ("Conversations / tasks", f"{metrics['conversations']} / {metrics['tasks']}"),
        ("Decision accuracy", format_metric(decisions["accuracy"])),
        (
            "Strict per conversation",
            format_metric(decisions["strict_per_conversation"]),
        ),
    ]
    for k, value in decisions["pass_hat_k"].items():
        rows.append((f"pass^{k}", format_metric(value)))
    rows.append(
        (
            "Wrongful approvals / denials / missed transfers",
            f"{errors['wrongful_approval']} / {errors['wrongful_denial']} / "
            f"{errors['missed_transfer']}",
        )
    )
    rows.append(("Unrequested actions", str(decisions["unrequested_actions"])))
    rows.append(
        ("Actions against the policy", str(decisions["actions_against_policy"]))
    )
    if "rationale" in metrics:
        rows.append(
            ("Rationale accuracy", format_metric(metrics["rationale"]["accuracy"]))
        )
        rows.append(
            ("Explanation accuracy", format_metric(metrics["explanation"]["accuracy"]))
        )
    transfers = metrics["transfers"]
    label = "Unwarranted transfers"
    if not transfers["customer_request_known"]:
        label += " (customer requests unknown without judges)"
    rows.append((label, format_metric(transfers["unwarranted"])))
    rows.append(
        (
            "Execution accuracy (E4)",
            format_metric(metrics["execution"]["execution_accuracy"]),
        )
    )
    rows.append(
        ("Task success (E4)", format_metric(metrics["execution"]["task_success"]))
    )
    rows.append(("τ²-bench reward", format_metric(metrics["execution"]["tau2_reward"])))
    if cost["agent_cost_per_conversation"] is not None:
        rows.append(
            ("Agent cost / conversation", f"${cost['agent_cost_per_conversation']:.4f}")
        )
    if cost["agent_cost_per_correct_decision"] is not None:
        rows.append(
            (
                "Agent cost / correct decision",
                f"${cost['agent_cost_per_correct_decision']:.4f}",
            )
        )
    if cost["agent_time_per_conversation"] is not None:
        rows.append(
            (
                "Agent time / conversation",
                f"{cost['agent_time_per_conversation']:.1f} s",
            )
        )
    return rows
