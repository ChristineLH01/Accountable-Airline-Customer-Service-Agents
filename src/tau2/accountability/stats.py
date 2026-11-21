"""Confidence intervals and pass^k.

Trials of one task are correlated, so intervals resample *tasks* (with all
their trials), not conversations. Each metric is a ratio of sums
(e.g. correct decisions / scored decisions), recomputed on every resample.
Paired differences between two runs resample the same tasks for both.
"""

import random
from math import comb
from typing import Callable, Optional

from tau2.config import DEFAULT_BOOTSTRAP_RESAMPLES, DEFAULT_BOOTSTRAP_SEED

PerTask = dict[str, tuple[float, float]]
"""Per task id: (numerator, denominator) summed over the task's trials."""


def ratio(per_task: PerTask, tasks: Optional[list[str]] = None) -> Optional[float]:
    tasks = list(per_task) if tasks is None else tasks
    num = sum(per_task[t][0] for t in tasks)
    den = sum(per_task[t][1] for t in tasks)
    return num / den if den else None


def _quantiles(values: list[float], level: float) -> Optional[tuple[float, float]]:
    if not values:
        return None
    values = sorted(values)
    lo = values[int((1 - level) / 2 * (len(values) - 1))]
    hi = values[int((1 + level) / 2 * (len(values) - 1))]
    return lo, hi


def resampled_tasks(
    tasks: list[str],
    resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
    seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> list[list[str]]:
    rng = random.Random(seed)
    tasks = sorted(tasks)
    return [rng.choices(tasks, k=len(tasks)) for _ in range(resamples)]


def bootstrap(
    statistic: Callable[[list[str]], Optional[float]],
    tasks: list[str],
    level: float = 0.95,
    resamples: int = DEFAULT_BOOTSTRAP_RESAMPLES,
    seed: int = DEFAULT_BOOTSTRAP_SEED,
) -> Optional[tuple[float, float]]:
    """A percentile interval of ``statistic`` over task resamples."""
    values = []
    for sample in resampled_tasks(tasks, resamples, seed):
        value = statistic(sample)
        if value is not None:
            values.append(value)
    return _quantiles(values, level)


def ratio_with_ci(per_task: PerTask) -> dict:
    """``{"value", "ci", "n"}`` for a ratio metric (``n``: the denominator).

    No interval is given with fewer than two tasks that count toward the
    metric. Percentile intervals collapse to a point at 0% and 100%."""
    tasks = [t for t in per_task]
    value = ratio(per_task)
    informative = sum(1 for _, d in per_task.values() if d) >= 2
    ci = (
        bootstrap(lambda sample: ratio(per_task, sample), tasks)
        if value is not None and informative
        else None
    )
    return {
        "value": value,
        "ci": list(ci) if ci else None,
        "n": sum(d for _, d in per_task.values()),
    }


def paired_difference(a: PerTask, b: PerTask) -> dict:
    """``b - a`` on the tasks both runs have, with a paired interval."""
    tasks = sorted(set(a) & set(b))
    if not tasks:
        return {"value": None, "ci": None, "tasks": 0}

    def diff(sample: list[str]) -> Optional[float]:
        ra, rb = ratio(a, sample), ratio(b, sample)
        return None if ra is None or rb is None else rb - ra

    value = diff(tasks)
    informative = sum(1 for t in tasks if a[t][1] and b[t][1]) >= 2
    ci = bootstrap(diff, tasks) if value is not None and informative else None
    return {"value": value, "ci": list(ci) if ci else None, "tasks": len(tasks)}


def pass_hat_k(successes: int, trials: int, k: int) -> Optional[float]:
    """The chance that k trials drawn from the task's trials all succeed."""
    if trials < k:
        return None
    return comb(successes, k) / comb(trials, k)


def pass_hat_k_with_ci(per_task: dict[str, list[bool]], k: int) -> dict:
    """pass^k averaged over tasks with at least k trials, with a task-resampled CI."""
    scores = {
        t: pass_hat_k(sum(runs), len(runs), k)
        for t, runs in per_task.items()
        if len(runs) >= k
    }
    tasks = list(scores)
    if not tasks:
        return {"value": None, "ci": None, "tasks": 0}

    def mean(sample: list[str]) -> float:
        return sum(scores[t] for t in sample) / len(sample)

    return {
        "value": mean(tasks),
        "ci": list(bootstrap(mean, tasks)) if len(tasks) >= 2 else None,
        "tasks": len(tasks),
    }
