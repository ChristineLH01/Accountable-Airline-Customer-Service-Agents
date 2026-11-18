"""The airline agent and user-simulator prompts are pinned.

They are tau-bench 2.0's English airline prompts (English text run, default
seed) plus the project's additions, listed in ``_without_project_additions``:
the agent's policy also carries ``AGENT_DECISION_EXPLANATION_CLAUSE``, the
user simulator's scaffold carries ``CANCELLATION_REASON_RULE``, and the
scenario edits recorded in ``data/airline/benchmark_changes.json`` reach the
user simulator's prompt.
``TAU_BENCH_2_ENGLISH_AIRLINE_PROMPTS_SHA256`` is the digest of the unmodified
tau-bench 2.0 prompts and must still match once the additions are removed;
``PROJECT_AIRLINE_PROMPTS_SHA256`` pins the prompts as they are sent. If a
change to the policy, tasks, scaffold, personas or clauses is intended, update
the digests and say so in the change description: results are only comparable
between runs with identical prompts.
"""

import hashlib
import json

from tau2.data_model.simulation import RunConfig
from tau2.domains.airline.benchmark_changes import (
    load_benchmark_changes,
    scenario_text_changes,
)
from tau2.run import get_tasks
from tau2.runner.build import (
    AGENT_DECISION_EXPLANATION_CLAUSE,
    AGENT_LANGUAGE_CLAUSE,
    build_orchestrator,
)
from tau2.user.guidelines import CANCELLATION_REASON_RULE
from tau2.user.personas import load_persona_catalog

TAU_BENCH_2_ENGLISH_AIRLINE_PROMPTS_SHA256 = (
    "5babeadd9f68e53f9493cafa2d57cb4c81c06c606249aba931e778c7d1a22e44"
)
PROJECT_AIRLINE_PROMPTS_SHA256 = (
    "a7dda7248c85f2ec6e19a2b64dd66cd579772ed27b2dbfe54b0c3df16b856070"
)


def _task_ids() -> list[str]:
    return [task.id for task in get_tasks("airline")]


def _system_prompts() -> tuple[list[str], list[str]]:
    config = RunConfig()
    agent_prompts, user_prompts = [], []
    for task in get_tasks("airline"):
        orchestrator = build_orchestrator(config, task)
        agent_prompts.append(orchestrator.agent.system_prompt)
        user_prompts.append(orchestrator.user.system_prompt)
    return agent_prompts, user_prompts


def _digest(agent_prompts: list[str], user_prompts: list[str]) -> str:
    return hashlib.sha256(
        json.dumps([agent_prompts, user_prompts]).encode()
    ).hexdigest()


def _without_project_additions(
    agent_prompts: list[str], user_prompts: list[str]
) -> tuple[list[str], list[str]]:
    """The prompts with every project addition removed (each exactly once)."""
    agent = [
        prompt.replace("\n\n" + AGENT_DECISION_EXPLANATION_CLAUSE, "", 1)
        for prompt in agent_prompts
    ]
    user = [
        prompt.replace("\n" + CANCELLATION_REASON_RULE, "", 1)
        for prompt in user_prompts
    ]
    scenario_changes = scenario_text_changes(load_benchmark_changes())
    for i, task_id in enumerate(_task_ids()):
        for change in scenario_changes.get(task_id, []):
            assert user[i].count(change.changed) == 1, change.id
            user[i] = user[i].replace(change.changed, change.original, 1)
    return agent, user


def test_prompts_are_pinned():
    agent_prompts, user_prompts = _system_prompts()
    assert _digest(agent_prompts, user_prompts) == PROJECT_AIRLINE_PROMPTS_SHA256


def test_prompts_are_tau_bench_2_english_plus_project_additions():
    agent_prompts, user_prompts = _system_prompts()
    original = _without_project_additions(agent_prompts, user_prompts)
    assert _digest(*original) == TAU_BENCH_2_ENGLISH_AIRLINE_PROMPTS_SHA256


def test_prompt_components():
    agent_prompts, user_prompts = _system_prompts()
    catalog = load_persona_catalog("airline")
    clauses = (
        AGENT_DECISION_EXPLANATION_CLAUSE
        + "\n\n"
        + AGENT_LANGUAGE_CLAUSE
        + "\n</policy>"
    )
    assert all(prompt.endswith(clauses) for prompt in agent_prompts)
    assert all(
        prompt.count(AGENT_DECISION_EXPLANATION_CLAUSE) == 1 for prompt in agent_prompts
    )
    assert all(prompt.count(CANCELLATION_REASON_RULE) == 1 for prompt in user_prompts)
    # Task 0's caller (Emma Kim) is female; every task names exactly one persona.
    assert "You are a female customer (she/her)." in user_prompts[0]
    for prompt in user_prompts:
        assert "<PERSONA_GUIDELINES>" not in prompt
        matches = [
            persona_id
            for persona_id, persona in catalog.personas.items()
            if persona.gender_guidance in prompt
        ]
        assert len(matches) == 1


def test_persona_assignment_follows_caller_gender():
    catalog = load_persona_catalog("airline")
    assert len(catalog.caller_genders) == 50
    for task_id, gender in catalog.caller_genders.items():
        for seed in (0, 300, 12345):
            assert catalog.assign(task_id, seed).gender == gender
    # Tasks without a recorded caller gender still get a deterministic persona.
    assert catalog.assign("new-task", 300) == catalog.assign("new-task", 300)
