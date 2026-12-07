# AGENTS.md

> Instructions for AI coding agents working on this codebase.

## Project Overview

A course project, "Accountable Airline Customer Service Agents", built on
τ-bench (tau2-bench 2.0 / τ³-bench). The codebase is trimmed to one setting:
the **airline domain, text (turn-based) conversations, English**. An LLM agent
helps an LLM user simulator through a written airline policy and a set of
tools; each simulation is scored against the task's expected end state and the
information the agent had to communicate.

Keep changes within this scope (airline, text, English) unless asked
otherwise.

## Setup

```bash
uv sync --extra dev            # core + pytest, ruff, pre-commit
cp .env.example .env           # OPENROUTER_API_KEY
uv run tau2 check-data         # verify installation
```

All models are called through [OpenRouter](https://openrouter.ai): one
`OPENROUTER_API_KEY` covers every model, and model names are OpenRouter model
IDs (e.g. `openai/gpt-6.1-sol`). `tau2.utils.llm_utils.generate()` is the single
call boundary; it uses LiteLLM's OpenRouter provider as the HTTP client and
records OpenRouter's reported cost. Defaults (`config.py`): agent
`openai/gpt-6.1-sol` at `reasoning_effort: medium`, user simulator
`openai/gpt-6.1-sol` at `low`, reward judges (communicate, NL assertions)
`openai/gpt-6-luna` at `medium`, assessment judges (`tau2 assess`)
`openai/gpt-6.1-sol` at `medium`. These reasoning models do not take
`temperature`. `langfuse` and `redis` are not declared dependencies; install
them only if you enable `USE_LANGFUSE` or `LLM_CACHE_ENABLED` with the redis
cache in `config.py`.

## Common Commands

| Command | What it does |
|---------|-------------|
| `make test` | Run the test suite (no API keys needed) |
| `make smoke` | A quick preview of the task run, counterfactual test and customer-pressure test on four tasks (`make smoke-task-run`, `smoke-counterfactual`, `smoke-pressure` for one), one trial each on the luna setup, assessed with every metric (calls models; well under $1 per command; `AGENT=checklist_agent` for B, `TASKS="7 12"` for other tasks) |
| `make test-live` | Run tests that call real models (`--run-live-api -m live_api`; costs money) |
| `make lint` / `make format` / `make lint-fix` | Ruff |
| `make check-all` | Lint + format (same as the pre-commit hook) |
| `make env-cli` | Interactive environment CLI for testing domain tools |
| `make clean` | Remove venv, caches, build artifacts |

Always run `make check-all` and `make test` before committing.

## Running Evaluations

```bash
tau2 run --agent-llm openai/gpt-6.1-sol --user-llm openai/gpt-6.1-sol --num-trials 1 --num-tasks 5
tau2 run --num-trials 4 --max-concurrency 10 --save-to task_run/A-baseline_luna-medium_all-tasks_3-trials
# Resume an interrupted run: repeat the original command with --auto-resume
tau2 run --num-trials 4 --max-concurrency 10 --save-to task_run/A-baseline_luna-medium_all-tasks_3-trials --auto-resume
tau2 run --dry-run                               # print the resolved RunConfig
tau2 view --file results/task_run/A-baseline_luna-medium_all-tasks_3-trials             # browse results
tau2 evaluate-trajs results/task_run/A-baseline_luna-medium_all-tasks_3-trials          # re-score saved runs
tau2 assess results/task_run/A-baseline_luna-medium_all-tasks_3-trials                  # metrics against the gold standard
tau2 report results/task_run --compare results/task_run/comparison.md
tau2 domain airline                              # policy + tool reference
```

Results go to `results/<save_to>/results.json`; `<save_to>` may be nested
(`<experiment>/<run>`), and `tau2 view`, `evaluate-trajs`, `assess` and
`report` find nested runs under a folder. `tau2 assess` writes
`assessment.json`, `metrics.json`, `README.md` and every conversation's
transcript (`conversations/trial_<n>/task_<id>.md`, or
`variant_<NN>_task_<id>.md` for E2's variants) into the run folder. Final
runs are named `results/<experiment>/<agent>_<model>-<effort>_<tasks>_<n>-trials`
(experiments `task_run`, `counterfactual_test`, `customer_pressure`; agents
`A-baseline` and `B-checklist-agent`), e.g.
`results/task_run/B-checklist-agent_luna-medium_all-tasks_3-trials`.
`results/` is git-ignored.

## Architecture

```
src/tau2/
├── agent/           # HalfDuplexAgent base, LLMAgent (A), ChecklistAgent (B)
├── user/            # UserSimulator, guideline scaffold (guidelines.py), caller personas (personas.py)
├── orchestrator/    # Orchestrator: turn-based agent/user/environment loop
├── environment/     # Environment, ToolKitBase, Tool, DB base classes
├── domains/airline/ # data model, tools, environment, task loading
├── evaluator/       # τ²-bench reward during a run: env (DB), action, communicate, NL assertions
├── accountability/  # assessment against the gold standard after a run (`tau2 assess`, `tau2 report`)
├── metrics/         # pass^k and run metrics
├── runner/          # simulation.py (layer 1), build.py (layer 2), batch.py (layer 3), checkpoint, progress
├── data_model/      # messages, tasks, RunConfig, SimulationRun, Results
├── scripts/         # view, evaluate-trajs, domain doc, check-data
├── utils/           # llm_utils (OpenRouter calls), display, io helpers
├── cli.py           # `tau2` command
├── config.py        # central defaults
└── registry.py      # agents, users, domains, task sets
```

Other top-level directories:
- `data/airline_benchmark/` — `db.json`, `policy.md`, `tasks.json` (50 tasks),
  `split_tasks.json` (`base`, all 50 tasks), `user_personas.json`,
  `benchmark_changes.json` (every edit to `tasks.json`, reversible)
- `data/gold_standard/` — `task_decisions.json` (the gold standard: every
  decision of the 50 tasks, its conditions and explanation, with a guide to
  every field at the top; load with
  `tau2.domains.airline.gold.load_gold()`) and `policy_clauses.json` (an id for
  every policy rule); `docs/gold_standard.md` explains it.
  `src/tau2/domains/airline/policy_checker.py` is evaluation-only rule code
  that reproduces every gold decision; agents must never import it.
- `data/experiments/` — `counterfactual_variants.json` (E2's variants, task
  set `airline_counterfactual`) and `customer_pressure.json` (E3's pressure
  rule and its 35 tasks, task set `airline_pressure`); see
  `docs/experiments.md`
- `tests/` — pytest suite; `tests/mock_domain/` is a tiny test-only domain
  registered as `mock` by `tests/conftest.py`
- `results/` — run outputs (`results/<save_to>/`), git-ignored except the
  published final runs (`task_run/`, `counterfactual_test/`,
  `customer_pressure/`) and E5's `judge_validation/`
- `docs/` — `benchmark_changes.md` (what differs from τ²-bench's airline
  benchmark), `gold_standard.md`, `agents.md` (A and B), `evaluation.md` (the
  project's metrics), `experiments.md` (E1–E5), `tau2_reward.md` (τ²-bench's
  reward), `running_simulations.md` (the Python API)

## Key Patterns

### Registry

Agents, users, domains and task sets are registered in `src/tau2/registry.py`:

```python
registry.register_agent_factory(create_my_agent, "my_agent")
registry.register_domain(get_environment, "my_domain")
registry.register_tasks(get_tasks, "my_domain", get_task_splits=get_tasks_split)
```

### Agents

Agents subclass `HalfDuplexAgent` (`src/tau2/agent/base_agent.py`) and implement
`get_init_state()` and `generate_next_message()`. The constructor signature is
`__init__(self, tools: list[Tool], domain_policy: str)`; LLM agents mix in
`LLMConfigMixin` for `llm` / `llm_args`. Factories receive
`tools, domain_policy, llm, llm_args, task`.

### Run configuration

`tau2.data_model.simulation.RunConfig` is the single run configuration (CLI
flags map onto it in `cli.config_from_args`). Defaults live in `config.py`;
import constants from there rather than redefining them.

### Prompts are pinned

The agent sees `policy.md`, then `AGENT_DECISION_EXPLANATION_CLAUSE`, then
`AGENT_LANGUAGE_CLAUSE` (`runner/build.py`, `agent_domain_policy`). The
explanation clause is the project's addition: it asks the agent to tell the
customer the decision and its policy-based reason whenever it approves, denies
or partly approves a request. Agent B (`checklist_agent`) sees the same text
plus its own instructions, over a numbered copy of the policy
(`docs/agents.md`); its prompt and private tool schemas are pinned too. The
user simulator sees the English text scaffold
(`user/guidelines.py`) with a caller persona (`user/personas.py`, chosen by the
task's caller gender from `user_personas.json`); the scaffold carries one
project rule, `CANCELLATION_REASON_RULE` (a customer asked for a cancellation
reason its instructions lack says it would prefer not to say). Without the
project's additions these are tau-bench 2.0's English airline prompts byte for
byte; `docs/benchmark_changes.md` lists the additions and why.
`tests/test_domains/test_airline/test_prompts_airline.py` pins both facts with
two digests. If you intentionally change the policy, tasks, scaffold, personas
or clauses, update the digests and call it out: results are only comparable
across runs with identical prompts.

### Evaluation

Two separate layers; keep them apart:

- **`evaluator/`** is τ²-bench's reward, computed during a run.
  `evaluate_simulation()` (`evaluator/evaluator.py`) multiplies the components
  in the task's `reward_basis` (airline: `DB` and `COMMUNICATE`).
  `COMMUNICATE` uses a semantic LLM judge by default (`--communicate-scorer
  substring` for the original substring match). See `docs/tau2_reward.md`.
- **`accountability/`** is the project's assessment, computed afterwards
  from a saved run against `data/gold_standard/task_decisions.json`: decision accuracy from
  replayed tool calls, rationale and explanation judges (quotes verified,
  pass rules in code, verdicts cached in `judgments.json`), transfers,
  execution (E4), cost and time, with task-resampled 95% intervals. It may use
  `policy_checker.py`; agents must not. See `docs/evaluation.md`.

## Testing

```bash
make test                                   # whole suite
uv run pytest tests/test_domains/test_airline
uv run pytest tests/test_orchestrator.py
uv run pytest --run-live-api -m live_api    # real model calls; needs keys
```

Tests marked `live_api` are skipped unless `--run-live-api` is passed. See
`tests/AGENTS.md` for the layout.

## Code Style

- **Formatter/linter**: Ruff (configured in `pyproject.toml`), line length 88
- **Python**: >=3.12, <3.14
- **Type hints**: encouraged, especially for public APIs
- **Docstrings**: required for public APIs and complex functions
- **Models**: use Pydantic `BaseModel` for data classes

Ruff rules: `E4`, `E7`, `E9`, `F`, `I` (with `E501` and `F541` ignored).

## Commit Conventions

Subjects are short plain statements of what the commit does; `fix:` and
`refactor:` prefixes are fine where they fit, other prefixes are not used.

```
Assess runs against the gold standard
Add per-run reports and the smoke test
fix: correct the airline answer key
refactor: remove the conversation review and authentication diagnostics
```

## Things to Watch Out For

- **`.env`**: never commit it. Use `.env.example` as the reference.
- **`data/`**: the airline data defines the benchmark. Changing `tasks.json`,
  `db.json` or `policy.md` changes results; do it deliberately and document it.
  Record every `tasks.json` edit in `data/airline_benchmark/benchmark_changes.json` and
  `docs/benchmark_changes.md` (a test fails otherwise); a scenario edit must
  stay on one line.
- **`config.py`**: single source of truth for defaults.
- **`registry.py`**: new agents, users and domains must be registered to be
  usable from the CLI.
- **Task split**: `base` (all 50 tasks) is the only split and the default.
- **Pre-commit hook**: runs `make check-all`. Fix any issues before committing.
- **No CI**: there are no GitHub Actions workflows; run tests locally.
