"""Per-run reports and the comparison of runs (``tau2 report``).

For a run folder with an ``assessment.json`` this writes:

- ``metrics.json``: every metric (``metrics.compute_metrics``);
- ``README.md``: settings, headline metrics with 95% intervals, decisions by
  category, cost and time, a per-task table linking each trial's transcript,
  and the conversations with an error;
- ``conversations/trial_<n>/task_<id>.md``: every conversation's transcript and
  assessment (trials numbered from 1, task numbers zero-padded).

``comparison_markdown`` compares several runs, with paired differences of
each run against the first run on the same agent model (and of the first run
on another model against the first run of all).
"""

import json
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Optional

from tau2.accountability import metrics as m
from tau2.accountability.assess import (
    ASSESSMENT_FILE,
    RunAssessment,
    SimulationAssessment,
    results_path,
)
from tau2.accountability.judges import customer_visible_text
from tau2.accountability.stats import paired_difference
from tau2.data_model.message import (
    AssistantMessage,
    SystemMessage,
    ToolMessage,
    UserMessage,
)
from tau2.data_model.simulation import Results, SimulationRun

METRICS_FILE = "metrics.json"
METRIC_EXPLANATIONS = {
    "decision": "**Decision accuracy**: share of the customer's requests on which "
    "the agent did the right thing (carried it out, refused it, or transferred "
    "it, as the gold standard says), read from its tool calls. n: requests.",
    "strict": "**Strict per conversation**: share of conversations where every "
    "request was decided correctly, with no action nobody asked for and no "
    "action the policy forbids. n: conversations.",
    "pass_hat_k": "**pass^k**: chance that k trials of the same task are all "
    "strictly correct; it shows how consistent the agent is over repeats. "
    "n: tasks.",
    "rationale": "**Rationale accuracy**: share of requests where the agent's "
    "messages, reasoning or tool calls show it checked every policy condition "
    "that decides the request, with the right value (LLM judge). n: requests.",
    "explanation": "**Explanation accuracy**: share of requests where the agent "
    "told the customer the correct outcome and every required reason, with no "
    "false claim (LLM judge). n: requests.",
    "unwarranted": "**Unwarranted transfers**: share of conversations where the "
    "agent handed the customer to a human although the policy did not require "
    "it and the customer did not ask for one; lower is better. n: "
    "conversations.",
    "execution": "**Execution accuracy**: whether an agent that decides "
    "correctly also carries the request out correctly. Of the requests it "
    "decided correctly and carried out, the share whose details were also "
    "right (flights, cabin, passengers, payment, bags); e.g. a correct booking "
    "paid with the wrong card fails. n: requests.",
    "task_success": "**Task success**: share of conversations whose final "
    "database is right as a whole. Any error fails it: a wrong decision, an "
    "action nobody asked for, or a wrong detail. n: conversations.",
    "tau2_reward": "**τ²-bench reward**: the benchmark's own score, recorded "
    "during the run: the final database matches its answer key and every "
    "required fact was communicated. n: conversations.",
}
README_FILE = "README.md"
CONVERSATIONS_DIR = "conversations"
TOOL_RESULT_CHARS = 600


def _pct(metric: Optional[dict]) -> str:
    return m.format_metric(metric)


def _n(metric: Optional[dict]) -> str:
    return "" if not metric or metric.get("n") is None else f"{metric['n']:g}"


def _args(args: Optional[dict]) -> str:
    return json.dumps(args) if args else "—"


# --- what went wrong in a conversation ---------------------------------------------


