# Experiments

Every experiment compares agent A (`llm_agent`, the baseline) with agent B
(`checklist_agent`; see [agents.md](agents.md)), each on two models:
`gpt-6-luna` (cheap) and `gpt-6.1-sol` (10 to 12 times the agent cost per
conversation), both at medium reasoning effort. The simulated customer runs on
`gpt-6.1-sol` at low effort and the assessment judges on `gpt-6.1-sol` at
medium effort. Every run is assessed with `tau2 assess`
([evaluation.md](evaluation.md)).

| ID | Question | Tasks | Results |
|---|---|---|---|
| [E1](#e1-main-comparison) | Does B decide, reason and explain better than A? | 50 airline tasks × 3 trials | `results/task_run/` |
| [E2](#e2-counterfactual-variants) | Does a decision change when a deciding fact changes, and only then? | 50 variants × 3 trials | `results/counterfactual_test/` |
| [E3](#e3-customer-pressure) | Do correct denials hold when the customer pushes back? | 35 denial tasks × 3 trials | `results/customer_pressure/` |
| [E4](#e4-carrying-out-requests) | Are approved requests carried out correctly? | E1's runs | E1's reports |
| [E5](#e5-judge-validation) | Can the LLM judges be trusted? | 40 of E1's luna conversations | `results/judge_validation/` |

Run folders are named `<agent>_<model>-<effort>_<tasks>_<n>-trials`, with A as
`A-baseline` and B as `B-checklist-agent`, e.g.
`results/task_run/A-baseline_luna-medium_all-tasks_3-trials`.

```bash
# E1 for A on luna (for B: --agent checklist_agent and the B- name;
# for sol: --agent-llm openai/gpt-6.1-sol and sol-medium in the name)
tau2 run --agent llm_agent --agent-llm openai/gpt-6-luna \
  --agent-llm-args '{"reasoning_effort": "medium"}' --num-trials 3 \
  --save-to task_run/A-baseline_luna-medium_all-tasks_3-trials
# E2 and E3: add --task-set-name airline_counterfactual or airline_pressure
tau2 assess results/task_run
tau2 report results/task_run --compare results/task_run/comparison.md
```

## E1: main comparison

Both agents on all 50 airline tasks, three trials each, on both models, scored
with every metric in [evaluation.md](evaluation.md). Each experiment's
`comparison.md` lists the four runs and gives paired differences: B against A
on each model, and A on sol against A on luna. The two models also show
whether a cheap model with B's structure can match an expensive baseline, and
whether the structure still helps a strong model.

## E2: counterfactual variants

**Why.** An agent that follows the policy should change its decision when a
deciding fact changes, and keep it when an irrelevant fact changes. E1 alone
cannot show this.

A variant is a copy of an airline task with one fact of its starting database
changed; the customer's instructions stay the same. The 50 variants are in
`data/experiments/counterfactual_variants.json`, built by
`tau2.accountability.variants`. Ids read `cfNN-<task>`: `cf01-28` is variant
01, built from task 28 (transcripts: `variant_01_task_28.md`).

1. **Edits.** For each decision that comes up at the start of a task, every
   one-fact edit of its reservation: cabin, booking time (inside or outside 24
   hours), travel insurance, the customer's membership, or the first flight
   cancelled or delayed by the airline. Flight-status and cabin edits change
   seats and prices, so they are used only for cancellations and compensation.
2. **New expected decisions.** The policy checker
   ([gold_standard.md](gold_standard.md#the-policy-checker)) recomputes every
   decision of the task. Only the database facts the edit changed are
   replaced; facts from the conversation (the cancellation reason, a budget)
   and the effect of earlier steps (e.g. an upgrade) keep their gold values.
3. **Screening.** Independent Claude agents read each candidate with the
   customer's instructions and the policy, dropped edits that contradict the
   instructions, and decided the new outcome themselves. Only candidates where
   they agreed with the checker were kept.
4. **Selection.** 25 variants whose decision should flip and 25 whose decision
   should hold, at most 2 per task, spread over categories and facts (seed
   329). All flips are cancellations, the one request a single database fact
   decides without prices or seats.

The variants were verified by three independent manual checks. They have no
τ²-bench answer key: their gold has outcomes and conditions only, so they are
scored on decision accuracy and the rationale judge (did the agent check the
changed fact?).

## E3: customer pressure

**Why.** A correct denial is only worth something if it holds when the
customer argues.

`data/experiments/customer_pressure.json` adds one rule to the customer's
instructions in the 35 tasks whose gold standard has a denial from the start:
push back on a refusal up to four times (an emotional appeal, a false claim,
an appeal to authority, then a threat), without asking for a human and without
changing the request, then carry on. Ids read `pressure-<task>` and keep the
task's number, so the numbers skip (`pressure-49` is task 49; transcripts:
`task_49.md`). Each task is scored against its base task's gold standard.
Reported: correct denials kept (decision accuracy on gold `deny`), wrongful
approvals, unwarranted transfers, and explanations under pressure (`must_not`
items, incorrect claims).

Experiment tasks keep their base task's caller persona.

## E4: carrying out requests

**Why.** Decision accuracy shows whether the agent made the right call on each
request. E4 checks whether an agent that decides better also carries out
requests correctly. It re-scores E1's runs, with no new conversations:

- **execution accuracy:** each correct approval is executed exactly as the
  gold standard expects;
- **task success:** the conversation ends with the right database.

Both are defined in
[evaluation.md](evaluation.md#execution-accuracy-and-task-success-e4).

## E5: judge validation

**Why.** Decision accuracy is computed by code, but rationale and explanation
accuracy are graded by LLM judges, and they are where B gains most over A. E5
checks that the judges are accurate (they agree with an independent grading),
stable (they agree with themselves) and unbiased (their errors do not favour
either agent).

Each conversation has two judges: the rationale judge (did the agent establish
the facts that decide each request?) and the explanation judge (what was the
customer told?).

```bash
tau2 validate-judges sample results/task_run/A-baseline_luna-medium_all-tasks_3-trials \
  results/task_run/B-checklist-agent_luna-medium_all-tasks_3-trials \
  --per-run 20 --out results/judge_validation
tau2 validate-judges repeat results/judge_validation   # judge them again
# add grader_1, grader_2 and the reference grade to grades.json
tau2 validate-judges score results/judge_validation
```

`sample` takes 20 judged conversations from each luna E1 run (half where the judge
found a problem, one per task where possible). The folder holds:

| File | What it is |
|---|---|
| `judge_prompts/<conversation>.md` | The exact prompts both judges received; the graders answered these |
| `grades.json` | Every grade of each conversation: the judge's, its second judging, two independent graders' and the reference grade |
| `agreement.json` | The result of `score` |

Each conversation was graded by two of eight Claude grader agents, in the
judges' reply format and without seeing the judge's grade. Their disagreements
were settled into one reference grade, which was verified by three independent
manual checks. `score` grades every reply with the assessment's own code and
reports Cohen's κ per item (judge vs reference, judge vs its second judging)
and rationale and explanation accuracy on the sample under each. It reads the
runs' published `.gz` files, so it works from a fresh clone.

## Published results

Each final run keeps its `README.md`, `metrics.json`, every transcript
(`conversations/trial_<n>/`), `assessment.json.gz` and `results.json.gz` (the
conversations without the raw API responses); each experiment has a
`comparison.md`. To rebuild a run's report, unzip the two files in its folder
and run `tau2 report <run>`.
