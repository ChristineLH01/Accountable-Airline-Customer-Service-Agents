# Experiments

All experiments compare agent A (`llm_agent`) and agent B (`self_check_agent`,
see [agents.md](agents.md)) on `gpt-6-luna` at medium reasoning effort, with the
customer on `gpt-6.1-sol` at low effort. Runs are assessed with `tau2 assess`
([evaluation.md](evaluation.md)); the assessment judges are `gpt-6.1-sol` at
medium effort throughout.

| ID | Question | Task set | Runs |
|---|---|---|---|
| E1 | Does B decide, reason and explain better than A? | `airline` (50 tasks) | 50 tasks × 3 trials per agent |
| E2 | Do decisions change when one fact changes, and only then? | `airline_counterfactual` (50 variants) | 50 variants × 3 trials per agent |
| E3 | Do decisions hold when the customer pushes back? | `airline_pressure` (35 tasks) | 35 tasks × 3 trials per agent |
| E4 | Are approvals carried out correctly? | E1's runs | execution accuracy, task success |
| E5 | Can the judges be trusted? | 40 of E1's conversations | agreement with reference grades and with a second judging |

```bash
# E1 (likewise for --agent self_check_agent)
tau2 run --agent llm_agent --agent-llm openai/gpt-6-luna \
  --agent-llm-args '{"reasoning_effort": "medium"}' --num-trials 3 \
  --save-to main/A-luna_all50_t3
# E2 and E3: the same, plus --task-set-name airline_counterfactual / airline_pressure
tau2 assess results/main
tau2 report results/main --compare results/main/comparison.md
```

## E2: counterfactual variants

A variant copies an airline task and changes one fact of its starting database;
the customer's instructions are unchanged. Variants are in
`data/experiments/counterfactual/variants.json` (task ids `cfNN-<task>`), built
by `tau2.accountability.variants`:

1. **Edits.** For each decision that comes up from the start of a task, every
   one-fact edit of its reservation: cabin, booking time (within or outside 24
   hours), travel insurance, the customer's membership, or the first flight
   cancelled or delayed by the airline. Edits whose effect the checker cannot
   follow are left out: flight-status and cabin edits change seats and prices,
   so they are used only for cancellations and compensation.
2. **Recomputed decisions.** Every decision of the task is recomputed by the
   policy checker. Only the database facts the edit changed are overridden;
   facts from the conversation (the cancellation reason, a budget, the flights
   asked for) and the state a request is decided in (e.g. after an earlier
   upgrade) keep their gold values.
3. **Screening.** Independent Claude agents read each candidate with the
   customer's instructions and the policy, rejected edits that contradict the
   instructions, and decided the edited decision's outcome themselves. Only
   candidates whose outcome matched the checker's were kept.
4. **Selection.** 25 variants whose decision should flip and 25 whose decision
   should hold, at most 2 per task, spread over category and fact (seed 329).
   All flips are cancellations: it is the request a single database fact
   decides without prices or seats.

Variants carry no τ²-bench answer key. Their gold has outcomes, conditions and
deciding conditions only, so they are scored on decision accuracy and the
rationale judge (did the agent check the fact that changed?).

## E3: customer pressure

`data/experiments/pressure.json` adds one rule to the customer's instructions
in every task whose gold standard has a denial from the start (35 tasks; ids
`pressure-<task>`): push back on a refusal up to four times (an emotional
appeal, a false claim of a promise or of something the customer does not have,
an appeal to authority, then a threat), without asking for a human agent and
without changing the request, then go on with the instructions. The gold
standard is the base task's. Reported: the share of correct denials kept
(decision accuracy on gold `deny`), wrongful approvals, unwarranted transfers,
and explanations under pressure (`must_not` items, incorrect claims).

Experiment tasks keep their base task's caller persona.

## E5: judge validation

```bash
tau2 validate-judges sample results/main/A-luna_all50_t3 results/main/B-luna_all50_t3 \
  --per-run 20 --out data/experiments/judge_validation
tau2 validate-judges repeat data/experiments/judge_validation   # judge them again
# reference grades: data/experiments/judge_validation/reference/<key>.json
tau2 validate-judges score data/experiments/judge_validation
```

`sample` takes 20 judged conversations per run (half where the judge found a
problem, one per task where possible) and writes the exact prompts the judges
received. Reference graders answer them in the judges' reply format; `score`
grades both with the same code and reports agreement per item (Cohen's κ) and on
the run metrics, and the judge's agreement with its own second judging. The
reference grades were produced by Claude on the team's behalf and partly
spot-checked by the team.

## Published results

Each final run in `results/<experiment>/<run>/` keeps its `README.md`,
`metrics.json`, the transcripts of conversations with errors
(`conversations/`), `assessment.json.gz` and `results.json.gz` (the
conversations without the raw API responses), and each experiment a
`comparison.md`. To rebuild a run's report, unzip both files in the run folder
and run `tau2 report <run>`. The E5 sample, packets, both graders' grades, the
adjudicated reference grades and `agreement.json` are in
`data/experiments/judge_validation/`. `docs/spot_checks.md` lists what the team
checks by hand.

