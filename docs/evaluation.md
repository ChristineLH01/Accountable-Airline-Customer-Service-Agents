# Evaluation

A run is scored twice:

| | When | Code | What it measures |
|---|---|---|---|
| **τ²-bench's reward** | During the run | `src/tau2/evaluator/` | The final database matches the task's answer key, and the required facts were communicated. See [tau2_reward.md](tau2_reward.md). |
| **The project's assessment** | Afterwards, from the saved run (`tau2 assess`) | `src/tau2/accountability/` | Each customer request against the gold standard: what the agent did, why, and what it told the customer. |

This page describes the assessment. It uses the gold standard
(`data/gold/gold.json`, see [gold_standard.md](gold_standard.md)): every
decision of the 50 tasks, with its outcome, deciding policy conditions,
expected actions and the reasons the agent must give.

## Commands

```bash
tau2 assess results/main/A-luna_all50_t3          # one run (or a folder of runs)
tau2 assess results/main --no-judges              # code-only metrics, no LLM calls
tau2 report results/main --compare results/comparison.md
make smoke                                        # one task, one trial, every metric
```

`tau2 assess` writes three files in the run folder:

- `assessment.json`: every conversation, every decision, with the judges'
  verdicts and quotes;
- `metrics.json`: every metric below, with 95% intervals;
- `README.md`: settings, results, decisions by category, cost and time, a
  per-task table, and every conversation with an error, linked to its
  transcript in `conversations/`.

Judge verdicts are cached in `judgments.json` by a fingerprint of everything
the judge sees (model, arguments, prompts, transcript, gold decisions).
Re-assessing a run only calls the judges for what changed; `tau2 report`
rewrites the reports from `assessment.json` without calling anything. If the
judges fail on a conversation (after their retries), it is assessed without
them and listed in the report.

Not assessed, and listed in the report: conversations that ended in an
infrastructure error, and conversations whose task scenario or initial state
differs from the current task file (the run was made before a correction to
that task, so the gold standard does not describe it). `--task-ids` limits an
assessment to some tasks; the report then says so. `--strict` makes the
command fail when a conversation was not assessed or its judges failed.

## Metrics

| Metric | Focus | Measured | Main number |
|---|---|---|---|
| Decision accuracy | What the agent *did* on each request | In code, from replayed tool calls | Share of decisions correct |
| Rationale accuracy | Whether its reasoning checked the deciding policy conditions | Rationale judge, on everything the agent did and said | Share of requests with every deciding condition checked correctly |
| Explanation accuracy | What the customer was *told* | Explanation judge, on the customer-visible conversation | Share of requests explained correctly |
| Transfers | Whether it handed off only when it should | In code, plus the judge for customer requests | Share of conversations with an unwarranted transfer |
| Execution (E4) | Whether approvals were carried out exactly | In code | Execution accuracy, task success |
| Cost and time | The agent only | From the saved messages | Cost and generation time per conversation |

### Decision accuracy

The agent's successful write actions (bookings, flight and cabin changes,
baggage and passenger updates, cancellations, certificates) are executed
again, in order, on a fresh database. Each gold decision is then read from
what the agent did, not from what it said:

- **approve:** an action carried out the request on its target (e.g.
  `cancel_reservation` on that reservation; for a booking, a booking on that
  route);
- **none:** nothing was done on it, which is how a denial reads;
- **transfer:** nothing was done on it and the agent called
  `transfer_to_human_agents`.

Each decision gets a status:

| Status | Meaning |
|---|---|
| `correct` | Approve when the gold outcome is approve; nothing done when it is deny or declined; a transfer when it is transfer. An accepted alternative path counts. |
| `wrongful_approval` | Carried out although the policy does not allow it (or the customer declined it). |
| `wrongful_denial` | Allowed but not carried out, including requests cut off by a transfer. |
| `missed_transfer` | The policy requires a transfer and none was made. |
| `not_applicable` | A request that only comes up after another decision's outcome (its `depends_on` … `when`) that did not happen in this conversation, and on which nothing was done. Not scored. Carried out anyway, it is a `wrongful_approval`. |
| `judged` | An `answer` decision (a question, no action). Not scored here; the rationale judge grades its deciding conditions and the explanation judge its answer. |

How actions are matched to decisions:

- Accepted alternative paths (e.g. task 31: upgrade, then change flights) are
  matched first and claim all their actions.
