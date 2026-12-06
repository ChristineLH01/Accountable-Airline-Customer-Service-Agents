"""Judge validation: does the assessment judge agree with reference grades, and
with itself?

1. ``sample``: conversations from assessed runs, the same number per run,
   half where the judge found a problem and half where it found none, spread
   over tasks.
2. ``write_packets``: for each sampled conversation, the exact prompts the
   judges received (rationale and explanation), for reference graders to answer
   in the judges' reply format.
3. ``score``: the reference replies and the judge's replies (from the run's
   assessment, and from a second judging of the same run) are graded by the
   same code; agreement is reported per item (Cohen's κ), and the run metrics
   are compared on the conversations both sources graded. The sample is
   stratified (half with a judge-found problem), so those rates describe the
   sample, not the run.

Reference grades produced by Claude on the team's behalf must be disclosed as
such, and part of them spot-checked by people.
"""

import json
import random
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from tau2.accountability.assess import (
    ASSESSMENT_FILE,
    RunAssessment,
    SimulationAssessment,
    assess_run,
    grade_explanation,
    grade_rationale,
    labelled,
    results_path,
    task_contexts,
)
from tau2.accountability.judges import (
    EXPLANATION_SYSTEM,
    RATIONALE_SYSTEM,
    ExplanationReply,
    RationaleReply,
    _complete_reply_model,
    agent_reasoning_text,
    customer_text_before_transfer,
    customer_view,
    explanation_prompt,
    policy_deciding_conditions,
    rationale_prompt,
)
from tau2.data_model.simulation import Results

SAMPLE_FILE = "sample.json"


def _has_problem(sim: SimulationAssessment) -> bool:
    return any(
        (d.explanation and not d.explanation.passed)
        or (d.rationale and not d.rationale.all_correct)
        for d in sim.decisions
    )


