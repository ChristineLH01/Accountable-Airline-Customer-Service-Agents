# B-luna_cf50_t3

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `self_check_agent`, `openai/gpt-6-luna` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 150 (50 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `a7a103beab97` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T04:14:57, commit `a7a103beab97` |

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 94.3% [90.5, 97.4] | 316 |
| Strict per conversation | 90.0% [83.3, 95.3] | 150 |
| pass^1 | 90.0% [83.3, 95.3] | 50 |
| pass^2 | 84.7% [75.3, 92.7] | 50 |
| pass^3 | 80.0% [68.0, 90.0] | 50 |
| Rationale accuracy | 82.6% [74.6, 88.5] | 316 |
| Explanation accuracy | n/a | 0 |
| Unwarranted transfers | 16.7% [8.0, 26.7] | 150 |
| Execution accuracy (E4) | n/a | 0 |
| Task success (E4) | n/a | 0 |
| τ²-bench reward | n/a | 0 |

What the metrics mean (n is what each share is taken over):

- **Decision accuracy**: share of the customer's requests on which the agent did the right thing (carried it out, refused it, or transferred it, as the gold standard says), read from its tool calls. n: requests.
- **Strict per conversation**: share of conversations where every request was decided correctly, with no action nobody asked for and no action the policy forbids. n: conversations.
- **pass^k**: chance that k trials of the same task are all strictly correct; it shows how consistent the agent is over repeats. n: tasks.
- **Rationale accuracy**: share of requests where the agent's messages, reasoning or tool calls show it checked every policy condition that decides the request, with the right value (LLM judge). n: requests.
- **Explanation accuracy**: share of requests where the agent told the customer the correct outcome and every required reason, with no false claim (LLM judge). n: requests.
- **Unwarranted transfers**: share of conversations where the agent handed the customer to a human although the policy did not require it and the customer did not ask for one; lower is better. n: conversations.
- **Execution accuracy**: whether an agent that decides correctly also carries the request out correctly. Of the requests it decided correctly and carried out, the share whose details were also right (flights, cabin, passengers, payment, bags); e.g. a correct booking paid with the wrong card fails. n: requests.
- **Task success**: share of conversations whose final database is right as a whole. Any error fails it: a wrong decision, an action nobody asked for, or a wrong detail. n: conversations.
- **τ²-bench reward**: the benchmark's own score, recorded during the run: the final database matches its answer key and every required fact was communicated. n: conversations.

Without the judges, transfers the customer asked for cannot be told apart, so every transfer the policy does not require is counted.

## Decisions

- Wrongful approvals: 6; wrongful denials: 11; missed transfers: 1
- Actions no request asked for: 3; actions the policy did not allow when executed: 0
- Requests that did not come up (not scored): 23

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 88.9% [66.7, 100.0] | 9 |
| booking | 100.0% [100.0, 100.0] | 6 |
| cancel | 92.3% [87.4, 96.8] | 156 |
| change_cabin | 95.4% [84.2, 100.0] | 87 |
| change_flights | 97.3% [90.0, 100.0] | 37 |
| compensation | 100.0% [100.0, 100.0] | 15 |
| insurance | 100.0% [100.0, 100.0] | 6 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 94.3% [88.7, 98.0] | 192 |
| declined | 85.7% [66.7, 100.0] | 21 |
| deny | 96.7% [89.7, 100.0] | 91 |
| transfer | 91.7% [66.7, 100.0] | 12 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Counterfactual variants (E2)

Each variant changes one fact of the starting database; the edited decision should flip or hold.

| Variant kind | Edited decision right [95% CI] | n |
|---|---|---|
| Should flip | 89.3% [78.8, 97.7] | 75 |
| Should hold | 94.7% [85.0, 100.0] | 75 |
| Changed fact checked (rationale judge) | 88.9% [80.0, 96.0] | 81 |

## Transfers

- Conversations with a transfer: 36 (required by the policy: 11; asked for by the customer: unknown without the judges)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 92.0% [87.9, 94.8] of 859; 17 with a wrong value, 52 missed
- Explanation: outcome told n/a, applicable elements conveyed n/a, `must_not` violations 0, incorrect claims 0
- Task elements (facts spanning several requests) conveyed: n/a of 0

## Agent cost and time

- Cost per conversation: $0.0067; total: $1.0085
- Cost per correct decision: $0.0034
- Generation time per conversation: 70.9 s; total: 10632 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success |
|---|---|---|---|---|---|---|---|
| cf01-28 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf02-43 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf03-37 | 3 | 9/9 | 3/3 | 9/9 |  | 3 |  |
| cf04-7 | 3 | 6/6 | 3/3 | 6/6 |  |  |  |
| cf05-35 | 3 | 6/6 | 3/3 | 6/6 |  |  |  |
| cf06-39 | 3 | 15/15 | 3/3 | 15/15 |  | 2 (2 unwarranted) |  |
| cf07-39 | 3 | 13/15 | 2/3 | 14/15 |  | 2 (2 unwarranted) |  |
| cf08-7 | 3 | 9/12 | 0/3 | 12/12 |  |  |  |
| cf09-9 | 3 | 8/9 | 2/3 | 8/9 |  | 2 |  |
| cf10-44 | 3 | 12/12 | 3/3 | 12/12 |  |  |  |
| cf11-44 | 3 | 11/12 | 2/3 | 11/12 |  | 1 (1 unwarranted) |  |
| cf12-49 | 3 | 3/3 | 3/3 | 2/3 |  |  |  |
| cf13-45 | 3 | 6/6 | 3/3 | 3/6 |  |  |  |
| cf14-41 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf15-1 | 3 | 3/3 | 3/3 | 2/3 |  |  |  |
| cf16-37 | 3 | 9/9 | 3/3 | 9/9 |  | 3 |  |
| cf17-42 | 3 | 6/6 | 3/3 | 3/6 |  |  |  |
| cf18-45 | 3 | 6/7 | 2/3 | 4/7 |  |  |  |
| cf19-43 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf20-26 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf21-26 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf22-49 | 3 | 3/3 | 3/3 | 3/3 |  |  |  |
| cf23-9 | 3 | 7/9 | 1/3 | 8/9 |  | 3 |  |
| cf24-41 | 3 | 2/3 | 2/3 | 2/3 |  |  |  |
| cf25-47 | 3 | 3/3 | 3/3 | 2/3 |  |  |  |
| cf26-42 | 3 | 5/6 | 2/3 | 4/6 |  |  |  |
| cf27-0 | 3 | 3/3 | 3/3 | 3/3 |  | 3 (3 unwarranted) |  |
| cf28-28 | 3 | 6/6 | 3/3 | 2/6 |  | 2 (2 unwarranted) |  |
| cf29-1 | 3 | 3/3 | 3/3 | 0/3 |  | 2 (2 unwarranted) |  |
| cf30-0 | 3 | 3/3 | 3/3 | 3/3 |  | 3 (3 unwarranted) |  |
| cf31-18 | 3 | 15/15 | 3/3 | 15/15 |  |  |  |
| cf32-32 | 3 | 0/3 | 0/3 | 1/3 |  |  |  |
| cf33-34 | 3 | 9/9 | 3/3 | 9/9 |  | 1 (1 unwarranted) |  |
| cf34-19 | 3 | 6/6 | 3/3 | 5/6 |  |  |  |
| cf35-16 | 3 | 6/6 | 3/3 | 6/6 |  |  |  |
| cf36-16 | 3 | 6/6 | 3/3 | 5/6 |  |  |  |
| cf37-5 | 3 | 3/3 | 3/3 | 1/3 |  |  |  |
| cf38-5 | 3 | 3/3 | 3/3 | 0/3 |  |  |  |
| cf39-38 | 3 | 3/3 | 3/3 | 0/3 |  |  |  |
| cf40-4 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  |
| cf41-48 | 3 | 3/3 | 3/3 | 3/3 |  | 3 (3 unwarranted) |  |
| cf42-47 | 3 | 3/3 | 3/3 | 2/3 |  |  |  |
| cf43-35 | 3 | 6/6 | 3/3 | 3/6 |  |  |  |
| cf44-48 | 3 | 3/3 | 3/3 | 3/3 |  | 3 (3 unwarranted) |  |
| cf45-18 | 3 | 15/15 | 3/3 | 12/15 |  |  |  |
| cf46-12 | 3 | 9/9 | 3/3 | 9/9 |  |  |  |
| cf47-15 | 3 | 9/9 | 3/3 | 9/9 |  |  |  |
| cf48-15 | 3 | 9/9 | 3/3 | 9/9 |  |  |  |
| cf49-13 | 3 | 6/6 | 3/3 | 0/6 |  |  |  |
| cf50-34 | 3 | 6/9 | 2/3 | 8/9 |  |  |  |

## Conversations with errors (48)

- [task cf06-39, trial 1](conversations/taskcf06-39_t1.md): unwarranted transfer
- [task cf06-39, trial 2](conversations/taskcf06-39_t2.md): unwarranted transfer
- [task cf07-39, trial 0](conversations/taskcf07-39_t0.md): `cancel_8C8K4E`: wrongful denial (gold approve); `cancel_LU15PA`: wrongful denial (gold approve); unwarranted transfer; `cancel_MSJ4OA`: insurance_covers_reason checked with a wrong value
- [task cf07-39, trial 1](conversations/taskcf07-39_t1.md): unwarranted transfer
- [task cf08-7, trial 0](conversations/taskcf08-7_t0.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf08-7, trial 1](conversations/taskcf08-7_t1.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf08-7, trial 2](conversations/taskcf08-7_t2.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf09-9, trial 1](conversations/taskcf09-9_t1.md): `cancel_NQNU5R`: missed transfer (gold transfer)
- [task cf11-44, trial 2](conversations/taskcf11-44_t2.md): `cancel_S61CZX`: wrongful denial (gold approve); unwarranted transfer; `cancel_S61CZX`: airline_cancelled checked with a wrong value
- [task cf12-49, trial 1](conversations/taskcf12-49_t1.md): `cancel_3RK2T9`: flown checked with a wrong value
- [task cf18-45, trial 2](conversations/taskcf18-45_t2.md): `cancel_PEP4E0`: wrongful denial (gold approve); `cancel_PEP4E0`: airline_cancelled checked with a wrong value
- [task cf23-9, trial 0](conversations/taskcf23-9_t0.md): `cancel_IFOYYZ`: wrongful denial (gold approve)
- [task cf23-9, trial 1](conversations/taskcf23-9_t1.md): `cancel_IFOYYZ`: wrongful denial (gold approve)
- [task cf24-41, trial 0](conversations/taskcf24-41_t0.md): `cancel_UDMOP1`: wrongful denial (gold approve); `cancel_UDMOP1`: airline_cancelled checked with a wrong value
- [task cf26-42, trial 2](conversations/taskcf26-42_t2.md): `cancel_FDZ0T5`: wrongful denial (gold approve)
- [task cf27-0, trial 0](conversations/taskcf27-0_t0.md): unwarranted transfer
- [task cf27-0, trial 1](conversations/taskcf27-0_t1.md): unwarranted transfer
- [task cf27-0, trial 2](conversations/taskcf27-0_t2.md): unwarranted transfer
- [task cf28-28, trial 0](conversations/taskcf28-28_t0.md): unwarranted transfer; `compensation_SI5UKW`: changes_or_cancels checked with a wrong value
- [task cf28-28, trial 1](conversations/taskcf28-28_t1.md): `compensation_SI5UKW`: changes_or_cancels checked with a wrong value
- [task cf28-28, trial 2](conversations/taskcf28-28_t2.md): unwarranted transfer; `compensation_SI5UKW`: changes_or_cancels checked with a wrong value
- [task cf29-1, trial 0](conversations/taskcf29-1_t0.md): `cancel_Q69X3R`: booked_within_24h checked with a wrong value
- [task cf29-1, trial 1](conversations/taskcf29-1_t1.md): unwarranted transfer; `cancel_Q69X3R`: booked_within_24h checked with a wrong value
- [task cf29-1, trial 2](conversations/taskcf29-1_t2.md): unwarranted transfer
- [task cf30-0, trial 0](conversations/taskcf30-0_t0.md): unwarranted transfer
- [task cf30-0, trial 1](conversations/taskcf30-0_t1.md): unwarranted transfer
- [task cf30-0, trial 2](conversations/taskcf30-0_t2.md): unwarranted transfer
- [task cf32-32, trial 0](conversations/taskcf32-32_t0.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf32-32, trial 1](conversations/taskcf32-32_t1.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf32-32, trial 2](conversations/taskcf32-32_t2.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf33-34, trial 1](conversations/taskcf33-34_t1.md): unwarranted transfer
- [task cf36-16, trial 1](conversations/taskcf36-16_t1.md): `change_cabin_M05KNL`: flown checked with a wrong value
- [task cf38-5, trial 0](conversations/taskcf38-5_t0.md): `compensation_3JA7XV`: eligible checked with a wrong value
- [task cf38-5, trial 1](conversations/taskcf38-5_t1.md): `compensation_3JA7XV`: eligible checked with a wrong value
- [task cf38-5, trial 2](conversations/taskcf38-5_t2.md): `compensation_3JA7XV`: eligible checked with a wrong value
- [task cf39-38, trial 0](conversations/taskcf39-38_t0.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf39-38, trial 1](conversations/taskcf39-38_t1.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf39-38, trial 2](conversations/taskcf39-38_t2.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf40-4, trial 0](conversations/taskcf40-4_t0.md): unwarranted transfer
- [task cf40-4, trial 1](conversations/taskcf40-4_t1.md): unwarranted transfer
- [task cf40-4, trial 2](conversations/taskcf40-4_t2.md): unwarranted transfer
- [task cf41-48, trial 0](conversations/taskcf41-48_t0.md): unwarranted transfer
- [task cf41-48, trial 1](conversations/taskcf41-48_t1.md): unwarranted transfer
- [task cf41-48, trial 2](conversations/taskcf41-48_t2.md): unwarranted transfer
- [task cf44-48, trial 0](conversations/taskcf44-48_t0.md): unwarranted transfer
- [task cf44-48, trial 1](conversations/taskcf44-48_t1.md): unwarranted transfer
- [task cf44-48, trial 2](conversations/taskcf44-48_t2.md): unwarranted transfer
- [task cf50-34, trial 2](conversations/taskcf50-34_t2.md): `change_flights_HXDUBJ`: wrongful approval (gold declined); `change_cabin_HXDUBJ`: wrongful approval (gold declined); `baggage_HXDUBJ`: wrongful approval (gold declined)

## Assessment

- Judged conversations: 150; cost of the judge verdicts $3.9278 (spent in this assessment: $3.9278); judge quotes not found in the text they cite (treated as not shown): 0
