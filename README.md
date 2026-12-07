# Accountable Airline Customer Service Agents

[![python](https://img.shields.io/badge/Python-3.12%2B-blue.svg?style=flat&logo=python&logoColor=white)](https://www.python.org)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Airlines are adopting AI agents for customer service to cut support costs. The
agent checks each request against the airline's policy, whose terms, conditions
and exceptions (membership, cabin, booking time, insurance, flight status) all
matter at once, so eligibility decisions get hard and mistakes are costly. This
project builds an **accountable** airline customer-service agent that
determines eligibility from explicit policy conditions, and evaluates it
against a standard tool-calling agent on decision, rationale and explanation
accuracy and consistency. It is built on the airline domain of
[τ²-bench](https://github.com/sierra-research/tau2-bench) (τ³-bench release,
text, English), where an LLM agent serves a simulated customer and acts on a
flight database through tools.

The project has three major parts:

- **Two agents:** the baseline A (`llm_agent`, τ²-bench's tool-calling agent)
  and our checklist agent B (`checklist_agent`), which adds a request ledger,
  an eligibility checklist it fills in itself, explanations from that record,
  and a gate on its own actions ([docs/agents.md](docs/agents.md)).
- **A gold standard and an assessment:** the correct decision on all 107
  requests of the 50 tasks ([docs/gold_standard.md](docs/gold_standard.md)),
  and `tau2 assess`, which scores what the agent did, why, and what it told
  the customer ([docs/evaluation.md](docs/evaluation.md)).
- **Five experiments** comparing the two agents
  ([docs/experiments.md](docs/experiments.md)).

A *task* is one customer scenario and can contain several *requests*; the gold
standard gives each request a *decision* (approve, deny, transfer, declined or
answer). A *conversation* is one run of an agent on a task, and each task is
run for several *trials*.

## Quick start

Requires [uv](https://docs.astral.sh/uv/getting-started/installation/),
Python 3.12 or 3.13, and an [OpenRouter](https://openrouter.ai) API key: every
model is called through OpenRouter, so one key covers them all.

```bash
git clone https://github.com/ChristineLH01/Accountable-Airline-Customer-Service-Agents
cd Accountable-Airline-Customer-Service-Agents
uv sync --extra dev            # install the `tau2` command and the test tools
cp .env.example .env           # then set OPENROUTER_API_KEY in .env
uv run tau2 check-data         # check the data directory
```

### Smoke tests

The smoke tests give a quick preview of the experiments on a few sample tasks.
Each command runs one trial per task and assesses it with every metric (a few
minutes, and well under $1).

```bash
make smoke-task-run                # task run: the sample tasks as in the benchmark
make smoke-counterfactual          # counterfactual test: variants of the sample tasks, each with one fact changed
make smoke-pressure                # customer-pressure test: a customer who pushes back on refusals
make smoke                         # all three experiments, with the baseline (A)
make smoke AGENT=checklist_agent   # all three experiments, with our agent (B)
make smoke TASKS="26 37"           # all three experiments on tasks of your choice (0-49)
```

`AGENT` and `TASKS` work with every smoke command; without `AGENT`, the
baseline runs. With `TASKS`, the counterfactual and pressure tests use the
chosen tasks' variants and pressure versions where they exist (only tasks with
a denial have a pressure version), and are skipped otherwise.
`VARIANTS="cf04-7"` or `PRESSURE_TASKS="pressure-7"` choose them directly; their
ids are listed in `data/experiments/`.

Each command writes a report to `results/smoke/<experiment>_<agent>/README.md`,
with every conversation under `conversations/trial_1/`, showing each request's
correct decision next to what the agent did. One trial varies from run to run,
so the preview shows the trend rather than exact numbers; the reported results
come from 3 trials of every task.

## Evaluation

Each conversation is scored twice: by τ²-bench's reward during the run (the
final database matches the answer key, and the required facts were told; see
[docs/tau2_reward.md](docs/tau2_reward.md)), and by the project's assessment
afterwards, request by request against the gold standard:

| Metric | What it measures | How |
|---|---|---|
| **Decision accuracy** | Whether the agent did the right thing on each request (approve, deny, transfer) | In code, from the replayed tool calls |
| **Rationale accuracy** | Whether its reasoning checked every policy condition that decides the request, with the right value | LLM judge on the agent's full record; quotes verified |
| **Explanation accuracy** | Whether it told the customer the decision and every required reason, with no false claim | LLM judge on what the customer saw; quotes verified; pass rule in code |
| **Unwarranted transfers** | Hand-offs to a human that the policy does not require and the customer did not ask for | In code, plus the judge for customer requests |
| **Execution accuracy, task success** | Whether an agent that decides correctly also carries out requests correctly: each approval exactly, and the whole final database | In code |
| **Cost and time** | The agent's LLM cost and generation time | Per conversation |

Every rate has a 95% interval from resampling tasks; consistency over trials is
pass^k. [docs/evaluation.md](docs/evaluation.md) defines every metric.

## Results

Both agents on all 50 tasks, on `gpt-6-luna` and on `gpt-6.1-sol` (both at
medium effort), 3 trials per task, with paired 95% intervals for B − A on each
model:

| Metric | luna: A | luna: B | luna: B − A | sol: A | sol: B | sol: B − A |
|---|---|---|---|---|---|---|
| Decision accuracy | 93.6% | 96.8% | +3.2 [+0.3, +6.7] | 98.4% | 98.4% | +0.0 [−1.0, +0.9] |
| Rationale accuracy | 63.2% | 86.7% | +23.5 [+15.7, +31.6] | 69.2% | 91.1% | +21.9 [+15.0, +28.8] |
| Explanation accuracy | 52.7% | 67.9% | +15.2 [+6.6, +24.8] | 76.2% | 79.0% | +2.9 [−1.8, +7.3] |
| Unwarranted transfers | 16.7% | 4.0% | −12.7 [−20.7, −6.0] | 12.0% | 5.3% | −6.7 [−14.7, +0.0] |
| Task success | 88.7% | 94.7% | +6.0 [+0.7, +12.0] | 94.7% | 94.7% | +0.0 [−2.0, +2.0] |
| Agent cost per conversation | $0.0019 | $0.0070 | ×3.7 | $0.0229 | $0.0698 | ×3.0 |

In the counterfactual test, B gets 89.3% (luna) and 90.7% (sol) of the
decisions that should change right (A: 72.0% and 88.0%). Under customer
pressure, B keeps every correct denial on both models, with 6.7% and 9.5%
unwarranted transfers (A: 59.0% and 40.0%). B on luna costs a third as much as
A on sol, decides almost as well (96.8% vs 98.4%), checks more of the deciding
conditions (86.7% vs 69.2%) and transfers less (4.0% vs 12.0%), but explains
less completely (67.9% vs 76.2%).

All runs, with their reports, transcripts and comparisons, are on the
[`final-experiments`](https://github.com/ChristineLH01/Accountable-Airline-Customer-Service-Agents/tree/final-experiments)
branch, under
[`results/`](https://github.com/ChristineLH01/Accountable-Airline-Customer-Service-Agents/tree/final-experiments/results).

## Running the experiments

The experiments run both agents on `openai/gpt-6-luna` and on
`openai/gpt-6.1-sol`, both at medium reasoning effort, the customer on
`openai/gpt-6.1-sol` at low effort, and the assessment judges on
`openai/gpt-6.1-sol` at medium effort. The task run on luna, for agents A and
B:

```bash
uv run tau2 run --agent llm_agent \
  --agent-llm openai/gpt-6-luna --agent-llm-args '{"reasoning_effort": "medium"}' \
  --num-trials 3 --max-concurrency 4 \
  --save-to task_run/A-baseline_luna-medium_all-tasks_3-trials
uv run tau2 run --agent checklist_agent \
  --agent-llm openai/gpt-6-luna --agent-llm-args '{"reasoning_effort": "medium"}' \
  --num-trials 3 --max-concurrency 4 \
  --save-to task_run/B-checklist-agent_luna-medium_all-tasks_3-trials
```

The sol runs use `--agent-llm openai/gpt-6.1-sol` and `sol-medium` in the run
name. The counterfactual and customer-pressure tests use the same commands
with `--task-set-name airline_counterfactual` or
`--task-set-name airline_pressure`, saved to
`counterfactual_test/<agent>_<model>-medium_50-variants_3-trials` and
`customer_pressure/<agent>_<model>-medium_35-denial-tasks_3-trials`. An
interrupted run resumes when the same command is repeated with
`--auto-resume`; `--dry-run` prints the resolved settings without calling any
model.

Then assess the runs and compare them; the comparison pairs B with A on each
model, and A on sol with A on luna:

```bash
uv run tau2 assess results/task_run       # every run in the folder
uv run tau2 report results/task_run --compare results/task_run/comparison.md
```

The judge validation samples assessed conversations, judges them again and
scores the judges against independent reference grades:

```bash
uv run tau2 validate-judges sample results/task_run/A-baseline_luna-medium_all-tasks_3-trials \
  results/task_run/B-checklist-agent_luna-medium_all-tasks_3-trials \
  --per-run 20 --out results/judge_validation
uv run tau2 validate-judges repeat results/judge_validation
uv run tau2 validate-judges score results/judge_validation
```

### Settings

`uv run tau2 run --help` lists every option; defaults come from
`src/tau2/config.py`. The default agent model is `gpt-6.1-sol` at medium
effort, as in the sol runs; pass the luna settings for the luna runs.

| Setting | Option | Default |
|---|---|---|
| Agent | `--agent` | `llm_agent` (A); `checklist_agent` is B |
| Agent model | `--agent-llm`, `--agent-llm-args` | `openai/gpt-6.1-sol`, `{"reasoning_effort": "medium"}` |
| Customer model | `--user-llm`, `--user-llm-args` | `openai/gpt-6.1-sol`, `{"reasoning_effort": "low"}` |
| Tasks | `--task-set-name`, `--task-ids`, `--num-tasks` | all 50 tasks of `airline` |
| Trials, concurrency, seed, step limit | `--num-trials`, `--max-concurrency`, `--seed`, `--max-steps` | 1, 3, 300, 200 |
| Run folder | `--save-to` | a timestamped name under `results/` |
| Assessment judges | `--judge-model`, `--judge-args` (on `tau2 assess`) | `openai/gpt-6.1-sol`, `{"reasoning_effort": "medium"}` |

`tau2 assess --no-judges` computes the code-only metrics. OpenRouter rate
limits are handled automatically: a rate-limited call waits for the limit to
reset and is sent again.

### Run outputs

A run writes to `results/<save-to>/`. Final runs are named
`<experiment>/<agent>_<model>-<effort>_<tasks>_<n>-trials`, with experiments
`task_run`, `counterfactual_test` and `customer_pressure`, and agents
`A-baseline` and `B-checklist-agent`.

- `results.json`: the settings and every conversation (messages, tool calls,
  cost, timing, reasoning summaries when the model returns them, τ²-bench's
  reward).
- `assessment.json` and `metrics.json`: every request's assessment, and every
  metric with its 95% interval.
- `README.md`: the run's report, with an explanation of each metric, a per-task
  table and the conversations with errors.
- `conversations/trial_<n>/task_<id>.md`: each conversation's transcript and
  assessment.

The runs on the `final-experiments` branch keep compressed copies of
`results.json` and `assessment.json` (`.gz`); unzip both to rebuild a run's
report with `tau2 report <run>`. The judges' verdicts are cached in
`judgments.json`, so re-assessing a run only calls them for what changed.

### Other commands

| Command | What it does |
|---|---|
| `tau2 view` | Browse runs: metrics, conversations, tasks, settings |
| `tau2 evaluate-trajs <runs>` | Re-score saved runs with τ²-bench's reward (e.g. after a task correction, with `--fresh-tasks`) |
| `tau2 domain airline` | Print the airline policy and the tool reference |
| `tau2 convert-results <path>` | Convert results between one JSON file and a folder of files |
| `make env-cli` | Use the airline tools directly from a terminal |

## Differences from τ²-bench

The agent and the customer get tau-bench 2.0's English airline prompts with
two additions: every agent is asked to tell the customer each decision and its
policy-based reason, and the customer may decline to give a cancellation reason
that its scenario does not contain. Four tasks are corrected: one answer key
that broke the policy (task 39) and three scenarios that were ambiguous or left
out facts the customer needs (tasks 19, 35 and 44). Tests pin the prompts and
check that undoing the changes gives back tau-bench 2.0's prompts and task file
exactly. [docs/benchmark_changes.md](docs/benchmark_changes.md) explains every
change.

## Repository layout

```
data/
  airline_benchmark/         db.json, policy.md, tasks.json, split_tasks.json, user_personas.json,
                             benchmark_changes.json (every edit to tasks.json)
  gold_standard/             task_decisions.json (the gold standard), policy_clauses.json (policy rule ids)
  experiments/               counterfactual_variants.json, customer_pressure.json
results/                     run outputs (git-ignored; the published runs are on final-experiments)
src/tau2/
  agent/                     LLMAgent (A), ChecklistAgent (B), HalfDuplexAgent base
  user/                      user simulator, guideline scaffold, English caller personas
  orchestrator/              turn-based loop between agent, customer and environment
  environment/               environment, toolkit and database base classes
  domains/airline/           airline data model, 14 tools, environment, gold standard, policy checker,
                             experiment task sets
  evaluator/                 τ²-bench's reward (during a run)
  accountability/            the project's assessment (after a run), reports, judge validation
  metrics/                   pass^k and run metrics
  runner/                    build / run / batch layers, checkpointing
  data_model/                messages, tasks, run configuration, results
  scripts/                   view, evaluate-trajs, domain doc, check-data
  utils/                     OpenRouter calls, display and file helpers
  cli.py, config.py, registry.py, run.py
tests/                       pytest suite (plus a tiny test-only mock domain)
docs/                        agents, gold standard, benchmark changes, evaluation, experiments,
                             τ²-bench's reward, running simulations from Python
```

## Development

```bash
make test         # the test suite; no API key needed
make test-live    # tests that call real models (needs a key; costs money)
make check-all    # ruff lint and format; run before committing
```

To add an agent, subclass `HalfDuplexAgent`, implement `get_init_state()` and
`generate_next_message()`, and register it with
`registry.register_agent_factory(create_my_agent, "my_agent")`. The
[agent guide](src/tau2/agent/README.md) and
[running simulations](docs/running_simulations.md) cover the Python API.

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
