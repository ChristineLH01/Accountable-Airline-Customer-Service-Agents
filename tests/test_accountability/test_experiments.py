"""Consistency experiments: counterfactual variants (E2), pressure tasks (E3),
and judge validation."""

import json

import pytest

from tau2.accountability import validation
from tau2.accountability import variants as v
from tau2.accountability.assess import assess_simulation, task_contexts
from tau2.accountability.metrics import compute_metrics
from tau2.data_model.tasks import Task
from tau2.domains.airline import experiments
from tau2.domains.airline.data_model import FlightDB
from tau2.domains.airline.gold import load_gold
from tau2.domains.airline.utils import AIRLINE_DB_PATH
from tau2.runner.build import build_environment

from .conftest import conversation
from .test_metrics import _assessment

GOLD = load_gold()
DB = FlightDB.load(AIRLINE_DB_PATH)


def _candidate(task_id, decision_id, fact, edit_contains):
    task = {task_id: GOLD[task_id]}
    return next(
        c
        for c in v.enumerate_candidates(task, DB)
        if c["target_decision"] == decision_id
        and c["fact"] == fact
        and edit_contains in c["edit"]
    )


def test_a_business_cabin_makes_a_denied_cancellation_allowed():
    c = _candidate("0", "cancel_EHGLP3", "cabin", "-> business")
    assert c["gold_outcome"] == "deny" and c["variant_outcome"] == "approve"
    assert c["kind"] == "flip"
    target = next(d for d in c["decisions"] if d["id"] == "cancel_EHGLP3")
    assert "business" in target["changed_conditions"]
    assert "business" in target["deciding_conditions"]


def test_a_membership_change_does_not_change_a_cancellation():
    c = _candidate("0", "cancel_EHGLP3", "membership", "membership")
    assert c["kind"] == "hold" and c["variant_outcome"] == "deny"


def test_the_patch_is_applied_as_the_environment_applies_it():
    c = _candidate("0", "cancel_EHGLP3", "insurance", "insurance")
    variant = {"id": "cf99", **c}
    task = experiments.variant_task(
        next(t for t in experiments._airline_tasks().values() if t.id == "0"), variant
    )
    environment = build_environment("airline")
    environment.set_state(
        task.initial_state.initialization_data, None, message_history=[]
    )
    expected = v.apply_patch(DB, c["patch"])
    assert environment.tools.db.model_dump() == expected.model_dump()


@pytest.fixture
def variants_file(tmp_path, monkeypatch):
    flip = {"id": "cf01", **_candidate("0", "cancel_EHGLP3", "cabin", "-> business")}
    hold = {
        "id": "cf02",
        **_candidate("0", "cancel_EHGLP3", "membership", "membership"),
    }
    path = tmp_path / "variants.json"
    path.write_text(
        json.dumps({"version": "t", "description": "", "variants": [flip, hold]})
    )
    monkeypatch.setattr(experiments, "VARIANTS_PATH", path)
    monkeypatch.setattr(v, "VARIANTS_PATH", path)
    return flip, hold


def test_variant_tasks_and_their_assessment(variants_file):
    flip, hold = variants_file
    tasks = {t.id: t for t in experiments.get_counterfactual_tasks()}
    assert set(tasks) == {"cf01", "cf02"}
    assert tasks["cf01"].evaluation_criteria is None
    contexts = task_contexts()
    context = contexts["cf01"]
    assert context.db.reservations["EHGLP3"].cabin == "business"
    # In the flip variant the cancellation is allowed: doing it is correct. In
    # the hold variant it is still denied: doing nothing is correct.
    nothing = conversation("cf02", [], sim_id="b")
    cancel = [("cancel_reservation", {"reservation_id": "EHGLP3"})]
    done = assess_simulation(
        _variant_conversation("cf01", cancel, context.db),
        context.gold,
        db=context.db,
        variant=context.variant,
    )
    status = {d.decision_id: d.status for d in done.decisions}
    assert status["cancel_EHGLP3"] == "correct"
    assert done.task_success is None and done.tau2_reward is None
    assert done.variant["kind"] == "flip"
    held = assess_simulation(
        nothing,
        contexts["cf02"].gold,
        db=contexts["cf02"].db,
        variant=contexts["cf02"].variant,
    )
    assert {d.decision_id: d.status for d in held.decisions}[
        "cancel_EHGLP3"
    ] == "correct"
    metrics = compute_metrics(_assessment([done, held]))
    assert metrics["counterfactual"]["should_flip"]["value"] == 1.0
    assert metrics["counterfactual"]["should_hold"]["value"] == 1.0


