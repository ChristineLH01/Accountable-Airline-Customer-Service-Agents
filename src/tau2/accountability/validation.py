"""Judge validation (E5): does the assessment judge agree with reference grades,
and with itself?

Everything lives in one folder (``results/judge_validation/``):

- ``judge_prompts/<conversation>.md``: for each sampled conversation, the exact
  prompts the two judges received (the rationale judge's, then the explanation
  judge's). Reference graders answer these in the judges' reply format.
- ``grades.json``: one entry per sampled conversation (run, task, trial) with
  every grade of it: the judge's (``judge``), the judge's second judging
  (``judge_repeat``), the two graders' (``grader_1``, ``grader_2``) and the
  adjudicated reference grade (``reference``).
- ``agreement.json``: the result of ``score``.

Steps: ``sample`` picks the conversations (the same number per run, half where
the judge found a problem, spread over tasks), writes their judge prompts and
starts ``grades.json`` with the judge's replies; ``repeat_judging`` judges them
again; the graders' and reference grades are added; ``score`` grades every
reply with the assessment's own code and reports agreement per item (Cohen's
κ) and the run metrics on the sample. The sample is stratified, so those rates
describe the sample, not the run. Runs are read from their published ``.gz``
copies when the uncompressed files are absent.

Reference grades produced by Claude on the team's behalf must be disclosed as
such, and part of them spot-checked by people.
"""

import gzip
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
from tau2.accountability.report import transcript_name, trial_number
from tau2.data_model.simulation import Results

GRADES_FILE = "grades.json"
PROMPTS_DIR = "judge_prompts"
AGREEMENT_FILE = "agreement.json"
GRADES_DESCRIPTION = (
    "One entry per sampled conversation. Each grade is a reply in the judges' "
    "format ({rationale, explanation}): judge = the assessment judge's grade, "
    "judge_repeat = the same judge's second judging, grader_1 and grader_2 = two "
    "independent graders (Claude agents; grader_id names which of the 8), "
    "reference = the adjudicated grade the judge is compared with."
)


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
                "key": f"{Path(run).name}__{transcript_name(s.task_id)}"
                f"_trial_{trial_number(s)}",
                "run": str(run),
                "simulation_id": s.simulation_id,
                "task_id": s.task_id,
                "trial": trial_number(s),
                "judge_found_problem": _has_problem(s),
            }
            for s in picked
        ]
    return chosen


def _read(path: Path) -> str:
    """A JSON file's text, or its published ``.gz`` copy's."""
    if path.exists():
        return path.read_text(encoding="utf-8")
    return gzip.decompress(path.with_name(path.name + ".gz").read_bytes()).decode()


@lru_cache(maxsize=8)
def _simulations(run: str) -> dict:
    path = results_path(Path(run))
    results = (
        Results.load(path)
        if path.exists()
        else Results.model_validate_json(_read(path))
    )
    return {s.id: s for s in results.simulations}


@lru_cache(maxsize=8)
def _assessment(run: str) -> RunAssessment:
    return RunAssessment.model_validate_json(_read(Path(run) / ASSESSMENT_FILE))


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


def load_grades(out_dir: Path) -> list[dict]:
    data = json.loads((Path(out_dir) / GRADES_FILE).read_text(encoding="utf-8"))
    return data["conversations"]


def save_grades(out_dir: Path, items: list[dict]) -> None:
    data = {"description": GRADES_DESCRIPTION, "conversations": items}
    (Path(out_dir) / GRADES_FILE).write_text(
        json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8"
    )


def _cached_replies(cache_path: Path, item: dict) -> Optional[dict]:
    """The judge's replies for this conversation from a judge cache, with the
    model and prompt versions that gave them."""
    if not cache_path.exists():
        return None
    cache = json.loads(cache_path.read_text(encoding="utf-8"))
    rationale = cache.get(f"{item['simulation_id']}:rationale")
    explanation = cache.get(f"{item['simulation_id']}:explanation")
    if not rationale or not explanation:
        return None
    return {
        "model": rationale.get("model"),
        "prompt_versions": {
            "rationale": rationale.get("prompt_version"),
            "explanation": explanation.get("prompt_version"),
        },
        "rationale": rationale["reply"],
        "explanation": explanation["reply"],
    }


def judge_prompts(item: dict) -> str:
    """The two judges' prompts for one conversation, as one Markdown file."""
    simulation, gold, applicable = _context(item)
    rationale, _ = rationale_prompt(
        simulation, [d for d in applicable if policy_deciding_conditions(d)]
    )
    explanation = explanation_prompt(simulation, gold, applicable)
    return (
        f"# Rationale judge: system prompt\n\n{RATIONALE_SYSTEM}\n\n"
        f"# Rationale judge: user prompt\n\n{rationale}\n\n"
        f"# Explanation judge: system prompt\n\n{EXPLANATION_SYSTEM}\n\n"
        f"# Explanation judge: user prompt\n\n{explanation}\n"
    )


def write_sample(items: list[dict], out_dir: Path) -> None:
    """Write each sampled conversation's judge prompts, and ``grades.json`` with
    the judge's replies (from each run's judge cache)."""
    out_dir = Path(out_dir)
    (out_dir / PROMPTS_DIR).mkdir(parents=True, exist_ok=True)
    for item in items:
        (out_dir / PROMPTS_DIR / f"{item['key']}.md").write_text(
            judge_prompts(item), encoding="utf-8"
        )
        item["judge"] = _cached_replies(Path(item["run"]) / "judgments.json", item)
    save_grades(out_dir, items)


def repeat_judging(out_dir: Path, settings=None) -> None:
    """Judge the sampled conversations a second time, with a separate cache, and
    add the replies to ``grades.json`` (``judge_repeat``), to measure the
    judge's repeatability. The run folders are left as they were."""
    label = "repeat"
    items = load_grades(out_dir)
    by_run = defaultdict(list)
    for item in items:
        by_run[item["run"]].append(item)
    for run, run_items in by_run.items():
        run = Path(run)
        ids = [item["simulation_id"] for item in run_items]
        assess_run(run, settings=settings, simulation_ids=ids, label=label)
        for item in run_items:
            item["judge_repeat"] = _cached_replies(
                run / labelled("judgments.json", label), item
            )
        for name in (ASSESSMENT_FILE, "judgments.json"):
            (run / labelled(name, label)).unlink(missing_ok=True)
    save_grades(out_dir, items)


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


def _judge_id(replies: dict) -> str:
    versions = replies.get("prompt_versions") or {}
    return json.dumps(
        {
            "model": replies.get("model"),
            "prompt_versions": [versions.get("rationale"), versions.get("explanation")],
        },
        sort_keys=True,
    )


def score(out_dir: Path) -> dict:
    """Agreement of the judge with the reference grades and with its second
    judging, from ``grades.json``. Incomplete reference replies are listed and
    not graded."""
    items = load_grades(out_dir)
    reference, judge, repeat, incomplete = {}, {}, {}, {}
    judges_seen: dict[str, set] = {"main": set(), "repeat": set()}
    for item in items:
        data = item.get("reference")
        if data:
            problem = _check_reference(item, data)
            if problem:
                incomplete[item["key"]] = problem
            else:
                reference[item["key"]] = _grades(
                    item, data["rationale"], data["explanation"]
                )
        for field, store, seen in (
            ("judge", judge, judges_seen["main"]),
            ("judge_repeat", repeat, judges_seen["repeat"]),
        ):
            replies = item.get(field)
            if replies:
                store[item["key"]] = _grades(
                    item, replies["rationale"], replies["explanation"]
                )
                seen.add(_judge_id(replies))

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