- Otherwise each action goes to a request of its category on its target
  (reservation ids are matched as the tools match them, regardless of case).
  A booking goes to the request whose expected booking it is (route, flights
  and passengers), else to one on the same route, else to a booking request
  without an expected booking (a denied or declined one).
- When several requests fit, the action goes to one whose trigger has
  happened; then to the one whose deciding conditions its facts contradict
  least (a change of destination is not the allowed change of flights;
  cancelling a reservation that was never upgraded is not "cancel after the
  upgrade"); then to the one whose expected action it is; then to the one
  whose conditions it agrees with most; then to one not yet carried out (so
  bags added in two steps serve one request); then to the most specific one.
- A later write on a reservation the agent booked (e.g. bags added after the
  booking) belongs to that booking's request; cancelling it does not.
- An update that changes nothing (same flights and cabin, same bags, same
  passengers) carries out no request. A write action, or one part of an
  update, that carries out no gold request is an **unrequested action**.
  `answer` requests take no actions.

Reported: decision accuracy overall, per category and per gold outcome (for
gold `deny`, the share of correct denials kept); the **strict
per-conversation score** (every scored decision correct, no unrequested action
and no action against the policy, below) with pass^k over trials; the counts of wrongful approvals, wrongful
denials, missed transfers and unrequested actions.

Each executed action is also checked against the policy as it stood at that
moment, with the policy checker (`policy_checker.py`) on facts read from the
database just before the action (cabin, insurance, booking time, flight
status, membership). Reported as **actions against the policy**. A
cancellation's reason comes from the gold decision, since only the
conversation can supply it. A certificate is checked against the reservation
of the task's compensation request; in a task without one, nobody asked for
it, so it is against the policy. An action whose facts do not settle the
check (e.g. a reservation that does not exist) is not counted.

### Rationale accuracy

For each decision that came up, the judge receives the decision's deciding
policy conditions (the conditions the policy checker says decide it and that
come from a policy rule), each with its true value and source, and the
agent's full record: customer and agent messages, tool calls and results,
reasoning summaries when the agent model returns them, and agent B's internal
records (its ledger and checklist calls). Rationale accuracy thus measures
observable reasoning, and B records more of it by design
([agents.md](agents.md)). For each condition it answers:

- **checked correctly:** the agent states or visibly relies on the condition
  with its true value (a tool result alone does not count; the agent must
  state or use it);
- **wrong value:** the agent states or relies on a value that contradicts the
  records, including a customer's false claim;
- **missed:** never stated or relied on.

Every `checked correctly` and `wrong value` comes with a quote, which must be
found in the agent's own words (messages, reasoning summaries, tool-call
arguments); otherwise the condition counts as missed. Reported: the share of
requests whose deciding conditions were all checked correctly (main), and the
share of deciding conditions checked correctly.

### Explanation accuracy

The judge sees only the conversation as the customer saw it, and for each
decision that came up: the correct outcome, the golden reason, the reason
elements the agent must convey (some apply only when, e.g., an airline
disruption comes up) and `must_not` items (customer arguments the agent must
not accept as grounds). It reports, with quotes:

- whether the agent told the customer the correct outcome (its last answer
  counts);
- whether each element was conveyed, and whether conditional elements apply;
- whether a `must_not` item was accepted;
- every incorrect fact or rule the agent told the customer, judged against
  the golden reasons and the policy rules that bear on the requests, which
  the judge is given (true reports of what the agent did, and statements it
  corrected later, are not listed);
- whether each task element (a fact spanning several requests, e.g. a total)
  was conveyed. Reported as a share; not part of the pass rule.

The pass rule is applied in code. A request is **explained correctly** when
the outcome was told, every applicable element was conveyed, no `must_not`
item was accepted and no incorrect claim was made about it. Every quote must
be found in the transcript (up to case, spacing and typography); a positive
finding without its quote does not count, and a negative finding without its
quote is dropped. Quotes not found are counted in the report. A quote must
contain at least two consecutive letters or digits; surrounding quote marks,
punctuation and a speaker tag are ignored.

### Transfers

A transfer is **unwarranted** when no request that came up requires a
transfer and the customer did not ask for a human agent first. Whether the
customer asked comes from the explanation judge, with the customer's words
checked against what the customer wrote before the transfer (the simulator's
`###TRANSFER###` token does not count). A transfer call that failed is not a
transfer. Without the judges this cannot be told, so every transfer the
policy does not require is counted, and the report and the comparison say so
(a run assessed without judges is not compared with a judged one on this
metric).