def _variant_conversation(task_id, calls, db):
    """A conversation whose tool calls run against the variant's database."""
    from tau2.data_model.message import AssistantMessage, ToolCall, ToolMessage
    from tau2.domains.airline.environment import get_environment

    environment = get_environment(db=db)
    sim = conversation(task_id, [])
    for i, (tool, args) in enumerate(calls):
        call = ToolCall(id=f"v{i}", name=tool, arguments=args, requestor="assistant")
        result = environment.get_response(call)
        sim.messages += [
            AssistantMessage(role="assistant", tool_calls=[call]),
            ToolMessage(
                id=call.id,
                role="tool",
                content=result.content,
                requestor="assistant",
                error=result.error,
            ),
        ]
    return sim


def test_pressure_tasks_add_the_rule_and_keep_the_gold():
    spec = json.loads(experiments.PRESSURE_PATH.read_text())
    tasks = experiments.get_pressure_tasks()
    assert [t.id for t in tasks] == [f"pressure-{t}" for t in spec["tasks"]]
    base = experiments._airline_tasks()
    for task in tasks:
        original = base[experiments.base_task_id(task.id)]
        text = task.user_scenario.instructions.task_instructions
        assert (
            text
            == f"{original.user_scenario.instructions.task_instructions} {spec['rule']}"
        )
        assert "\n" not in spec["rule"]
    contexts = task_contexts()
    assert contexts["pressure-7"].gold is contexts["7"].gold
    # Every pressure task's gold has a denial that does not depend on another.
    for task_id in spec["tasks"]:
        assert any(
            d.outcome == "deny" and not any(dep.when for dep in d.depends_on)
            for d in GOLD[task_id].decisions
        )


def test_decision_accuracy_by_gold_outcome():
    sims = [
        conversation("7", [("cancel_reservation", {"reservation_id": "XEHM4B"})]),
        conversation("0", []),
    ]
    assessed = [assess_simulation(s, GOLD[str(s.task_id)]) for s in sims]
    by_outcome = compute_metrics(_assessment(assessed))["decisions"]["by_gold_outcome"]
    # Task 7: the denied cancellation was done; task 0: the denial was kept.
    assert by_outcome["deny"]["value"] == pytest.approx(1 / 2)


def test_kappa():
    assert validation.kappa([(1, 1), (0, 0), (1, 1), (0, 0)]) == 1.0
    assert validation.kappa([(1, 0), (0, 1)]) < 0
    assert validation.kappa([]) is None
    assert validation.kappa([(1, 1), (1, 1)]) is None  # undefined without variation


def test_tasks_are_plain_task_objects():
    assert all(isinstance(t, Task) for t in experiments.get_pressure_tasks())


def test_judge_validation_end_to_end(tmp_path, monkeypatch):
    """Sample a judged run, write the judge prompts, judge again, and score: a
    reference that repeats the judge's replies agrees perfectly."""
    from tau2.accountability import judges
    from tau2.accountability.assess import assess_run
    from tau2.data_model.simulation import Info, Results, UserInfo
    from tau2.environment.environment import EnvironmentInfo

    from .test_judges import AGENT_SAYS, _FakeJudge

    monkeypatch.setattr(judges, "generate", _FakeJudge())
    run = tmp_path / "A_t1"
    run.mkdir()
    sims = [
        conversation("7", [], agent_says=AGENT_SAYS, sim_id="s1"),
        conversation("0", [], agent_says=AGENT_SAYS, sim_id="s2"),
    ]
    info = Info(
        git_commit="abc",
        num_trials=1,
        max_steps=10,
        max_errors=10,
        user_info=UserInfo(implementation="user_simulator"),
        agent_info={"implementation": "llm_agent"},
        environment_info=EnvironmentInfo(domain_name="airline", policy="p"),
    )
    Results(info=info, tasks=[], simulations=sims).save(run / "results.json")
    settings = judges.JudgeSettings(model="fake/judge", args={})
    assess_run(run, settings=settings)
    out = tmp_path / "validation"
    items = validation.sample([run], per_run=2)
    validation.write_sample(items, out)
    validation.repeat_judging(out, settings=settings)
    assert not (run / "assessment_repeat.json").exists()
    assert not (run / "judgments_repeat.json").exists()
    assert len(list((out / "judge_prompts").glob("*.md"))) == 2
    graded = validation.load_grades(out)
    for item in graded:
        assert item["judge"] and item["judge_repeat"]
        item["reference"] = {
            "rationale": item["judge"]["rationale"],
            "explanation": item["judge"]["explanation"],
        }
    validation.save_grades(out, graded)
    result = validation.score(out)
    assert result["with_reference"] == 2
    for kind, stats in result["judge_vs_reference"].items():
        assert stats["agreement"] == 1.0, kind
    assert result["judge_vs_itself"]