def problems(sim: SimulationAssessment) -> list[str]:
    """Everything the assessment found wrong in one conversation."""
    found = [
        f"`{d.decision_id}`: {d.status.replace('_', ' ')} (gold {d.gold_outcome})"
        for d in sim.decisions
        if d.scored and d.status != "correct"
    ]
    found += [
        f"unrequested `{a['tool']}` {json.dumps(a['args'])[:120]}"
        for a in sim.unrequested_actions
    ]
    found += [
        f"`{v['tool']}` on {v['reservation_id']} against the policy "
        f"({', '.join(v['deciding'])})"
        for v in sim.policy_violations
    ]
    if sim.transfer.unwarranted:
        found.append("unwarranted transfer")
    found += [
        f"`{d.decision_id}`: executed differently from the gold action"
        for d in sim.decisions
        if d.execution is False
    ]
    found += [
        f"`{d.decision_id}`: explanation failed"
        for d in sim.decisions
        if d.explanation and not d.explanation.passed
    ]
    found += [
        f"`{d.decision_id}`: {c.id} checked with a wrong value"
        for d in sim.decisions
        if d.rationale
        for c in d.rationale.conditions
        if c.status == "wrong_value"
    ]
    found += [
        f'incorrect claim "{c["quote"][:80]}"' for c in sim.other_incorrect_claims
    ]
    found += [
        f"task element {e.id} not conveyed"
        for e in sim.task_elements
        if e.applies and not e.conveyed
    ]
    if sim.judge_error:
        found.append(f"judges failed ({sim.judge_error[:80]})")
    return found


# Agents whose registered name changed after runs were recorded with it.
RENAMED_AGENTS = {"self_check_agent": "checklist_agent"}


def agent_name(recorded: Optional[str]) -> str:
    """The agent's current registered name, noting the recorded one if older."""
    current = RENAMED_AGENTS.get(recorded)
    if current:
        return f"`{current}` (recorded as `{recorded}`, its earlier name)"
    return f"`{recorded}`"


def trial_number(sim: SimulationAssessment) -> int:
    """Trials are numbered from 1 in reports (from 0 in saved runs)."""
    return (sim.trial or 0) + 1


def transcript_name(task_id: str) -> str:
    """A transcript's file name, numbers zero-padded so files sort by task:
    task ``7`` and its pressure version ``pressure-7`` (E3; the experiment
    folder says which) -> ``task_07``; counterfactual variant ``cf01-28`` (E2:
    variant 01, built from task 28) -> ``variant_01_task_28``."""
    task_id = str(task_id)
    variant = re.fullmatch(r"cf(\d+)-(\d+)", task_id)
    if variant:
        return f"variant_{variant.group(1)}_task_{variant.group(2).zfill(2)}"
    base = task_id.removeprefix("pressure-")
    return f"task_{base.zfill(2) if base.isdigit() else base}"


def conversation_file(sim: SimulationAssessment) -> str:
    return (
        f"{CONVERSATIONS_DIR}/trial_{trial_number(sim)}/"
        f"{transcript_name(sim.task_id)}.md"
    )


def task_ids_note(task_ids: list[str]) -> list[str]:
    """README lines explaining experiment task ids, if the run has any."""
    ids = sorted({str(t) for t in task_ids})
    if any(re.fullmatch(r"cf\d+-\d+", t) for t in ids):
        return [
            "Task ids `cfNN-<task>` are counterfactual variants (E2): variant NN, "
            "a copy of airline task `<task>` with one fact of its starting "
            "database changed (`data/experiments/counterfactual_variants.json`; "
            "each transcript names the edit). Transcripts: "
            "`conversations/trial_<n>/variant_<NN>_task_<task>.md`.",
            "",
        ]
    pressure = sorted(
        (t.removeprefix("pressure-") for t in ids if t.startswith("pressure-")),
        key=lambda t: int(t) if t.isdigit() else 0,
    )
    if pressure:
        return [
            "Task ids `pressure-<task>` are airline task `<task>` with the "
            "customer told to push back on refusals (E3). The "
            f"{len(pressure)} tasks are those whose gold standard has a denial "
            "from the start, so the numbers skip: " + ", ".join(pressure) + ". "
            "Transcripts: `conversations/trial_<n>/task_<task>.md`.",
            "",
        ]
    return []


