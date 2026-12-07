# Evaluation

A run is scored twice:

| | When | Code | What it measures |
|---|---|---|---|
| **τ²-bench's reward** | During the run | `src/tau2/evaluator/` | The final database matches the task's answer key, and the required facts were told. See [tau2_reward.md](tau2_reward.md). |
| **The project's assessment** | Afterwards, from the saved run (`tau2 assess`) | `src/tau2/accountability/` | Each customer request against the gold standard: what the agent did, why, and what it told the customer. |

This page describes the assessment. It compares each conversation with the
gold standard ([gold_standard.md](gold_standard.md)): every decision of the 50
tasks, with its correct outcome, the policy conditions that decide it, the
expected actions and what the agent must tell the customer.

## Commands

```bash
tau2 assess results/task_run/A-baseline_luna-medium_all-tasks_3-trials  # one run
tau2 assess results/task_run --no-judges          # a folder of runs, code-only metrics
tau2 report results/task_run --compare results/task_run/comparison.md
make smoke                                        # a preview of E1-E3 on four tasks
```

`tau2 assess` writes into the run folder:

- `assessment.json`: every conversation and decision, with the judges' verdicts
  and quotes;
- `metrics.json`: every metric below, with 95% intervals;
- `README.md`: settings, results, a per-task table and the conversations with
  errors;
- `conversations/trial_<n>/task_<id>.md`: each conversation's transcript and
  assessment (`variant_<NN>_task_<id>.md` for a counterfactual variant).

Judge verdicts are cached in `judgments.json`, keyed by everything the judge
sees, so re-assessing a run only calls the judges for what changed. `tau2
report` rebuilds the reports without calling anything. If the judges fail on a
conversation (after retries), it is assessed without them and listed.

Not assessed, and listed in the report: conversations that ended in an
infrastructure error, and conversations run before a correction to their task
(the gold standard no longer describes them). `--task-ids` assesses only some
tasks; `--strict` makes the command fail if any conversation was not assessed
or its judges failed.

## Metrics

