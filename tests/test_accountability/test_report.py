"""tau2 assess / tau2 report on a small saved run (no judges, no LLM calls)."""

import json

from tau2.accountability.assess import ASSESSMENT_FILE, assess_run
from tau2.accountability.report import comparison_markdown, write_report
from tau2.data_model.simulation import Info, Results, UserInfo
from tau2.environment.environment import EnvironmentInfo

from .conftest import conversation


def _save_run(path):
    simulations = [
        conversation("7", [("cancel_reservation", {"reservation_id": "59XX6W"})]),
        conversation(
            "0", [("transfer_to_human_agents", {"summary": "x"})], sim_id="sim0"
        ),
    ]
    info = Info(
        git_commit="abc",
        num_trials=1,
        max_steps=10,
        max_errors=10,
        user_info=UserInfo(implementation="user_simulator", llm="u"),
        agent_info={"implementation": "llm_agent", "llm": "a"},
        environment_info=EnvironmentInfo(domain_name="airline", policy="p"),
    )
    path.mkdir(parents=True)
    Results(info=info, tasks=[], simulations=simulations).save(path / "results.json")


def test_assess_and_report_a_run(tmp_path):
    run = tmp_path / "main" / "A_t1"
    _save_run(run)
    assessment = assess_run(run, use_judges=False)
    assert (run / ASSESSMENT_FILE).exists()
    assert {s.task_id for s in assessment.simulations} == {"0", "7"}

    metrics = write_report(run)
    assert json.loads((run / "metrics.json").read_text()) == json.loads(
        json.dumps(metrics)
    )
    readme = (run / "README.md").read_text()
    assert "| Decision accuracy |" in readme
    assert "What the metrics mean" in readme and "**Decision accuracy**:" in readme
    assert "## Per task" in readme
    # Both conversations have an error (task 7: the follow-up upgrade was not
    # done; task 0: a transfer the policy does not require), each linked.
    assert "(conversations/trial_1/task_07.md)" in readme
    assert "(conversations/trial_1/task_00.md)" in readme
    transcript = (run / "conversations" / "trial_1" / "task_07.md").read_text()
    assert "wrongful denial" in transcript and "cancel_reservation" in transcript


def test_comparison_of_a_run_with_itself(tmp_path):
    run = tmp_path / "A_t1"
    _save_run(run)
    assess_run(run, use_judges=False)
    text = comparison_markdown([run, run])
    assert "## Paired differences" in text
    assert "+0.0 pp" in text


def test_conversations_of_a_since_changed_task_are_not_assessed(tmp_path):
    from tau2.domains.airline.environment import get_tasks

    run = tmp_path / "old"
    _save_run(run)
    results = Results.load(run / "results.json")
    task = next(t for t in get_tasks(task_split_name=None) if t.id == "7")
    old = task.model_copy(deep=True)
    old.user_scenario.instructions.task_instructions += " (older wording)"
    results.tasks = [old]
    results.save(run / "results.json")
    assessment = assess_run(run, use_judges=False)
    assert {s.task_id for s in assessment.simulations} == {"0"}
    assert any("scenario has changed" in reason for reason in assessment.skipped)


def test_reports_replace_old_transcripts(tmp_path):
    run = tmp_path / "A_t1"
    _save_run(run)
    assess_run(run, use_judges=False)
    stale = run / "conversations" / "trial_9" / "task_99.md"
    stale.parent.mkdir(parents=True, exist_ok=True)
    stale.write_text("old")
    write_report(run)
    assert not stale.exists() and not stale.parent.exists()
    # Every conversation gets a transcript, also those without an error.
    assert len(list((run / "conversations").rglob("*.md"))) == 2


def test_judged_and_unjudged_transfer_rates_are_not_compared(tmp_path):
    from tau2.accountability.assess import RunAssessment

    a, b = tmp_path / "a" / "run", tmp_path / "b" / "run"
    for run in (a, b):
        _save_run(run)
        assess_run(run, use_judges=False)
    judged = RunAssessment.load(b / ASSESSMENT_FILE)
    for sim in judged.simulations:
        sim.judged = True
    judged.save(b / ASSESSMENT_FILE)
    text = comparison_markdown([a, b])
    assert "not comparable" in text and "(no judges)" in text
    assert "| a/run |" in text and "| b/run |" in text  # same folder names


def test_runs_are_found_from_a_results_file_or_not_at_all(tmp_path):
    from tau2.utils.io_utils import find_run_dirs

    run = tmp_path / "A_t1"
    _save_run(run)
    assert find_run_dirs(run / "results.json") == [run]
    assert find_run_dirs(tmp_path / "missing") == []


def test_published_files_drop_raw_responses_and_unzip_to_the_run(tmp_path):
    import gzip

    from tau2.accountability.report import publish_files

    run = tmp_path / "A_t1"
    _save_run(run)
    data = json.loads((run / "results.json").read_text())
    data["simulations"][0]["messages"][-1]["raw_data"] = {"big": "x" * 1000}
    (run / "results.json").write_text(json.dumps(data))
    assess_run(run, use_judges=False)
    written = {p.name for p in publish_files(run)}
    assert written == {"results.json.gz", "assessment.json.gz"}
    restored = json.loads(gzip.decompress((run / "results.json.gz").read_bytes()))
    assert all(
        "raw_data" not in m for s in restored["simulations"] for m in s["messages"]
    )
    assert len(restored["simulations"]) == len(data["simulations"])


def test_renamed_agents_show_their_current_name():
    from tau2.accountability.report import agent_name

    assert agent_name("llm_agent") == "`llm_agent`"
    assert agent_name("self_check_agent").startswith("`checklist_agent` (recorded as")


def test_each_run_is_compared_with_the_baseline_on_its_model():
    """A and B on two models: B is compared with A on the same model, and A on
    the second model with A on the first."""
    from tau2.accountability.assess import RunAssessment
    from tau2.accountability.report import comparison_references

    def run(model):
        return RunAssessment.model_construct(
            run_info={"agent_llm": model, "agent_llm_args": {"effort": "medium"}}
        )

    a_luna, a_sol, b_luna, b_sol = run("luna"), run("sol"), run("luna"), run("sol")
    assert comparison_references([a_luna, a_sol, b_luna, b_sol]) == [None, 0, 0, 1]
    assert comparison_references([a_luna, b_luna]) == [None, 0]