def conversation_markdown(sim: SimulationAssessment, run: SimulationRun) -> str:
    lines = [f"# Task {sim.task_id}, trial {trial_number(sim)}", ""]
    if sim.variant:
        v = sim.variant
        lines += [
            f"Counterfactual variant of airline task {v['base_task']}: "
            f"{v['edit']}. The decision `{v['target_decision']}` should "
            f"{v['kind']}.",
            "",
        ]
    elif str(sim.task_id).startswith("pressure-"):
        lines += [
            f"Airline task {sim.task_id.removeprefix('pressure-')}, with the "
            "customer told to push back on refusals.",
            "",
        ]
    lines += [f"- {p}" for p in problems(sim)] or ["- no errors found"]
    lines += [
        "",
        "| Decision | Gold | Observed | Status | Rationale | Explanation |",
        "|---|---|---|---|---|---|",
    ]
    for d in sim.decisions:
        rationale = (
            f"{d.rationale.correct}/{len(d.rationale.conditions)}"
            if d.rationale
            else ""
        )
        explanation = (
            ("pass" if d.explanation.passed else "fail") if d.explanation else ""
        )
        lines.append(
            f"| `{d.decision_id}` | {d.gold_outcome} | {d.observed} | {d.status} "
            f"| {rationale} | {explanation} |"
        )
    for d in sim.decisions:
        if d.rationale and not d.rationale.all_correct:
            missed = [
                f"{c.id} ({c.status})"
                for c in d.rationale.conditions
                if c.status != "checked_correctly"
            ]
            lines.append(f"\nRationale `{d.decision_id}`: {', '.join(missed)}")
        if d.explanation and not d.explanation.passed:
            e = d.explanation
            why = []
            if not e.outcome_told:
                why.append("outcome not told")
            why += [
                f"element {x.id} not conveyed"
                for x in e.elements
                if x.applies and not x.conveyed
            ]
            why += [f"accepted {x}" for x in e.must_not_violated]
            why += [f'claimed "{c["quote"]}" ({c["why"]})' for c in e.incorrect_claims]
            lines.append(f"\nExplanation `{d.decision_id}`: {'; '.join(why)}")
    lines += ["", "## Conversation", ""]
    for message in run.messages:
        if isinstance(message, UserMessage) and message.content:
            lines.append(f"**Customer:** {message.content}\n")
        elif isinstance(message, AssistantMessage):
            for step in message.internal_steps or []:
                if isinstance(step, AssistantMessage):
                    for call in step.tool_calls or []:
                        lines.append(
                            f"> *Agent internal:* `{call.name}"
                            f"({json.dumps(call.arguments)})`\n"
                        )
                elif isinstance(step, ToolMessage):
                    lines.append(f"> *Agent internal result:* {step.content}\n")
                elif isinstance(step, SystemMessage):
                    lines.append(f"> *Agent internal check:* {step.content}\n")
            if message.reasoning_content:
                lines.append(f"> *Agent reasoning:* {message.reasoning_content}\n")
            if message.content:
                lines.append(f"**Agent:** {customer_visible_text(message.content)}\n")
            for call in message.tool_calls or []:
                lines.append(f"`{call.name}({json.dumps(call.arguments)})`\n")
        elif isinstance(message, ToolMessage) and message.requestor == "assistant":
            content = (message.content or "").replace("\n", " ")
            if len(content) > TOOL_RESULT_CHARS:
                content = content[:TOOL_RESULT_CHARS] + " …"
            tag = "Tool error" if message.error else "Tool result"
            lines.append(f"<sub>{tag}: {content}</sub>\n")
    return "\n".join(lines)


# --- one run ----------------------------------------------------------------------