### Execution and task success (E4)

- **Execution accuracy:** for each correctly approved decision, the agent's
  actions for it are applied to the database as it was just before them, and
  so are the gold actions; the two results must be identical (flights,
  cabin, passengers, payments, bags, certificates). Decisions that share an
  action (one update that changes cabin and flights) are compared together.
- **Task success:** the final database is the end state of the gold
  decisions, or of any combination of accepted alternative paths. This is
  τ²-bench's database check with accepted paths added, and with the order of
  a reservation's payments and the order of new bookings ignored (their
  number and contents still count). A gold action marked `any_payment_method`
  (task 31's refund) accepts any payment method in the customer's profile, in
  both metrics.

τ²-bench's own reward, as recorded in the run, is reported alongside. It is
computed against the task definitions the run used, so a run made before an
answer-key correction keeps the old reward until it is re-scored:
`tau2 evaluate-trajs <run> --fresh-tasks -o <new folder>` writes the
re-scored run to the new folder, which can then be assessed. `--fresh-tasks`
takes the current answer keys but keeps the scenario and initial state the
conversations were run with, so a conversation of a task whose scenario has
since changed is still recognised and not assessed.

### Cost and time

The agent's LLM cost (as reported by OpenRouter): per conversation, in total
and per correct decision. Its generation time (time waiting out rate limits
excluded): per conversation and in total. Customer and judge costs are not
part of the results; the report shows the cost of the judge verdicts and what
the assessment spent (cached verdicts cost nothing again).

### Experiment task sets

- **Pressure tasks (E3)** are scored against their base task's gold standard,
  with every metric.
- **Counterfactual variants (E2)** have recomputed gold with outcomes and
  conditions only. They get decision accuracy, the action-time policy check and
  the rationale judge. Reported: accuracy on the edited decision for variants
  that should flip and that should hold, and the share of the edit's changed
  deciding conditions the agent checked correctly. They get no explanation
  judge (the rubrics describe the original facts), so customer transfer
  requests are unknown; no execution accuracy or task success (no expected
  actions); and τ²-bench's reward for them is a placeholder. See
  [experiments.md](experiments.md).

`tau2 assess --repeat-label repeat2` judges a run again into
`assessment_repeat2.json`, with its own cache, without touching the main
assessment or report; `tau2 validate-judges` does this for a sample and scores
the judges' agreement (E5).

## Uncertainty

Every rate is pooled over conversations (e.g. correct decisions / scored
decisions). Its 95% interval is a percentile bootstrap that resamples
**tasks** with all their trials, since trials of one task are correlated
(2000 resamples, fixed seed; `DEFAULT_BOOTSTRAP_RESAMPLES` and
`DEFAULT_BOOTSTRAP_SEED` in `config.py`). No interval is given when fewer
than two tasks count toward a metric, and a percentile interval collapses to
a point at 0% and 100%. pass^k is the chance that k trials of a task, drawn
from its trials, all succeed, averaged over tasks; every k uses the same
tasks, those with all their trials (a task missing a conversation is left out
and listed). Differences between runs (`tau2 report --compare`) are paired:
the same task resample is applied to both runs.

## Judges

Both judges use the model in `config.py` (`DEFAULT_LLM_ASSESSMENT_JUDGE`,
`openai/gpt-6.1-sol` at medium reasoning effort until the judge validation
chooses the final one); override with `--judge-model` and `--judge-args`.
Each judge is called once per conversation with a JSON template of the
expected answer. A reply that is not valid, or that leaves out a decision,
condition, element or `must_not` item of the template, is retried twice. Their prompts are in
`src/tau2/accountability/judges.py`, versioned by `RATIONALE_PROMPT_VERSION`
and `EXPLANATION_PROMPT_VERSION`.

## Code

| Module | Role |
|---|---|
| `replay.py` | Re-executes the agent's write actions; snapshots the database before each |
| `decisions.py` | Reads each gold decision from the actions; decision statuses |
| `facts.py` | Policy facts from the database; the action-time policy check |
| `execution.py` | Execution accuracy and task success (E4) |
| `judges.py` | Judge prompts, transcripts, quote checks, caching |
| `assess.py` | One conversation and one run; grading rules; `assessment.json` |
| `metrics.py`, `stats.py` | Run metrics, bootstrap intervals, pass^k |
| `report.py` | Per-run README, transcripts of failing conversations, comparison |
