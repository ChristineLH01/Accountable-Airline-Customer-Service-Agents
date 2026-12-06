# Accountable Airline Customer Service Agents

[![python](https://img.shields.io/badge/Python-3.12%2B-blue.svg?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

## Overview

Airline customer-service agents decide whether a customer's request is
eligible under a written policy: cancellations, flight and cabin changes,
baggage, refunds and compensation. Membership tier, cabin class, booking time,
insurance and flight status can all matter at once. This project studies
**accountable** eligibility decisions: whether an agent decides correctly,
checks every policy condition that matters, explains its decision to the
customer, and decides consistently.

It is built on the **airline domain of
[τ²-bench](https://github.com/sierra-research/tau2-bench)** (the τ³-bench
release) in its **text, English** setting. An LLM **agent** helps a simulated
**customer** (an LLM user simulator) following a task scenario. The agent sees
the airline policy and acts on a flight database through tools.

| Component | Where | Notes |
|---|---|---|
| Airline domain | `src/tau2/domains/airline/`, `data/airline/` | Flight database, agent policy, 14 tools, 50 tasks |
| Agents | `src/tau2/agent/` | A, `llm_agent` (the standard tool-calling LLM agent), and B, `self_check_agent` (adds a request ledger, a self-built eligibility checklist and a gate on its own actions); see [docs/agents.md](docs/agents.md) |
| User simulator | `src/tau2/user/` | LLM customer that follows the task scenario, with one of two English caller personas |
| Orchestrator | `src/tau2/orchestrator/` | Turn-based loop between agent, customer and environment |
| Evaluator | `src/tau2/evaluator/` | τ²-bench's reward, computed during a run: database end-state check, communicated-information judge, action and NL-assertion checks |
| Assessment | `src/tau2/accountability/` | The project's metrics, computed afterwards against the gold standard: decision, rationale and explanation accuracy, transfers, execution; per-run reports |
| Runner and CLI | `src/tau2/runner/`, `src/tau2/cli.py` | Batch runs with concurrency, retries, checkpointing and resume; the `tau2` command |
| Metrics and viewer | `src/tau2/metrics/`, `src/tau2/scripts/` | pass^k metrics, interactive results browser |

**Differences from τ²-bench.** The agent and the customer receive tau-bench
2.0's English airline prompts with two additions: every agent is asked to tell
the customer each decision and its policy-based reason, and the customer may
decline to give a cancellation reason that its scenario does not contain. Four
tasks are corrected: one answer key that broke the policy (task 39) and three
scenarios that were ambiguous or left out facts the customer needs (tasks 19,
35 and 44). [docs/benchmark_changes.md](docs/benchmark_changes.md) explains
every change. Tests pin the prompts and check that undoing the recorded
changes gives back tau-bench 2.0's prompts and task file exactly.

## Quick start

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/),
Python 3.12 or 3.13, and an [OpenRouter](https://openrouter.ai) API key.

```bash
git clone https://github.com/ChristineLH01/Accountable-Airline-Customer-Service-Agents.git
cd Accountable-Airline-Customer-Service-Agents
uv sync --extra dev            # installs the `tau2` command and test tools
cp .env.example .env           # then set OPENROUTER_API_KEY in .env
uv run tau2 check-data         # verifies the data directory
```

Smoke test: run the agent on one task, assess it with every metric and write
its report (a few cents):

```bash
make smoke                     # writes results/smoke/llm_agent_task7_t1/README.md
make smoke AGENT=self_check_agent   # the same for agent B
uv run tau2 view --file results/smoke/llm_agent_task7_t1
```

All models are called through OpenRouter, so one `OPENROUTER_API_KEY` covers
every model. Model names are OpenRouter model IDs (e.g. `openai/gpt-6.1-sol`,
`openai/gpt-6-luna`); see [openrouter.ai/models](https://openrouter.ai/models).

## Running experiments

```bash
# One configuration on all 50 tasks, 3 trials each, 4 conversations in parallel
uv run tau2 run --agent llm_agent \
  --agent-llm openai/gpt-6-luna --agent-llm-args '{"reasoning_effort": "medium"}' \
  --num-trials 3 --max-concurrency 4 --save-to main/A-luna_all50_t3

# Agent B on the same configuration
uv run tau2 run --agent self_check_agent \
  --agent-llm openai/gpt-6-luna --agent-llm-args '{"reasoning_effort": "medium"}' \
  --num-trials 3 --max-concurrency 4 --save-to main/B-luna_all50_t3

# Selected tasks
uv run tau2 run --task-ids 0 5 12 --save-to scratch/three-tasks

# Resume an interrupted run: repeat the original command with --auto-resume
uv run tau2 run --agent llm_agent \
  --agent-llm openai/gpt-6-luna --agent-llm-args '{"reasoning_effort": "medium"}' \
  --num-trials 3 --max-concurrency 4 --save-to main/A-luna_all50_t3 --auto-resume

# Print the resolved configuration without making any calls
uv run tau2 run --dry-run
```

The experiments (E1–E5) and their commands are in
[docs/experiments.md](docs/experiments.md); E2 and E3 use the task sets
`airline_counterfactual` and `airline_pressure` (`--task-set-name`).

Runs are saved to `results/<save-to>/` (git-ignored). Name them
`<experiment>/<config>_<tasks>_t<trials>`, e.g. `main/A-luna_all50_t3`. A
resumed run takes its settings from the command line, so repeat every original
flag.
`uv run tau2 run --help` lists every option. Defaults come from
`src/tau2/config.py`:

| Setting | Default |
|---|---|
| Agent model | `openai/gpt-6.1-sol`, `reasoning_effort: medium` (`--agent-llm`, `--agent-llm-args`) |
| Customer (user simulator) model | `openai/gpt-6.1-sol`, `reasoning_effort: low` (`--user-llm`, `--user-llm-args`) |
| Judges: communicated information, NL assertions | `openai/gpt-6-luna`, `reasoning_effort: medium` (`--communicate-judge` overrides the first) |
| Assessment judges (`tau2 assess`) | `openai/gpt-6.1-sol`, `reasoning_effort: medium` (`--judge-model`, `--judge-args`) |
| Trials / concurrency / seed / max steps | 1 / 3 / 300 / 200 |

OpenRouter rate limits are handled automatically: a rate-limited call waits
until the limit resets and is sent again.

Other commands:

| Command | What it does |
|---|---|
| `tau2 assess <runs>` | Assess runs against the gold standard; writes `assessment.json`, `metrics.json` and `README.md` per run (`--no-judges` for the code-only metrics) |
| `tau2 report <runs> --compare FILE` | Rewrite run reports without calling the judges; compare runs |
| `tau2 validate-judges sample/repeat/score` | Judge validation: sample assessed conversations, judge them again, score agreement with reference grades |
| `tau2 view` | Browse runs: metrics, conversations, tasks, run configuration |
| `tau2 evaluate-trajs <paths>` | Re-score saved runs (e.g. after editing tasks, with `--fresh-tasks`) |
| `tau2 domain airline` | Print the airline policy and the tool reference |
| `tau2 convert-results <path>` | Convert results between one JSON file and a directory of files |
| `make env-cli` | Use the airline tools directly from a terminal |

## Evaluation

Each run is scored twice ([docs/evaluation.md](docs/evaluation.md)):

- **τ²-bench's reward**, during the run: 1 only if the final flight database
  equals the answer key's and every required fact was conveyed (semantic LLM
  judge), as described in [docs/tau2_reward.md](docs/tau2_reward.md).
- **The project's assessment**, afterwards (`tau2 assess`), against the gold
  standard ([docs/gold_standard.md](docs/gold_standard.md)), request by
  request:

| Metric | What it measures | How |
|---|---|---|
| Decision accuracy | What the agent *did* on each request: approve, deny, transfer | In code, from the replayed tool calls |
| Rationale accuracy | Whether it checked every deciding policy condition with the right value | LLM judge on the agent's full record; quotes verified |
| Explanation accuracy | Whether it told the customer the decision and every required reason, with no false claim | LLM judge on the customer-visible conversation; quotes verified; pass rule in code |
| Unwarranted transfers | Hand-offs the policy does not require and the customer did not ask for | In code, plus the judge for customer requests |
| Execution accuracy, task success | Whether approvals were carried out exactly; whether the final database is an accepted end state | In code |

Every rate has a 95% interval from resampling tasks; consistency over trials
is pass^k of the strict per-conversation score (every decision right, no
unrequested action and no action against the policy). The
agent's cost is reported per conversation, in total and per correct decision,
and its generation time per conversation and in total.

## Results

Each run writes `results/<save-to>/results.json`: the run configuration, the
tasks, and every conversation with its messages, tool calls, cost, timing,
termination reason, caller persona and `reward_info`. When the model provider
returns a reasoning summary, the agent's message records it in
`reasoning_content`; it is never sent back to the model. `tau2 view` shows the
metrics and each conversation. `tau2 assess` adds `assessment.json`,
`metrics.json` and a `README.md` with the run's settings, metrics, a per-task
table and links to the transcripts of conversations with errors
(`conversations/`); `tau2 report --compare results/comparison.md` compares
runs.

## Repository layout

```
data/airline/                db.json, policy.md, tasks.json, split_tasks.json, user_personas.json,
                             benchmark_changes.json (every edit to tasks.json)
data/gold/                   gold.json (gold standard), policy_clauses.json (policy rule ids)
results/                     run outputs (git-ignored)
src/tau2/
├── agent/                   LLMAgent (A), SelfCheckAgent (B), HalfDuplexAgent base
├── user/                    UserSimulator, guideline scaffold, English caller personas
├── orchestrator/            turn-based Orchestrator
├── environment/             Environment, toolkit and DB base classes
├── domains/airline/         airline data model, tools, environment
├── evaluator/               τ²-bench reward evaluators (during a run)
├── accountability/          assessment against the gold standard (after a run), reports
├── metrics/                 pass^k and run metrics
├── runner/                  build / run / batch layers, checkpointing
├── data_model/              messages, tasks, run config, results
├── scripts/                 view, evaluate-trajs, domain doc, check-data
├── cli.py, config.py, registry.py, run.py
tests/                       pytest suite (plus a tiny test-only mock domain)
data/experiments/            E2 counterfactual variants, E3 pressure rule, E5 judge validation
docs/                        project plan, benchmark changes, gold standard, agents, evaluation, experiments, τ²-bench reward, simulations API
```

## Development

```bash
make test         # full test suite, no API keys needed
make test-live    # tests that call real models (needs a key, costs money)
make check-all    # ruff lint + format (run before committing)
```

An agent subclasses `HalfDuplexAgent`, implements `get_init_state()` and
`generate_next_message()`, and is registered with
`registry.register_agent_factory(create_my_agent, "my_agent")`. The
[agent guide](src/tau2/agent/README.md) and
[running simulations](docs/running_simulations.md) cover the Python API. The
project plan and decision log are in [docs/PLAN.md](docs/PLAN.md).

## Citation

This project builds on τ-bench. If you use it, please cite:

```bibtex
@misc{barres2025tau2,
      title={$\tau^2$-Bench: Evaluating Conversational Agents in a Dual-Control Environment},
      author={Victor Barres and Honghua Dong and Soham Ray and Xujie Si and Karthik Narasimhan},
      year={2025},
      eprint={2506.07982},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2506.07982},
}

@misc{yao2024tau,
      title={$\tau$-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains},
      author={Shunyu Yao and Noah Shinn and Pedram Razavi and Karthik Narasimhan},
      year={2024},
      eprint={2406.12045},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2406.12045},
}
```

The airline tasks include the τ³-bench task fixes (27 airline tasks), described in:

```bibtex
@inproceedings{cuadron2026saber,
      title={{SABER}: Small Actions, Big Errors {\textemdash} Safeguarding Mutating Steps in {LLM} Agents},
      author={Alejandro Cuadron and Pengfei Yu and Yang Liu and Arpit Gupta},
      booktitle={ICLR 2026 Workshop on Memory for LLM-Based Agentic Systems},
      year={2026},
      url={https://openreview.net/forum?id=En2z9dckgP},
}
```

## License

MIT, as the upstream project. See [LICENSE](LICENSE).