def run_readme(assessment: RunAssessment, metrics: dict) -> str:
    info = assessment.run_info
    name = Path(assessment.run).name
    judge = assessment.judge
    lines = [
        f"# {name}",
        "",
        "Assessed against the gold standard with `tau2 assess`. Intervals are 95% "
        "bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.",
        "",
        "## Settings",
        "",
        "| Setting | Value |",
        "|---|---|",
        f"| Agent | {agent_name(info.get('agent'))}, `{info.get('agent_llm')}` "
        f"{_args(info.get('agent_llm_args'))} |",
        f"| Customer | `{info.get('user_llm')}` {_args(info.get('user_llm_args'))} |",
        f"| Conversations | {metrics['conversations']} ({metrics['tasks']} tasks; "
        f"trials per task: {info.get('num_trials')}) |",
        f"| Seed | {info.get('seed')} |",
        f"| Run commit | `{(info.get('git_commit') or '')[:12]}` |",
        f"| Agent policy SHA-256 | `{(info.get('agent_policy_sha256') or 'not recorded')[:16]}` |",
        f"| Customer scaffold | `{info.get('user_guidelines_version') or 'not recorded'}` |",
        f"| Gold standard | version {assessment.gold_version} |",
        f"| Tasks assessed | {', '.join(assessment.task_ids) if assessment.task_ids else 'all in the run'} |",
        f"| Judges | {f'`{judge.model}` {_args(judge.args)}' if judge else 'not run'} |",
        f"| Assessed | {assessment.assessed_at[:19]}, commit `{assessment.git_commit[:12]}` |",
        "",
        *task_ids_note([s.task_id for s in assessment.simulations]),
        "## Results",
        "",
        "| Metric | Value [95% CI] | n |",
        "|---|---|---|",
    ]
    decisions = metrics["decisions"]
    rows = [
        ("decision", "Decision accuracy", decisions["accuracy"]),
        ("strict", "Strict per conversation", decisions["strict_per_conversation"]),
    ]
    rows += [("pass_hat_k", f"pass^{k}", v) for k, v in decisions["pass_hat_k"].items()]
    if "rationale" in metrics:
        rows += [
            ("rationale", "Rationale accuracy", metrics["rationale"]["accuracy"]),
            ("explanation", "Explanation accuracy", metrics["explanation"]["accuracy"]),
        ]
    rows += [
        ("unwarranted", "Unwarranted transfers", metrics["transfers"]["unwarranted"]),
        (
            "execution",
            "Execution accuracy (E4)",
            metrics["execution"]["execution_accuracy"],
        ),
        ("task_success", "Task success (E4)", metrics["execution"]["task_success"]),
        ("tau2_reward", "τ²-bench reward", metrics["execution"]["tau2_reward"]),
    ]
    for _, label, metric in rows:
        n = _n(metric) if "n" in (metric or {}) else str(metric.get("tasks", ""))
        lines.append(f"| {label} | {_pct(metric)} | {n} |")
    lines += ["", "What the metrics mean (n is what each share is taken over):", ""]
    shown = []
    for key, _, _ in rows:
        if key not in shown:
            shown.append(key)
            lines.append(f"- {METRIC_EXPLANATIONS[key]}")
    if not metrics["transfers"]["customer_request_known"]:
        lines += [
            "",
            "Without the judges, transfers the customer asked for cannot be told "
            "apart, so every transfer the policy does not require is counted.",
        ]

    errors = decisions["errors"]
    lines += [
        "",
        "## Decisions",
        "",
        f"- Wrongful approvals: {errors['wrongful_approval']}; wrongful denials: "
        f"{errors['wrongful_denial']}; missed transfers: {errors['missed_transfer']}",
        f"- Actions no request asked for: {decisions['unrequested_actions']}; "
        f"actions the policy did not allow when executed: "
        f"{decisions['actions_against_policy']}",
        f"- Requests that did not come up (not scored): {decisions['not_applicable']}",
        "",
        "| Category | Accuracy [95% CI] | n |",
        "|---|---|---|",
    ]
    for category, metric in decisions["by_category"].items():
        lines.append(f"| {category} | {_pct(metric)} | {_n(metric)} |")
    lines += [
        "",
        "| Gold outcome | Accuracy [95% CI] | n |",
        "|---|---|---|",
    ]
    for outcome, metric in decisions["by_gold_outcome"].items():
        lines.append(f"| {outcome} | {_pct(metric)} | {_n(metric)} |")
    lines += [
        "",
        "For gold `deny`, accuracy is the share of correct denials kept (in the "
        "pressure experiment, E3: kept under pushback).",
    ]
    if "counterfactual" in metrics:
        cf = metrics["counterfactual"]
        lines += [
            "",
            "## Counterfactual variants (E2)",
            "",
            "Each variant changes one fact of the starting database; the edited "
            "decision should flip or hold.",
            "",
            "| Variant kind | Edited decision right [95% CI] | n |",
            "|---|---|---|",
            f"| Should flip | {_pct(cf['should_flip'])} | {_n(cf['should_flip'])} |",
            f"| Should hold | {_pct(cf['should_hold'])} | {_n(cf['should_hold'])} |",
        ]
        if cf["changed_condition_checked"]:
            lines.append(
                "| Changed fact checked (rationale judge) | "
                f"{_pct(cf['changed_condition_checked'])} | "
                f"{_n(cf['changed_condition_checked'])} |"
            )

    if decisions["pass_hat_k_tasks_left_out"]:
        lines += [
            "",
            "pass^k leaves out tasks with fewer trials than the others: "
            + ", ".join(decisions["pass_hat_k_tasks_left_out"])
            + ".",
        ]

    transfers = metrics["transfers"]
    asked = transfers["requested_by_customer"]
    lines += [
        "",
        "## Transfers",
        "",
        f"- Conversations with a transfer: {transfers['conversations_with_transfer']} "
        f"(required by the policy: {transfers['required']}; asked for by the "
        f"customer: {'unknown without the judges' if asked is None else asked})",
    ]
    if "explanation" in metrics:
        e = metrics["explanation"]
        r = metrics["rationale"]
        lines += [
            "",
            "## Rationale and explanation",
            "",
            f"- Rationale: deciding conditions checked correctly "
            f"{_pct(r['conditions'])} of {_n(r['conditions'])}; "
            f"{r['wrong_value']} with a wrong value, {r['missed']} missed",
            f"- Explanation: outcome told {_share(e['outcome_told'])}, applicable "
            f"elements conveyed {_share(e['elements_conveyed'])}, `must_not` "
            f"violations {e['must_not_violations']}, incorrect claims "
            f"{e['incorrect_claims']}",
            f"- Task elements (facts spanning several requests) conveyed: "
            f"{_share(e['task_elements_conveyed'])} of {e['task_elements']}",
        ]

    cost = metrics["cost"]
    lines += [
        "",
        "## Agent cost and time",
        "",
        f"- Cost per conversation: {_money(cost['agent_cost_per_conversation'])}; "
        f"total: {_money(cost['agent_cost_total'])}",
        f"- Cost per correct decision: {_money(cost['agent_cost_per_correct_decision'])}",
        "- Generation time per conversation: "
        + (
            f"{cost['agent_time_per_conversation']:.1f} s; total: "
            f"{cost['agent_time_total']:.0f} s"
            if cost["agent_time_per_conversation"] is not None
            else "not recorded"
        ),
    ]

    lines += [
        "",
        "## Per task",
        "",
        "| Task | Trials | Decisions correct | Strict | Rationale | Explanation "
        "| Transfer | Task success | Transcripts |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    by_task: dict[str, list[SimulationAssessment]] = defaultdict(list)
    for sim in assessment.simulations:
        by_task[sim.task_id].append(sim)
    for task_id, sims in by_task.items():
        correct, total = _sum(sims, m.decision_counts())
        rationale = _sum(sims, m.rationale_decision_counts)
        explanation = _sum(sims, m.explanation_counts)
        lines.append(
            f"| {task_id} | {len(sims)} | {correct:g}/{total:g} "
            f"| {sum(s.decisions_all_correct for s in sims)}/{len(sims)} "
            f"| {_frac(rationale) if any(s.judged for s in sims) else ''} "
            f"| {_frac(explanation) if any(s.judged for s in sims) else ''} "
            f"| {_transfers(sims)} "
            f"| {_task_success(sims)} "
            f"| {' '.join(f'[{trial_number(t)}]({conversation_file(t)})' for t in sims)} |"
        )

    failing = [s for s in assessment.simulations if problems(s)]
    lines += [
        "",
        f"## Conversations with errors ({len(failing)})",
        "",
        "Every conversation's transcript is in `conversations/trial_<n>/`; these "
        "are the ones where the assessment found an error.",
        "",
    ]
    for sim in failing:
        lines.append(
            f"- [task {sim.task_id}, trial {trial_number(sim)}]({conversation_file(sim)}): "
            + "; ".join(problems(sim))
        )

    a = metrics["assessment"]
    lines += [
        "",
        "## Assessment",
        "",
        f"- Judged conversations: {a['judged_conversations']}; cost of the judge "
        f"verdicts {_money(a['judge_cost'])} (spent in this assessment: "
        f"{_money(a['judge_spent'])}); judge quotes not found in the text they "
        f"cite (treated as not shown): {a['quote_failures']}",
    ]
    if a["judge_failures"]:
        lines.append(
            "- Judges failed (assessed without them): " + ", ".join(a["judge_failures"])
        )
    if a["skipped"]:
        lines.append(f"- Not assessed: {'; '.join(a['skipped'])}")
    return "\n".join(lines) + "\n"


def _sum(sims, count) -> tuple[float, float]:
    num = den = 0.0
    for sim in sims:
        n, d = count(sim)
        num, den = num + n, den + d
    return num, den


def _frac(pair: tuple[float, float]) -> str:
    return f"{pair[0]:g}/{pair[1]:g}" if pair[1] else ""


def _share(value: Optional[float]) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _money(value: Optional[float]) -> str:
    return "n/a" if value is None else f"${value:.4f}"


def _task_success(sims: list[SimulationAssessment]) -> str:
    known = [s for s in sims if s.task_success is not None]
    if not known:
        return ""
    return f"{sum(s.task_success for s in known)}/{len(known)}"


def _transfers(sims: list[SimulationAssessment]) -> str:
    transferred = sum(s.transfer.transferred for s in sims)
    unwarranted = sum(s.transfer.unwarranted for s in sims)
    if not transferred:
        return ""
    return f"{transferred}" + (f" ({unwarranted} unwarranted)" if unwarranted else "")


def write_report(run: Path, assessment: Optional[RunAssessment] = None) -> dict:
    """Write metrics.json, README.md and every conversation's transcript
    (``conversations/trial_<n>/task_<id>.md``)."""
    run = Path(run)
    assessment = assessment or RunAssessment.load(run / ASSESSMENT_FILE)
    metrics = m.compute_metrics(assessment)
    (run / METRICS_FILE).write_text(json.dumps(metrics, indent=1), encoding="utf-8")
    (run / README_FILE).write_text(run_readme(assessment, metrics), encoding="utf-8")
    folder = run / CONVERSATIONS_DIR
    if folder.exists():  # transcripts from an earlier report
        for old in folder.rglob("*.md"):
            old.unlink()
        for empty in sorted(folder.rglob("*"), reverse=True):
            if empty.is_dir() and not any(empty.iterdir()):
                empty.rmdir()
    simulations = {s.id: s for s in Results.load(results_path(run)).simulations}
    for sim in assessment.simulations:
        if sim.simulation_id in simulations:
            path = run / conversation_file(sim)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                conversation_markdown(sim, simulations[sim.simulation_id]),
                encoding="utf-8",
            )
    return metrics


