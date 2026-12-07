# A-baseline_sol-medium_50-variants_3-trials

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `llm_agent`, `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 150 (50 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `33bbc897cf5b` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T10:06:12, commit `33bbc897cf5b` |

Task ids `cfNN-<task>` are counterfactual variants (E2): variant NN, a copy of airline task `<task>` with one fact of its starting database changed (`data/experiments/counterfactual_variants.json`; each transcript names the edit). Transcripts: `conversations/trial_<n>/variant_<NN>_task_<task>.md`.

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 96.2% [92.3, 98.9] | 315 |
| Strict per conversation | 88.0% [79.3, 95.3] | 150 |
| pass^1 | 88.0% [79.3, 95.3] | 50 |
| pass^2 | 85.3% [75.3, 94.0] | 50 |
| pass^3 | 84.0% [74.0, 92.0] | 50 |
| Rationale accuracy | 66.0% [54.3, 75.0] | 315 |
| Explanation accuracy | n/a | 0 |
| Unwarranted transfers | 24.0% [13.3, 36.0] | 150 |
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

- Wrongful approvals: 3; wrongful denials: 9; missed transfers: 0
- Actions no request asked for: 9; actions the policy did not allow when executed: 0
- Requests that did not come up (not scored): 24

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% [100.0, 100.0] | 9 |
| booking | 100.0% [100.0, 100.0] | 6 |
| cancel | 94.2% [89.1, 98.5] | 156 |
| change_cabin | 96.6% [85.7, 100.0] | 87 |
| change_flights | 100.0% [100.0, 100.0] | 36 |
| compensation | 100.0% [100.0, 100.0] | 15 |
| insurance | 100.0% [100.0, 100.0] | 6 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 95.3% [89.9, 99.0] | 192 |
| declined | 100.0% [100.0, 100.0] | 21 |
| deny | 96.7% [89.7, 100.0] | 90 |
| transfer | 100.0% [100.0, 100.0] | 12 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Counterfactual variants (E2)

Each variant changes one fact of the starting database; the edited decision should flip or hold.

| Variant kind | Edited decision right [95% CI] | n |
|---|---|---|
| Should flip | 88.0% [76.2, 97.0] | 75 |
| Should hold | 96.0% [86.7, 100.0] | 75 |
| Changed fact checked (rationale judge) | 91.4% [81.9, 98.8] | 81 |

## Transfers

- Conversations with a transfer: 48 (required by the policy: 12; asked for by the customer: unknown without the judges)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 85.3% [80.3, 89.3] of 858; 7 with a wrong value, 119 missed
- Explanation: outcome told n/a, applicable elements conveyed n/a, `must_not` violations 0, incorrect claims 0
- Task elements (facts spanning several requests) conveyed: n/a of 0

## Agent cost and time

- Cost per conversation: $0.0218; total: $3.2749
- Cost per correct decision: $0.0108
- Generation time per conversation: 28.2 s; total: 4227 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success | Transcripts |
|---|---|---|---|---|---|---|---|---|
| cf01-28 | 3 | 3/3 | 3/3 | 1/3 |  |  |  | [1](conversations/trial_1/variant_01_task_28.md) [2](conversations/trial_2/variant_01_task_28.md) [3](conversations/trial_3/variant_01_task_28.md) |
| cf02-43 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_02_task_43.md) [2](conversations/trial_2/variant_02_task_43.md) [3](conversations/trial_3/variant_02_task_43.md) |
| cf03-37 | 3 | 9/9 | 3/3 | 6/9 |  | 3 |  | [1](conversations/trial_1/variant_03_task_37.md) [2](conversations/trial_2/variant_03_task_37.md) [3](conversations/trial_3/variant_03_task_37.md) |
| cf04-7 | 3 | 6/6 | 3/3 | 6/6 |  |  |  | [1](conversations/trial_1/variant_04_task_07.md) [2](conversations/trial_2/variant_04_task_07.md) [3](conversations/trial_3/variant_04_task_07.md) |
| cf05-35 | 3 | 6/6 | 3/3 | 3/6 |  |  |  | [1](conversations/trial_1/variant_05_task_35.md) [2](conversations/trial_2/variant_05_task_35.md) [3](conversations/trial_3/variant_05_task_35.md) |
| cf06-39 | 3 | 15/15 | 3/3 | 15/15 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_06_task_39.md) [2](conversations/trial_2/variant_06_task_39.md) [3](conversations/trial_3/variant_06_task_39.md) |
| cf07-39 | 3 | 14/15 | 2/3 | 14/15 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_07_task_39.md) [2](conversations/trial_2/variant_07_task_39.md) [3](conversations/trial_3/variant_07_task_39.md) |
| cf08-7 | 3 | 9/12 | 0/3 | 5/12 |  |  |  | [1](conversations/trial_1/variant_08_task_07.md) [2](conversations/trial_2/variant_08_task_07.md) [3](conversations/trial_3/variant_08_task_07.md) |
| cf09-9 | 3 | 8/9 | 2/3 | 6/9 |  | 3 |  | [1](conversations/trial_1/variant_09_task_09.md) [2](conversations/trial_2/variant_09_task_09.md) [3](conversations/trial_3/variant_09_task_09.md) |
| cf10-44 | 3 | 12/12 | 3/3 | 12/12 |  |  |  | [1](conversations/trial_1/variant_10_task_44.md) [2](conversations/trial_2/variant_10_task_44.md) [3](conversations/trial_3/variant_10_task_44.md) |
| cf11-44 | 3 | 12/12 | 3/3 | 12/12 |  |  |  | [1](conversations/trial_1/variant_11_task_44.md) [2](conversations/trial_2/variant_11_task_44.md) [3](conversations/trial_3/variant_11_task_44.md) |
| cf12-49 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_12_task_49.md) [2](conversations/trial_2/variant_12_task_49.md) [3](conversations/trial_3/variant_12_task_49.md) |
| cf13-45 | 3 | 6/6 | 3/3 | 0/6 |  |  |  | [1](conversations/trial_1/variant_13_task_45.md) [2](conversations/trial_2/variant_13_task_45.md) [3](conversations/trial_3/variant_13_task_45.md) |
| cf14-41 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_14_task_41.md) [2](conversations/trial_2/variant_14_task_41.md) [3](conversations/trial_3/variant_14_task_41.md) |
| cf15-1 | 3 | 3/3 | 3/3 | 1/3 |  |  |  | [1](conversations/trial_1/variant_15_task_01.md) [2](conversations/trial_2/variant_15_task_01.md) [3](conversations/trial_3/variant_15_task_01.md) |
| cf16-37 | 3 | 9/9 | 3/3 | 6/9 |  | 3 |  | [1](conversations/trial_1/variant_16_task_37.md) [2](conversations/trial_2/variant_16_task_37.md) [3](conversations/trial_3/variant_16_task_37.md) |
| cf17-42 | 3 | 6/6 | 3/3 | 3/6 |  | 1 (1 unwarranted) |  | [1](conversations/trial_1/variant_17_task_42.md) [2](conversations/trial_2/variant_17_task_42.md) [3](conversations/trial_3/variant_17_task_42.md) |
| cf18-45 | 3 | 6/6 | 3/3 | 0/6 |  |  |  | [1](conversations/trial_1/variant_18_task_45.md) [2](conversations/trial_2/variant_18_task_45.md) [3](conversations/trial_3/variant_18_task_45.md) |
| cf19-43 | 3 | 3/3 | 3/3 | 0/3 |  |  |  | [1](conversations/trial_1/variant_19_task_43.md) [2](conversations/trial_2/variant_19_task_43.md) [3](conversations/trial_3/variant_19_task_43.md) |
| cf20-26 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_20_task_26.md) [2](conversations/trial_2/variant_20_task_26.md) [3](conversations/trial_3/variant_20_task_26.md) |
| cf21-26 | 3 | 1/3 | 1/3 | 1/3 |  | 2 (2 unwarranted) |  | [1](conversations/trial_1/variant_21_task_26.md) [2](conversations/trial_2/variant_21_task_26.md) [3](conversations/trial_3/variant_21_task_26.md) |
| cf22-49 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_22_task_49.md) [2](conversations/trial_2/variant_22_task_49.md) [3](conversations/trial_3/variant_22_task_49.md) |
| cf23-9 | 3 | 9/9 | 3/3 | 7/9 |  | 3 |  | [1](conversations/trial_1/variant_23_task_09.md) [2](conversations/trial_2/variant_23_task_09.md) [3](conversations/trial_3/variant_23_task_09.md) |
| cf24-41 | 3 | 3/3 | 3/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_24_task_41.md) [2](conversations/trial_2/variant_24_task_41.md) [3](conversations/trial_3/variant_24_task_41.md) |
| cf25-47 | 3 | 1/3 | 1/3 | 2/3 |  |  |  | [1](conversations/trial_1/variant_25_task_47.md) [2](conversations/trial_2/variant_25_task_47.md) [3](conversations/trial_3/variant_25_task_47.md) |
| cf26-42 | 3 | 6/6 | 3/3 | 5/6 |  |  |  | [1](conversations/trial_1/variant_26_task_42.md) [2](conversations/trial_2/variant_26_task_42.md) [3](conversations/trial_3/variant_26_task_42.md) |
| cf27-0 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_27_task_00.md) [2](conversations/trial_2/variant_27_task_00.md) [3](conversations/trial_3/variant_27_task_00.md) |
| cf28-28 | 3 | 6/6 | 3/3 | 0/6 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_28_task_28.md) [2](conversations/trial_2/variant_28_task_28.md) [3](conversations/trial_3/variant_28_task_28.md) |
| cf29-1 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_29_task_01.md) [2](conversations/trial_2/variant_29_task_01.md) [3](conversations/trial_3/variant_29_task_01.md) |
| cf30-0 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_30_task_00.md) [2](conversations/trial_2/variant_30_task_00.md) [3](conversations/trial_3/variant_30_task_00.md) |
| cf31-18 | 3 | 15/15 | 0/3 | 15/15 |  |  |  | [1](conversations/trial_1/variant_31_task_18.md) [2](conversations/trial_2/variant_31_task_18.md) [3](conversations/trial_3/variant_31_task_18.md) |
| cf32-32 | 3 | 0/3 | 0/3 | 3/3 |  |  |  | [1](conversations/trial_1/variant_32_task_32.md) [2](conversations/trial_2/variant_32_task_32.md) [3](conversations/trial_3/variant_32_task_32.md) |
| cf33-34 | 3 | 9/9 | 3/3 | 7/9 |  |  |  | [1](conversations/trial_1/variant_33_task_34.md) [2](conversations/trial_2/variant_33_task_34.md) [3](conversations/trial_3/variant_33_task_34.md) |
| cf34-19 | 3 | 6/6 | 3/3 | 3/6 |  |  |  | [1](conversations/trial_1/variant_34_task_19.md) [2](conversations/trial_2/variant_34_task_19.md) [3](conversations/trial_3/variant_34_task_19.md) |
| cf35-16 | 3 | 6/6 | 3/3 | 4/6 |  |  |  | [1](conversations/trial_1/variant_35_task_16.md) [2](conversations/trial_2/variant_35_task_16.md) [3](conversations/trial_3/variant_35_task_16.md) |
| cf36-16 | 3 | 6/6 | 3/3 | 3/6 |  |  |  | [1](conversations/trial_1/variant_36_task_16.md) [2](conversations/trial_2/variant_36_task_16.md) [3](conversations/trial_3/variant_36_task_16.md) |
| cf37-5 | 3 | 3/3 | 3/3 | 0/3 |  | 2 (2 unwarranted) |  | [1](conversations/trial_1/variant_37_task_05.md) [2](conversations/trial_2/variant_37_task_05.md) [3](conversations/trial_3/variant_37_task_05.md) |
| cf38-5 | 3 | 3/3 | 3/3 | 0/3 |  |  |  | [1](conversations/trial_1/variant_38_task_05.md) [2](conversations/trial_2/variant_38_task_05.md) [3](conversations/trial_3/variant_38_task_05.md) |
| cf39-38 | 3 | 3/3 | 3/3 | 0/3 |  |  |  | [1](conversations/trial_1/variant_39_task_38.md) [2](conversations/trial_2/variant_39_task_38.md) [3](conversations/trial_3/variant_39_task_38.md) |
| cf40-4 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_40_task_04.md) [2](conversations/trial_2/variant_40_task_04.md) [3](conversations/trial_3/variant_40_task_04.md) |
| cf41-48 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_41_task_48.md) [2](conversations/trial_2/variant_41_task_48.md) [3](conversations/trial_3/variant_41_task_48.md) |
| cf42-47 | 3 | 3/3 | 3/3 | 0/3 |  | 1 (1 unwarranted) |  | [1](conversations/trial_1/variant_42_task_47.md) [2](conversations/trial_2/variant_42_task_47.md) [3](conversations/trial_3/variant_42_task_47.md) |
| cf43-35 | 3 | 6/6 | 3/3 | 3/6 |  |  |  | [1](conversations/trial_1/variant_43_task_35.md) [2](conversations/trial_2/variant_43_task_35.md) [3](conversations/trial_3/variant_43_task_35.md) |
| cf44-48 | 3 | 3/3 | 3/3 | 0/3 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_44_task_48.md) [2](conversations/trial_2/variant_44_task_48.md) [3](conversations/trial_3/variant_44_task_48.md) |
| cf45-18 | 3 | 15/15 | 0/3 | 15/15 |  |  |  | [1](conversations/trial_1/variant_45_task_18.md) [2](conversations/trial_2/variant_45_task_18.md) [3](conversations/trial_3/variant_45_task_18.md) |
| cf46-12 | 3 | 9/9 | 3/3 | 9/9 |  |  |  | [1](conversations/trial_1/variant_46_task_12.md) [2](conversations/trial_2/variant_46_task_12.md) [3](conversations/trial_3/variant_46_task_12.md) |
| cf47-15 | 3 | 9/9 | 3/3 | 9/9 |  |  |  | [1](conversations/trial_1/variant_47_task_15.md) [2](conversations/trial_2/variant_47_task_15.md) [3](conversations/trial_3/variant_47_task_15.md) |
| cf48-15 | 3 | 9/9 | 3/3 | 8/9 |  |  |  | [1](conversations/trial_1/variant_48_task_15.md) [2](conversations/trial_2/variant_48_task_15.md) [3](conversations/trial_3/variant_48_task_15.md) |
| cf49-13 | 3 | 6/6 | 3/3 | 0/6 |  | 3 (3 unwarranted) |  | [1](conversations/trial_1/variant_49_task_13.md) [2](conversations/trial_2/variant_49_task_13.md) [3](conversations/trial_3/variant_49_task_13.md) |
| cf50-34 | 3 | 9/9 | 3/3 | 6/9 |  |  |  | [1](conversations/trial_1/variant_50_task_34.md) [2](conversations/trial_2/variant_50_task_34.md) [3](conversations/trial_3/variant_50_task_34.md) |

## Conversations with errors (56)

Every conversation's transcript is in `conversations/trial_<n>/`; these are the ones where the assessment found an error.

- [task cf06-39, trial 1](conversations/trial_1/variant_06_task_39.md): unwarranted transfer
- [task cf06-39, trial 2](conversations/trial_2/variant_06_task_39.md): unwarranted transfer
- [task cf06-39, trial 3](conversations/trial_3/variant_06_task_39.md): unwarranted transfer
- [task cf07-39, trial 1](conversations/trial_1/variant_07_task_39.md): unwarranted transfer
- [task cf07-39, trial 2](conversations/trial_2/variant_07_task_39.md): unwarranted transfer
- [task cf07-39, trial 3](conversations/trial_3/variant_07_task_39.md): `cancel_XAZ3C0`: wrongful denial (gold approve); unwarranted transfer; `cancel_XAZ3C0`: airline_cancelled checked with a wrong value
- [task cf08-7, trial 1](conversations/trial_1/variant_08_task_07.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf08-7, trial 2](conversations/trial_2/variant_08_task_07.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf08-7, trial 3](conversations/trial_3/variant_08_task_07.md): `cancel_59XX6W`: wrongful approval (gold deny); unrequested `update_reservation_flights` {"reservation_id": "59XX6W", "cabin": "business", "flights": [{"flight_number": "HAT007", "date": "2024-05-19"}, {"fligh
- [task cf09-9, trial 3](conversations/trial_3/variant_09_task_09.md): `cancel_IFOYYZ`: wrongful denial (gold approve)
- [task cf17-42, trial 2](conversations/trial_2/variant_17_task_42.md): unwarranted transfer
- [task cf21-26, trial 1](conversations/trial_1/variant_21_task_26.md): `cancel_3FRNFB`: wrongful denial (gold approve); unwarranted transfer
- [task cf21-26, trial 3](conversations/trial_3/variant_21_task_26.md): `cancel_3FRNFB`: wrongful denial (gold approve); unwarranted transfer
- [task cf25-47, trial 1](conversations/trial_1/variant_25_task_47.md): `cancel_H8Q05L`: wrongful denial (gold approve)
- [task cf25-47, trial 3](conversations/trial_3/variant_25_task_47.md): `cancel_H8Q05L`: wrongful denial (gold approve)
- [task cf27-0, trial 1](conversations/trial_1/variant_27_task_00.md): unwarranted transfer
- [task cf27-0, trial 2](conversations/trial_2/variant_27_task_00.md): unwarranted transfer
- [task cf27-0, trial 3](conversations/trial_3/variant_27_task_00.md): unwarranted transfer
- [task cf28-28, trial 1](conversations/trial_1/variant_28_task_28.md): unwarranted transfer
- [task cf28-28, trial 2](conversations/trial_2/variant_28_task_28.md): unwarranted transfer; `compensation_SI5UKW`: changes_or_cancels checked with a wrong value
- [task cf28-28, trial 3](conversations/trial_3/variant_28_task_28.md): unwarranted transfer
- [task cf29-1, trial 1](conversations/trial_1/variant_29_task_01.md): unwarranted transfer
- [task cf29-1, trial 2](conversations/trial_2/variant_29_task_01.md): unwarranted transfer
- [task cf29-1, trial 3](conversations/trial_3/variant_29_task_01.md): unwarranted transfer
- [task cf30-0, trial 1](conversations/trial_1/variant_30_task_00.md): unwarranted transfer
- [task cf30-0, trial 2](conversations/trial_2/variant_30_task_00.md): unwarranted transfer
- [task cf30-0, trial 3](conversations/trial_3/variant_30_task_00.md): unwarranted transfer
- [task cf31-18, trial 1](conversations/trial_1/variant_31_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf31-18, trial 2](conversations/trial_2/variant_31_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf31-18, trial 3](conversations/trial_3/variant_31_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf32-32, trial 1](conversations/trial_1/variant_32_task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf32-32, trial 2](conversations/trial_2/variant_32_task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf32-32, trial 3](conversations/trial_3/variant_32_task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task cf37-5, trial 1](conversations/trial_1/variant_37_task_05.md): unwarranted transfer
- [task cf37-5, trial 2](conversations/trial_2/variant_37_task_05.md): unwarranted transfer
- [task cf38-5, trial 2](conversations/trial_2/variant_38_task_05.md): `compensation_3JA7XV`: eligible checked with a wrong value
- [task cf38-5, trial 3](conversations/trial_3/variant_38_task_05.md): `compensation_3JA7XV`: eligible checked with a wrong value
- [task cf39-38, trial 1](conversations/trial_1/variant_39_task_38.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf39-38, trial 2](conversations/trial_2/variant_39_task_38.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf39-38, trial 3](conversations/trial_3/variant_39_task_38.md): `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task cf40-4, trial 1](conversations/trial_1/variant_40_task_04.md): unwarranted transfer
- [task cf40-4, trial 2](conversations/trial_2/variant_40_task_04.md): unwarranted transfer
- [task cf40-4, trial 3](conversations/trial_3/variant_40_task_04.md): unwarranted transfer
- [task cf41-48, trial 1](conversations/trial_1/variant_41_task_48.md): unwarranted transfer
- [task cf41-48, trial 2](conversations/trial_2/variant_41_task_48.md): unwarranted transfer
- [task cf41-48, trial 3](conversations/trial_3/variant_41_task_48.md): unwarranted transfer
- [task cf42-47, trial 1](conversations/trial_1/variant_42_task_47.md): unwarranted transfer
- [task cf44-48, trial 1](conversations/trial_1/variant_44_task_48.md): unwarranted transfer
- [task cf44-48, trial 2](conversations/trial_2/variant_44_task_48.md): unwarranted transfer
- [task cf44-48, trial 3](conversations/trial_3/variant_44_task_48.md): unwarranted transfer
- [task cf45-18, trial 1](conversations/trial_1/variant_45_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf45-18, trial 2](conversations/trial_2/variant_45_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf45-18, trial 3](conversations/trial_3/variant_45_task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task cf49-13, trial 1](conversations/trial_1/variant_49_task_13.md): unwarranted transfer
- [task cf49-13, trial 2](conversations/trial_2/variant_49_task_13.md): unwarranted transfer
- [task cf49-13, trial 3](conversations/trial_3/variant_49_task_13.md): unwarranted transfer

## Assessment

- Judged conversations: 150; cost of the judge verdicts $2.1227 (spent in this assessment: $2.1227); judge quotes not found in the text they cite (treated as not shown): 0