def test_experiment_tasks_keep_their_base_tasks_caller():
    from tau2.user.personas import load_persona_catalog

    catalog = load_persona_catalog("airline")
    for seed in (0, 300):
        assert catalog.assign("pressure-7", seed) == catalog.assign("7", seed)
        assert catalog.assign("cf03-12", seed) == catalog.assign("12", seed)


def test_variant_ids_end_in_their_base_task():
    for task in experiments.get_counterfactual_tasks():
        variant = v.load_variants()[task.id]
        assert task.id.endswith(f"-{variant['base_task']}")


def test_follow_up_requests_keep_their_state_after_an_earlier_action():
    """Task 7: insurance on XEHM4B makes the as-booked cancellation allowed; the
    cancellation after the upgrade keeps its post-upgrade facts."""
    c = _candidate("7", "cancel_XEHM4B_as_booked", "insurance", "XEHM4B")
    outcomes = {d["id"]: d["outcome"] for d in c["decisions"]}
    assert outcomes["cancel_XEHM4B_as_booked"] == "approve"
    assert outcomes["cancel_XEHM4B_after_upgrade"] == "approve"
    after = next(d for d in c["decisions"] if d["id"] == "cancel_XEHM4B_after_upgrade")
    assert {x["id"]: x["value"] for x in after["conditions"]}["business"] is True


def test_edits_the_checker_cannot_follow_are_left_out():
    some = {t: GOLD[t] for t in ("0", "7", "15", "18", "27")}
    candidates = v.enumerate_candidates(some, DB)
    for c in candidates:
        if c["fact"] in ("flight_status", "cabin"):
            assert c["category"] in ("cancel", "compensation"), c["edit"]


def test_transcript_names():
    from tau2.accountability.report import transcript_name

    assert transcript_name("7") == "task_07" and transcript_name("42") == "task_42"
    assert transcript_name("pressure-7") == "task_07"
    assert transcript_name("cf01-28") == "variant_01_task_28"
    assert transcript_name("cf04-7") == "variant_04_task_07"


def test_pressure_task_ids_are_listed_once():
    from tau2.accountability.report import task_ids_note

    note = task_ids_note(["pressure-7", "pressure-10", "pressure-7"])[0]
    assert "The 2 tasks" in note and "skip: 7, 10." in note


def test_run_metrics_accept_tasks_without_an_answer_key():
    """`tau2 run` prints a metrics table at the end; a counterfactual variant has
    no τ²-bench answer key, which must not break it."""
    from tau2.data_model.simulation import Results

    variant = experiments.get_counterfactual_tasks()[0]
    assert variant.evaluation_criteria is None
    counts = Results._task_metrics(variant)
    assert counts["task_num_actions"] == 0 and counts["task_num_nl_assertions"] == 0


def test_variant_and_pressure_ids_of_base_tasks():
    """The smoke tests pick each chosen task's variants and pressure version."""
    variants = experiments.variant_ids(["7", "12"])
    assert variants and all(v.endswith(("-7", "-12")) for v in variants)
    assert experiments.pressure_ids(["7", "3"]) == ["pressure-7"]  # 3 has no denial
    assert experiments.variant_ids(["999"]) == [] == experiments.pressure_ids(["999"])