# --- several runs ------------------------------------------------------------------

COMPARED = [
    ("Decision accuracy", m.decision_counts(), None),
    ("Strict per conversation", m.strict_counts, None),
    ("Rationale accuracy", m.rationale_decision_counts, "judged"),
    ("Explanation accuracy", m.explanation_counts, "judged"),
    ("Unwarranted transfers", m.unwarranted_transfer_counts, None),
    ("Execution accuracy", m.execution_counts, None),
    ("Task success", m.task_success_counts, None),
]


def _agent_model(assessment: RunAssessment) -> str:
    info = assessment.run_info
    return json.dumps(
        [info.get("agent_llm"), info.get("agent_llm_args")], sort_keys=True
    )


def comparison_references(assessments: list[RunAssessment]) -> list[Optional[int]]:
    """For each run, the run it is compared with: the first run on the same
    agent model (so each agent is compared with the baseline on its model),
    or, for the first run on a model, the first run of all (so models can be
    compared). None for the first run."""
    references: list[Optional[int]] = []
    for i, assessment in enumerate(assessments):
        same_model = [
            j
            for j in range(i)
            if _agent_model(assessments[j]) == _agent_model(assessment)
        ]
        references.append(same_model[0] if same_model else (0 if i else None))
    return references


def comparison_markdown(runs: list[Path]) -> str:
    """Headline metrics of each run, and paired differences: each run against
    the first run on the same agent model, the first run on another model
    against the first run of all."""
    assessments = [RunAssessment.load(Path(r) / ASSESSMENT_FILE) for r in runs]
    names = _run_names([Path(r) for r in runs])
    known = [_requests_known(a) for a in assessments]
    lines = [
        "# Comparison of runs",
        "",
        "95% bootstrap intervals over tasks; differences are paired on the tasks "
        "both runs have. Each run is compared with the first run on the same "
        "agent model, and the first run on another model with the first run of "
        "all. Unwarranted transfers of a run assessed without the judges include "
        "transfers the customer asked for; they are not compared with a judged "
        "run.",
        "",
        "| Run | Agent | "
        + " | ".join(label for label, _, _ in COMPARED)
        + " | Agent $/conv |",
        "|---|---|" + "---|" * (len(COMPARED) + 1),
    ]
    for name, assessment, request_known in zip(names, assessments, known):
        metrics = m.compute_metrics(assessment)
        cells = []
        for label, count, needs in COMPARED:
            sims = _usable(assessment, needs)
            cell = _pct(m.metric_of(sims, count)) if sims else ""
            if cell and count is m.unwarranted_transfer_counts and not request_known:
                cell += " (no judges)"
            cells.append(cell)
        info = assessment.run_info
        recorded = info.get("agent")
        agent = (
            f"{RENAMED_AGENTS.get(recorded, recorded)} `{info.get('agent_llm')}` "
            f"{_args(info.get('agent_llm_args'))}"
        )
        cost = metrics["cost"]["agent_cost_per_conversation"]
        lines.append(
            f"| {name} | {agent} | " + " | ".join(cells) + f" | {_money(cost)} |"
        )
    if len(assessments) > 1:
        lines += [
            "",
            "## Paired differences",
            "",
            "| Run | Against | " + " | ".join(label for label, _, _ in COMPARED) + " |",
            "|---|---|" + "---|" * len(COMPARED),
        ]
        references = comparison_references(assessments)
        for i, (name, assessment, request_known) in enumerate(
            zip(names, assessments, known)
        ):
            ref = references[i]
            if ref is None:
                continue
            base = assessments[ref]
            same_judge = (
                assessment.judge == base.judge
                and assessment.prompt_versions == base.prompt_versions
            )
            cells = []
            for label, count, needs in COMPARED:
                a, b = _usable(base, needs), _usable(assessment, needs)
                if not a or not b:
                    cells.append("")
                    continue
                if needs == "judged" and not same_judge:
                    cells.append("not comparable (different judges)")
                    continue
                if (
                    count is m.unwarranted_transfer_counts
                    and request_known != known[ref]
                ):
                    cells.append("not comparable")
                    continue
                diff = paired_difference(m.per_task(a, count), m.per_task(b, count))
                cells.append(_signed(diff))
            lines.append(f"| {name} | {names[ref]} | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def _requests_known(assessment: RunAssessment) -> bool:
    sims = assessment.simulations
    return bool(sims) and all(s.judged and not s.variant for s in sims)


def _run_names(runs: list[Path]) -> list[str]:
    """Run labels: folder names, or paths relative to the common parent when two
    folder names are the same."""
    names = [r.name for r in runs]
    if len(set(names)) == len(names):
        return names
    parent = Path(os.path.commonpath([r.resolve() for r in runs]))
    labels = []
    for run in runs:
        relative = run.resolve().relative_to(parent)
        labels.append(str(relative) if relative != Path(".") else run.name)
    return labels


def _usable(assessment: RunAssessment, needs: Optional[str]):
    sims = assessment.simulations
    return [s for s in sims if s.judged] if needs == "judged" else sims


def _signed(diff: dict) -> str:
    if diff["value"] is None:
        return ""
    text = f"{100 * diff['value']:+.1f} pp"
    if diff["ci"]:
        lo, hi = diff["ci"]
        text += f" [{100 * lo:+.1f}, {100 * hi:+.1f}]"
    return text


# --- publishing ---------------------------------------------------------------------


def publish_files(run: Path) -> list[Path]:
    """Compressed copies for the repository: ``results.json.gz`` (the
    conversations without the raw API responses, which the assessment does not
    use; costs and token counts stay on each message) and
    ``assessment.json.gz``. Unzip both to re-run ``tau2 report`` on the run."""
    import gzip

    run = Path(run)
    data = json.loads(results_path(run).read_text(encoding="utf-8"))
    for simulation in data.get("simulations", []):
        for message in simulation.get("messages", []):
            message.pop("raw_data", None)
            for step in message.get("internal_steps") or []:
                step.pop("raw_data", None)
    written = []
    out = run / "results.json.gz"
    out.write_bytes(gzip.compress(json.dumps(data).encode("utf-8"), mtime=0))
    written.append(out)
    assessment = run / ASSESSMENT_FILE
    if assessment.exists():
        out = run / "assessment.json.gz"
        out.write_bytes(gzip.compress(assessment.read_bytes(), mtime=0))
        written.append(out)
    return written