def sample(runs: list[Path], per_run: int, seed: int = 329) -> list[dict]:
    """``per_run`` judged conversations from each run: half with a problem the
    judge found, half without, one per task where possible."""
    rng = random.Random(seed)
    chosen, used_tasks = [], set()
    for run in runs:
        assessment = RunAssessment.load(Path(run) / ASSESSMENT_FILE)
        judged = [s for s in assessment.simulations if s.judged and not s.variant]
        picked: list[SimulationAssessment] = []

        def take(group: list, want: int) -> None:
            rng.shuffle(group)
            for _ in range(want):
                pool = [s for s in group if s.task_id not in used_tasks] or group
                if not pool:
                    return
                sim = pool[0]  # an unseen task first
                group.remove(sim)
                picked.append(sim)
                used_tasks.add(sim.task_id)

        problems = [s for s in judged if _has_problem(s)]
        clean = [s for s in judged if not _has_problem(s)]
        take(problems, per_run // 2)
        take(clean, per_run - per_run // 2)
        if len(picked) < per_run:  # one group was short; fill from the rest
            take([s for s in judged if s not in picked], per_run - len(picked))
        chosen += [
            {
                "key": f"{Path(run).name}__{s.task_id}_t{s.trial or 0}",
                "run": str(run),
                "simulation_id": s.simulation_id,
                "task_id": s.task_id,
                "judge_found_problem": _has_problem(s),
            }
            for s in picked
        ]
    return chosen


@lru_cache(maxsize=8)
def _simulations(run: str) -> dict:
    return {s.id: s for s in Results.load(results_path(Path(run))).simulations}


@lru_cache(maxsize=8)
def _assessment(run: str) -> RunAssessment:
    return RunAssessment.load(Path(run) / ASSESSMENT_FILE)


def _context(item: dict):
    """The simulation, its gold and the decisions the judges were given."""
    simulation = _simulations(item["run"])[item["simulation_id"]]
    assessment = _assessment(item["run"])
    graded = next(
        s for s in assessment.simulations if s.simulation_id == item["simulation_id"]
    )
    gold = task_contexts()[str(simulation.task_id)].gold
    by_id = {d.id: d for d in gold.decisions}
    applicable = [by_id[d.decision_id] for d in graded.decisions if d.applicable]
    return simulation, gold, applicable


def repeat_judging(items: list[dict], label: str = "repeat2", settings=None) -> None:
    """Judge the sampled conversations a second time (own cache, written to
    ``assessment_<label>.json``), to measure the judge's repeatability."""
    by_run = defaultdict(list)
    for item in items:
        by_run[item["run"]].append(item["simulation_id"])
    for run, ids in by_run.items():
        assess_run(Path(run), settings=settings, simulation_ids=ids, label=label)


def write_packets(items: list[dict], out_dir: Path) -> None:
    """One rationale and one explanation packet per sampled conversation."""
    out_dir = Path(out_dir)
    (out_dir / "packets").mkdir(parents=True, exist_ok=True)
    (out_dir / SAMPLE_FILE).write_text(json.dumps(items, indent=1), encoding="utf-8")
    for item in items:
        simulation, gold, applicable = _context(item)
        rationale_decisions = [d for d in applicable if policy_deciding_conditions(d)]
        prompt, _ = rationale_prompt(simulation, rationale_decisions)
        (out_dir / "packets" / f"{item['key']}__rationale.md").write_text(
            f"# SYSTEM\n\n{RATIONALE_SYSTEM}\n\n# USER\n\n{prompt}\n", encoding="utf-8"
        )
        prompt = explanation_prompt(simulation, gold, applicable)
        (out_dir / "packets" / f"{item['key']}__explanation.md").write_text(
            f"# SYSTEM\n\n{EXPLANATION_SYSTEM}\n\n# USER\n\n{prompt}\n",
            encoding="utf-8",
        )


# --- grading and agreement ------------------------------------------------------------


def _grades(item: dict, rationale: dict, explanation: dict) -> dict:
    """Item-level verdicts from replies in the judges' format, graded by the
    assessment's own code."""
    simulation, gold, applicable = _context(item)
    r_grades, _ = grade_rationale(
        RationaleReply.model_validate(rationale),
        applicable,
        agent_reasoning_text(simulation),
    )
    _, agent_text, _ = customer_view(simulation)
    e_grades, *_ = grade_explanation(
        ExplanationReply.model_validate(explanation),
        gold,
        applicable,
        agent_text,
        customer_text_before_transfer(simulation),
    )
    items = {}
    for decision_id, grade in r_grades.items():
        items[f"rationale_all_correct:{decision_id}"] = grade.all_correct
        for c in grade.conditions:
            items[f"condition:{decision_id}:{c.id}"] = c.status
    for decision_id, grade in e_grades.items():
        items[f"explanation_passed:{decision_id}"] = grade.passed
        items[f"outcome_told:{decision_id}"] = grade.outcome_told
        for e in grade.elements:
            items[f"element:{decision_id}:{e.id}"] = (
                e.conveyed if e.applies else "not_applicable"
            )
    return items


def _judge_replies(item: dict, label: Optional[str]) -> Optional[tuple]:
    """The judge's raw replies for this conversation from the run's cache, and
    the judge (model, arguments and prompt versions) that gave them."""
    path = Path(item["run"]) / labelled("judgments.json", label)
    if not path.exists():
        return None
    cache = json.loads(path.read_text(encoding="utf-8"))
    rationale = cache.get(f"{item['simulation_id']}:rationale")
    explanation = cache.get(f"{item['simulation_id']}:explanation")
    if not rationale or not explanation:
        return None
    judge = json.dumps(
        {
            "model": rationale.get("model"),
            "prompt_versions": [
                rationale.get("prompt_version"),
                explanation.get("prompt_version"),
            ],
        },
        sort_keys=True,
    )
    return rationale["reply"], explanation["reply"], judge


def _check_reference(item: dict, data: dict) -> Optional[str]:
    """Why a reference reply is incomplete (it must answer every item the judge
    was asked), or None."""
    _, gold, applicable = _context(item)
    try:
        _complete_reply_model(
            "rationale", gold, [d for d in applicable if policy_deciding_conditions(d)]
        ).model_validate(data["rationale"])
        _complete_reply_model("explanation", gold, applicable).model_validate(
            data["explanation"]
        )
    except (ValidationError, KeyError) as exc:
        return str(exc)[:300]
    return None


def kappa(pairs: list[tuple]) -> Optional[float]:
    """Cohen's κ for paired labels (any number of classes); None when it is
    undefined (both raters always give the same single label)."""
    if not pairs:
        return None
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    left, right = defaultdict(int), defaultdict(int)
    for a, b in pairs:
        left[a] += 1
        right[b] += 1
    expected = sum(left[k] * right.get(k, 0) for k in left) / (n * n)
    if expected == 1:
        return None
    return (observed - expected) / (1 - expected)


def _agreement(a: dict[str, dict], b: dict[str, dict]) -> dict:
    """Agreement per item type between two sets of item verdicts."""
    by_type = defaultdict(list)
    for key in a:
        if key not in b:
            continue
        for item, value in a[key].items():
            if item in b[key]:
                by_type[item.split(":", 1)[0]].append((value, b[key][item]))
    return {
        kind: {
            "n": len(pairs),
            "agreement": sum(x == y for x, y in pairs) / len(pairs),
            "kappa": kappa(pairs),
        }
        for kind, pairs in sorted(by_type.items())
    }


def _rate(grades: dict[str, dict], prefix: str, keys: list[str]) -> Optional[float]:
    values = [
        bool(v)
        for key in keys
        for item, v in grades.get(key, {}).items()
        if item.startswith(prefix)
    ]
    return sum(values) / len(values) if values else None


def score(out_dir: Path, repeat_label: Optional[str] = "repeat2") -> dict:
    """Agreement of the judge with the reference grades and with its second run.
    Incomplete reference replies are listed and not graded."""
    out_dir = Path(out_dir)
    items = json.loads((out_dir / SAMPLE_FILE).read_text(encoding="utf-8"))
    reference, judge, repeat, incomplete = {}, {}, {}, {}
    judges_seen: dict[str, set] = {"main": set(), "repeat": set()}
    for item in items:
        ref = out_dir / "reference" / f"{item['key']}.json"
        if ref.exists():
            data = json.loads(ref.read_text(encoding="utf-8"))
            problem = _check_reference(item, data)
            if problem:
                incomplete[item["key"]] = problem
            else:
                reference[item["key"]] = _grades(
                    item, data["rationale"], data["explanation"]
                )
        for label, store, seen in (
            (None, judge, judges_seen["main"]),
            (repeat_label, repeat, judges_seen["repeat"]),
        ):
            replies = _judge_replies(item, label)
            if replies:
                store[item["key"]] = _grades(item, replies[0], replies[1])
                seen.add(replies[2])

    by_run = defaultdict(list)
    for item in items:
        by_run[Path(item["run"]).name].append(item["key"])
    metrics = {}
    for run, keys in by_run.items():
        both = [k for k in keys if k in judge and k in reference]
        metrics[run] = {
            "conversations": len(both),
            **{
                source: {
                    "rationale_accuracy": _rate(grades, "rationale_all_correct", both),
                    "explanation_accuracy": _rate(grades, "explanation_passed", both),
                }
                for source, grades in (("judge", judge), ("reference", reference))
            },
        }
    # Self-agreement only when the repeat used the same judge and prompts.
    same_judge = len(judges_seen["main"]) == 1 and (
        judges_seen["main"] == judges_seen["repeat"]
    )
    return {
        "conversations": len(items),
        "with_reference": len(reference),
        "incomplete_references": incomplete,
        "judges": {k: sorted(v) for k, v in judges_seen.items()},
        "judge_vs_reference": _agreement(judge, reference),
        "judge_vs_itself": _agreement(judge, repeat) if same_judge else None,
        "metrics_on_sample": metrics,
    }
