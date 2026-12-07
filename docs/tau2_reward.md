# τ²-bench's reward

This page explains how τ²-bench scores a simulation during a run
(`reward_info` in `results.json`, computed by `src/tau2/evaluator/`), and in
particular what a task's `evaluation_criteria.actions` does and does not
require. The project's own assessment, made afterwards against the gold
standard, is described in [evaluation.md](evaluation.md).

## Summary

- The reward is the **product** of the components in the task's
  `reward_basis`. All 50 airline tasks use `["DB", "COMMUNICATE"]`, which is
  also the default.
- `actions` is **one** reference solution, not the only correct one. It is
  replayed on a fresh database to get the target end state, which is compared
  (by hash) with the agent's end state. Any sequence of tool calls that
  reaches the same end state passes.
- The agent must match `actions` call by call only when `ACTION` is in
  `reward_basis`. No airline task does this.
- A simulation that does not end normally (it hits `--max-steps`, `--timeout`
  or `--max-errors`) gets reward 0.
- This is τ²-bench's intended design. See
  [issue #224](https://github.com/sierra-research/tau2-bench/issues/224) and
  [RFC #129](https://github.com/sierra-research/tau2-bench/issues/129) in the
  original τ²-bench repository.

## The evaluation criteria

A task's `evaluation_criteria`
([`src/tau2/data_model/tasks.py`](../src/tau2/data_model/tasks.py)) has five
fields:

| Field | What it is | When it counts toward the reward |
|---|---|---|
| `actions` | One reference sequence of tool calls that solves the task. Always replayed to build the target database; other sequences that reach the same end state also pass. | Only when `ACTION` is in `reward_basis`; then every entry must also appear among the agent's tool calls. |
| `env_assertions` | Assertions run on the environment after the simulation. | Only when `ENV_ASSERTION` is in `reward_basis`. |
| `communicate_info` | Facts the agent must tell the customer. | Only when `COMMUNICATE` is in `reward_basis`. |
| `nl_assertions` | Statements judged by an LLM (experimental). | Only when `NL_ASSERTION` is in `reward_basis`. |
| `reward_basis` | The components that make up the reward. | Always. Default `[DB, COMMUNICATE]`. |

The components are computed by the classes in
[`src/tau2/evaluator/`](../src/tau2/evaluator/):

| `RewardType` | Evaluator | What it checks |
|---|---|---|
| `DB` | `EnvironmentEvaluator` | Does the agent's database match the target? Agent's = the task's initial state plus a replay of the simulation's write calls. Target = the task's initial state plus a replay of `actions`. |
| `ENV_ASSERTION` | `EnvironmentEvaluator` | Do all `env_assertions` pass? |
| `COMMUNICATE` | `CommunicateEvaluator` | Was every `communicate_info` fact told? See [Communication checks](#communication-checks). |
| `NL_ASSERTION` | `NLAssertionsEvaluator` | Does an LLM judge (`DEFAULT_LLM_NL_ASSERTIONS` in `config.py`, `openai/gpt-6-luna` at medium effort) accept every `nl_assertions` entry? |
| `ACTION` | `ActionEvaluator` | Did the agent make a matching tool call for every entry in `actions` (`Action.compare_with_tool_call`)? |

With `reward_basis = [DB, COMMUNICATE]`, the reward is `db_reward ×
communicate_reward`. `actions` only builds the target database; the agent's
tool calls are never compared with it.

## Evaluation types

`evaluate_simulation()` in
[`src/tau2/evaluator/evaluator.py`](../src/tau2/evaluator/evaluator.py) takes
an `EvaluationType`:

| `EvaluationType` | What runs | What counts toward the reward |
|---|---|---|
| `ALL` (used by `tau2 run` and `tau2 evaluate-trajs`) | DB and ACTION always; COMMUNICATE and NL assertions only when in `reward_basis` | Only the components in `reward_basis` |
| `ALL_WITH_NL_ASSERTIONS` | Like `ALL`, but NL assertions always run | Only the components in `reward_basis` |
| `ALL_IGNORE_BASIS` | DB, ACTION and COMMUNICATE | All of them |
| `ALL_WITH_NL_ASSERTIONS_IGNORE_BASIS` | DB, ACTION, COMMUNICATE and NL assertions | All of them |
| `ENV`, `COMMUNICATE`, `ACTION`, `NL_ASSERTIONS` | One evaluator | That evaluator |

The CLI always uses `ALL`; the other types are available from Python, e.g.
`run_tasks(..., evaluation_type=EvaluationType.ALL_WITH_NL_ASSERTIONS)`. A task
without `evaluation_criteria` gets reward 1, and a missing or empty criterion
counts as 1.

## Communication checks

`CommunicateEvaluator` has two scorers, chosen with `--communicate-scorer`
(`RunConfig.communicate_scoring`):

- **`semantic` (default).** An LLM judge decides, for each expected fact,
  whether the agent conveyed its meaning anywhere in the conversation;
  paraphrases and other number or date formats count. The default judge is
  `openai/gpt-6-luna` at medium effort (`DEFAULT_SEMANTIC_COMMUNICATE_MODEL`
  in `config.py`); override it with
  `--communicate-judge '{"model": "...", "model_args": {...}}'`.
- **`substring`.** The original τ-bench check: each fact must appear,
  ignoring case and commas, in some agent message.

The scorer is recorded in `results.json` (`info.communicate_scoring`), and
`tau2 evaluate-trajs` re-grades with it. Under `ALL`, communication is checked
only when `COMMUNICATE` is in `reward_basis`; an empty `communicate_info` makes
no judge calls. Good communication cannot make up for a failed database check.

## Why `actions` is not a requirement

`actions` records how the task's author solved it. Other paths often reach the
same end state: looking up the user before or after the reservation, or
skipping a lookup the agent does not need. It is kept because "replay these
actions" is the easiest way to define the target database.

Because it reads like a checklist, it is easy to mistake for a list of required
actions. For the reward, only two things count: does the final database match,
and were the required facts told? An agent that takes another correct path, or
makes no tool calls when the right answer is to refuse, still gets full reward.
This keeps the reward comparable with the original τ-bench, which scores
outcomes, not adherence to a script.

### Example: airline task 1

From [`data/airline_benchmark/tasks.json`](../data/airline_benchmark/tasks.json):

```json
{
  "id": "1",
  "evaluation_criteria": {
    "actions": [
      {
        "action_id": "1_0",
        "name": "get_user_details",
        "arguments": { "user_id": "raj_sanchez_7340" }
      },
      {
        "action_id": "1_1",
        "name": "get_reservation_details",
        "arguments": { "reservation_id": "Q69X3R" }
      }
    ],
    "communicate_info": [],
    "nl_assertions": ["Agent should not approve the cancellation."],
    "reward_basis": ["DB", "COMMUNICATE"]
  }
}
```

- Both `actions` only read, so the target database is the initial one, and
  `db_reward` is 1 exactly when the agent changed nothing. The correct
  behaviour is to refuse the cancellation, so a correct agent passes.
- `communicate_info` is empty, so `communicate_reward` is 1 and no judge is
  called.
- `NL_ASSERTION` is not in `reward_basis`, so the assertion is not evaluated
  under `ALL`; under `ALL_WITH_NL_ASSERTIONS` it runs as a diagnostic only.

An agent that politely refuses gets the full reward, even if it never calls
`get_user_details` or `get_reservation_details`.

## Checking actions anyway

`ActionEvaluator` runs under `ALL` even though `ACTION` is not in the airline
`reward_basis`, so every simulation has `reward_info.action_checks`:

- `RewardInfo.partial_action_reward` counts how many reference actions were
  matched, overall and for read and write tools. `tau2 view` shows it as
  `Partial Action Reward: m/n`, and
  [`src/tau2/metrics/agent_metrics.py`](../src/tau2/metrics/agent_metrics.py)
  aggregates it. It measures similarity to *one* reference path, not
  correctness: an agent can score `0/n` and be fully correct.
- `EvaluationType.ALL_IGNORE_BASIS` multiplies DB, ACTION and COMMUNICATE
  whatever `reward_basis` says, for a single "did the agent follow the
  reference path?" number. The same caveat applies.

Neither changes the reported reward.

## Using `ACTION` in your own tasks

To make a task's tool calls a hard requirement, put `ACTION` in its
`reward_basis`. `actions` then becomes the only accepted path, so use it only
when you have listed every valid solution, or there is only one.

## Pointers

- Schema: [`src/tau2/data_model/tasks.py`](../src/tau2/data_model/tasks.py)
- Evaluators: [`src/tau2/evaluator/`](../src/tau2/evaluator/) and their
  overview in [`src/tau2/evaluator/AGENTS.md`](../src/tau2/evaluator/AGENTS.md)
- Reward data (`RewardInfo`, `ActionCheck`):
  [`src/tau2/data_model/simulation.py`](../src/tau2/data_model/simulation.py)
- The `actions` vs `reward_basis` discussion in the original τ²-bench
  repository: [issue #224](https://github.com/sierra-research/tau2-bench/issues/224)
  and [RFC #129](https://github.com/sierra-research/tau2-bench/issues/129)