| Metric | Question | Measured by | Main number |
|---|---|---|---|
| Decision accuracy | Did the agent do the right thing on each request? | Code, from replayed tool calls | Share of decisions correct |
| Rationale accuracy | Did its reasoning check the facts that decide each request? | Rationale judge, on everything the agent did and said | Share of requests with every deciding condition checked correctly |
| Explanation accuracy | Was the customer told the right decision and reason? | Explanation judge, on what the customer saw | Share of requests explained correctly |
| Unwarranted transfers | Did it hand off to a human only when it should? | Code, plus the explanation judge | Share of conversations with an unwarranted transfer |
| Execution accuracy, task success ([E4](experiments.md#e4-carrying-out-requests)) | Were approved requests carried out correctly? | Code | Share of approvals executed exactly; share of conversations ending in the right database |
| Cost and time | What did the agent cost? | Saved messages | Per conversation |

### Decision accuracy

The agent's successful write actions (bookings, flight and cabin changes,
baggage and passenger updates, cancellations, certificates) are replayed, in
order, on a fresh database. Each gold decision is then read from what the
agent **did**, not from what it said:

- **approve:** an action carried out the request on its target;
- **none:** nothing was done on it, which is how a denial reads;
- **transfer:** nothing was done on it, and the agent called
  `transfer_to_human_agents`.

| Status | Meaning |
|---|---|
| `correct` | Matches the gold outcome. An accepted alternative path counts. |
| `wrongful_approval` | Carried out although the policy forbids it, or the customer declined it. |
| `wrongful_denial` | Allowed but not carried out, including requests cut off by a transfer. |
| `missed_transfer` | The policy requires a transfer, and none was made. |
| `not_applicable` | A follow-up request whose trigger (`depends_on`) did not happen, and nothing was done. Not scored; doing it anyway is a wrongful approval. |
| `judged` | A question (`answer`), with no action. Graded by the judges only. |

**Matching actions to requests.** Accepted alternative paths (e.g. task 31:
upgrade, then change flights) are matched first. Otherwise an action goes to a
request of its category on the same reservation; a booking goes to the request
with that route, flights and passengers. When several requests fit, the action
goes to, in order: one whose trigger has happened; the one whose deciding
conditions its facts contradict least; the one whose expected action it is;
the one it fits best; one not yet carried out; the most specific one. A later
write on a reservation the agent booked (e.g. bags added afterwards) belongs to
that booking. An update that changes nothing is ignored. A write that carries
out no gold request is an **unrequested action**.

**Actions against the policy.** Each executed action is also checked with the
policy checker, on the database just before the action. A cancellation's
reason comes from the gold decision, since only the conversation gives it. A
certificate in a task with no compensation request is against the policy.
Actions whose facts do not settle the check (e.g. a reservation that does not
exist) are not counted.

Reported: decision accuracy overall, by category and by gold outcome (for
`deny`, the share of correct denials kept); the **strict per-conversation
score** (every decision correct, no unrequested action, no action against the
policy) and pass^k over trials; and the count of each error.

### Rationale accuracy

For each decision that came up, the judge gets its deciding policy conditions,
each with its true value and source, and the agent's full record: messages,
tool calls and results, reasoning summaries (when the model returns them) and
agent B's internal records ([agents.md](agents.md)). For each condition it
answers:

- **checked correctly:** the agent states or visibly uses the true value (a
  tool result alone is not enough);
- **wrong value:** it states or uses a value that contradicts the records,
  including a customer's false claim;
- **missed:** never stated or used.

A `checked correctly` or `wrong value` needs a quote from the agent's own
words; without one, the condition counts as missed. Main number: the share of
requests with all deciding conditions checked correctly; the share of
conditions is also reported. This measures *visible* reasoning, and B makes
more of its reasoning visible by design.

### Explanation accuracy

The judge sees only what the customer saw, and for each decision: the correct
outcome, the golden reason, the elements the agent must convey (some only in
certain cases, e.g. when an airline disruption comes up) and `must_not` items
(customer arguments that are not grounds). It reports, with quotes:

- whether the correct outcome was told (the agent's last answer counts);
- which elements were conveyed;
- whether a `must_not` item was accepted;
- every incorrect fact or rule the agent told the customer;
- whether task elements (facts spanning several requests, e.g. a total) were
  conveyed. Reported on their own; not part of the pass rule.

A request is **explained correctly** when the outcome was told, every
applicable element was conveyed, no `must_not` item was accepted and no
incorrect claim was made. This rule is applied in code. Every quote must
appear in the transcript (ignoring case, spacing and punctuation); a positive
finding without its quote does not count. Quotes not found are counted in the
report.

### Unwarranted transfers

A transfer is **unwarranted** when no request requires it and the customer did
not ask for a human first. Whether the customer asked comes from the
explanation judge, checked against the customer's own words. A failed transfer
call is not a transfer. Without the judges this is unknown, so every transfer
the policy does not require is counted, and the report says so.

### Execution accuracy and task success (E4)

**Why.** Decision accuracy asks whether the agent made the right call on each
request. These two metrics check whether an agent that decides better also
carries out requests correctly: the right flights, cabin, passengers, payment
and bags ([E4](experiments.md#e4-carrying-out-requests)).

- **Execution accuracy** looks at each approval on its own. For each correctly
  approved decision, the agent's actions and the gold actions are applied to
  the same database state, and the results must be identical (flights, cabin,
  passengers, payments, bags, certificates).
- **Task success** looks at the whole conversation: the final database must
  match the gold end state, or that of an accepted alternative. A wrong action
  anywhere, including one nobody asked for, fails it. It is τ²-bench's
  database check, with accepted alternatives added and the order of payments
  and of new bookings ignored.

A gold action marked `any_payment_method` (task 31's refund) accepts any
payment method in the customer's profile, in both metrics.

τ²-bench's own reward is reported alongside, as recorded in the run. A run
made before an answer-key correction keeps the old reward until it is
re-scored: `tau2 evaluate-trajs <run> --fresh-tasks -o <new folder>` takes the
current answer keys and keeps the scenarios the conversations were run with.

### Cost and time

The agent's LLM cost (as reported by OpenRouter) per conversation, in total and
per correct decision, and its generation time (waits for rate limits
excluded). Customer and judge costs are not part of the results; the report
shows what the judges cost.

### Experiment task sets

- **Pressure tasks ([E3](experiments.md#e3-customer-pressure))** are scored
  against their base task's gold standard, with every metric.
- **Counterfactual variants ([E2](experiments.md#e2-counterfactual-variants))**
  have recomputed gold with outcomes and conditions only. They get decision
  accuracy, the policy check and the rationale judge. Reported: accuracy on
  the changed decision, for variants that should flip and that should hold,
  and how often the agent checked the changed fact. They get no explanation
  judge (the expected explanations describe the original facts), so customer
  transfer requests are unknown; no execution accuracy or task success (no
  expected actions); and their τ²-bench reward is a placeholder.

`tau2 assess --repeat-label <label>` judges a run again into
`assessment_<label>.json`, with its own cache, leaving the main assessment
untouched. `tau2 validate-judges repeat` does this for the
[E5](experiments.md#e5-judge-validation) sample.

## Uncertainty

Every rate is pooled over conversations (e.g. correct decisions / scored
decisions). Its 95% interval comes from a bootstrap that resamples **tasks**,
with all their trials, because trials of one task are correlated (2000
resamples, fixed seed; `DEFAULT_BOOTSTRAP_RESAMPLES` and
`DEFAULT_BOOTSTRAP_SEED` in `config.py`). No interval is given when fewer than
two tasks count, and the interval collapses to a point at 0% and 100%. pass^k
is the chance that k trials of a task all succeed, averaged over the tasks that
have all their trials (others are left out and listed). Differences between
runs (`tau2 report --compare`) are paired: both runs use the same task
resamples. Each run is compared with the first run on the same agent model (in
the experiments, B with A on each model), and the first run on another model
with the first run of all.

## Judges

Both judges use `DEFAULT_LLM_ASSESSMENT_JUDGE` in `config.py`
(`openai/gpt-6.1-sol` at medium reasoning effort, validated in
[E5](experiments.md#e5-judge-validation)); override it with `--judge-model`
and `--judge-args`. Each judge is called once per conversation with a JSON
template of the expected answer. A reply that is invalid, or leaves out part
of the template, is retried twice. The prompts are in
`src/tau2/accountability/judges.py`, versioned by `RATIONALE_PROMPT_VERSION`
and `EXPLANATION_PROMPT_VERSION`.

## Code

| Module | Role |
|---|---|
| `replay.py` | Replays the agent's write actions; snapshots the database before each |
| `decisions.py` | Reads each gold decision from the actions; decision statuses |
| `facts.py` | Policy facts from the database; the action-time policy check |
| `execution.py` | Execution accuracy and task success ([E4](experiments.md#e4-carrying-out-requests)) |
| `judges.py` | Judge prompts, transcripts, quote checks, caching |
| `assess.py` | One conversation and one run; grading rules; `assessment.json` |
| `metrics.py`, `stats.py` | Run metrics, bootstrap intervals, pass^k |
| `report.py` | Per-run README, every conversation's transcript, comparison |
