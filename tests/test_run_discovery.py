"""Saved runs are found under results/, including nested <experiment>/<run> folders."""

from pathlib import Path

from tau2.scripts.view_simulations import get_available_simulations
from tau2.utils.io_utils import expand_paths, find_run_dirs


def _run(path: Path, *, directory_format: bool = False) -> Path:
    path.mkdir(parents=True)
    (path / "results.json").write_text("{}")
    if directory_format:
        (path / "simulations").mkdir()
        (path / "simulations" / "sim_1.json").write_text("{}")
    (path / "artifacts" / "task_0").mkdir(parents=True)
    (path / "artifacts" / "task_0" / "llm_log.json").write_text("{}")
    return path


def _results_tree(root: Path) -> dict[str, Path]:
    return {
        "top": _run(root / "first-run"),
        "nested": _run(
            root / "task_run" / "A-baseline_luna-medium_all-tasks_3-trials",
            directory_format=True,
        ),
        "sibling": _run(
            root / "task_run" / "B-checklist-agent_luna-medium_all-tasks_3-trials"
        ),
        "deep": _run(root / "pilot" / "customer" / "low_4tasks_t3"),
    }


def test_find_run_dirs_finds_nested_runs_only(tmp_path):
    runs = _results_tree(tmp_path)
    assert find_run_dirs(tmp_path) == sorted(runs.values())
    assert find_run_dirs(runs["nested"]) == [runs["nested"]]
    assert find_run_dirs(tmp_path / "task_run") == [runs["nested"], runs["sibling"]]


def test_evaluate_trajs_paths_collect_each_runs_results_file(tmp_path):
    runs = _results_tree(tmp_path)
    files = expand_paths([str(tmp_path)], extension=".json")
    assert files == sorted(str(run / "results.json") for run in runs.values())


def test_viewer_lists_nested_runs(tmp_path):
    runs = _results_tree(tmp_path)
    assert get_available_simulations(tmp_path) == [
        runs["top"] / "results.json",
        runs["deep"] / "results.json",
        runs["nested"] / "results.json",
        runs["sibling"] / "results.json",
    ]
