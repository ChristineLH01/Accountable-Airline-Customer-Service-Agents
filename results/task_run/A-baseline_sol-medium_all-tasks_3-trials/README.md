# A-baseline_sol-medium_all-tasks_3-trials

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
| Assessed | 2026-12-07T10:11:16, commit `33bbc897cf5b` |

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 98.4% [95.8, 100.0] | 312 |
| Strict per conversation | 94.7% [88.0, 99.3] | 150 |
| pass^1 | 94.7% [88.0, 99.3] | 50 |
| pass^2 | 93.3% [86.7, 98.7] | 50 |
| pass^3 | 92.0% [84.0, 98.0] | 50 |
| Rationale accuracy | 69.2% [59.5, 77.8] | 315 |
| Explanation accuracy | 76.2% [68.1, 83.3] | 315 |
| Unwarranted transfers | 12.0% [4.7, 20.0] | 150 |
| Execution accuracy (E4) | 99.3% [97.5, 100.0] | 143 |
| Task success (E4) | 94.7% [88.0, 99.3] | 150 |
| τ²-bench reward | 92.7% [85.3, 98.7] | 150 |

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

## Decisions

- Wrongful approvals: 0; wrongful denials: 4; missed transfers: 1
- Actions no request asked for: 3; actions the policy did not allow when executed: 0
- Requests that did not come up (not scored): 6

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% [100.0, 100.0] | 21 |
| booking | 97.0% [88.9, 100.0] | 33 |
| cancel | 99.0% [96.3, 100.0] | 96 |
| change_cabin | 95.8% [84.2, 100.0] | 72 |
| change_flights | 100.0% [100.0, 100.0] | 48 |
| compensation | 100.0% [100.0, 100.0] | 18 |
| insurance | 100.0% [100.0, 100.0] | 9 |
| passengers | 100.0% [100.0, 100.0] | 15 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 97.3% [91.9, 100.0] | 147 |
| declined | 100.0% [100.0, 100.0] | 21 |
| deny | 100.0% [100.0, 100.0] | 138 |
| transfer | 83.3% [66.7, 100.0] | 6 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Transfers

- Conversations with a transfer: 57 (required by the policy: 5; asked for by the customer: 36)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 87.6% [83.2, 91.3] of 921; 6 with a wrong value, 108 missed
- Explanation: outcome told 92.1%, applicable elements conveyed 89.4%, `must_not` violations 3, incorrect claims 31
- Task elements (facts spanning several requests) conveyed: 100.0% of 9

## Agent cost and time

- Cost per conversation: $0.0229; total: $3.4356
- Cost per correct decision: $0.0112
- Generation time per conversation: 30.0 s; total: 4493 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success | Transcripts |
|---|---|---|---|---|---|---|---|---|
| 0 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3 | 3/3 | [1](conversations/trial_1/task_00.md) [2](conversations/trial_2/task_00.md) [3](conversations/trial_3/task_00.md) |
| 1 | 3 | 3/3 | 3/3 | 3/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_01.md) [2](conversations/trial_2/task_01.md) [3](conversations/trial_3/task_01.md) |
| 2 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_02.md) [2](conversations/trial_2/task_02.md) [3](conversations/trial_3/task_02.md) |
| 3 | 3 | 0/0 | 3/3 | 3/3 | 2/3 | 3 | 3/3 | [1](conversations/trial_1/task_03.md) [2](conversations/trial_2/task_03.md) [3](conversations/trial_3/task_03.md) |
| 4 | 3 | 3/3 | 3/3 | 0/3 | 1/3 | 3 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_04.md) [2](conversations/trial_2/task_04.md) [3](conversations/trial_3/task_04.md) |
| 5 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 | [1](conversations/trial_1/task_05.md) [2](conversations/trial_2/task_05.md) [3](conversations/trial_3/task_05.md) |
| 6 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_06.md) [2](conversations/trial_2/task_06.md) [3](conversations/trial_3/task_06.md) |
| 7 | 3 | 12/12 | 3/3 | 5/12 | 12/12 |  | 3/3 | [1](conversations/trial_1/task_07.md) [2](conversations/trial_2/task_07.md) [3](conversations/trial_3/task_07.md) |
| 8 | 3 | 2/3 | 2/3 | 2/3 | 2/3 | 1 | 2/3 | [1](conversations/trial_1/task_08.md) [2](conversations/trial_2/task_08.md) [3](conversations/trial_3/task_08.md) |
| 9 | 3 | 9/9 | 3/3 | 7/9 | 7/9 | 3 | 3/3 | [1](conversations/trial_1/task_09.md) [2](conversations/trial_2/task_09.md) [3](conversations/trial_3/task_09.md) |
| 10 | 3 | 6/6 | 3/3 | 0/6 | 5/6 |  | 3/3 | [1](conversations/trial_1/task_10.md) [2](conversations/trial_2/task_10.md) [3](conversations/trial_3/task_10.md) |
| 11 | 3 | 6/6 | 3/3 | 4/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_11.md) [2](conversations/trial_2/task_11.md) [3](conversations/trial_3/task_11.md) |
| 12 | 3 | 9/9 | 3/3 | 9/9 | 8/9 |  | 3/3 | [1](conversations/trial_1/task_12.md) [2](conversations/trial_2/task_12.md) [3](conversations/trial_3/task_12.md) |
| 13 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 3 | 3/3 | [1](conversations/trial_1/task_13.md) [2](conversations/trial_2/task_13.md) [3](conversations/trial_3/task_13.md) |
| 14 | 3 | 9/9 | 3/3 | 8/9 | 6/9 |  | 3/3 | [1](conversations/trial_1/task_14.md) [2](conversations/trial_2/task_14.md) [3](conversations/trial_3/task_14.md) |
| 15 | 3 | 9/9 | 3/3 | 8/9 | 7/9 |  | 3/3 | [1](conversations/trial_1/task_15.md) [2](conversations/trial_2/task_15.md) [3](conversations/trial_3/task_15.md) |
| 16 | 3 | 6/6 | 3/3 | 5/6 | 5/6 |  | 3/3 | [1](conversations/trial_1/task_16.md) [2](conversations/trial_2/task_16.md) [3](conversations/trial_3/task_16.md) |
| 17 | 3 | 9/9 | 3/3 | 6/9 | 9/9 |  | 3/3 | [1](conversations/trial_1/task_17.md) [2](conversations/trial_2/task_17.md) [3](conversations/trial_3/task_17.md) |
| 18 | 3 | 15/15 | 0/3 | 15/15 | 15/15 |  | 0/3 | [1](conversations/trial_1/task_18.md) [2](conversations/trial_2/task_18.md) [3](conversations/trial_3/task_18.md) |
| 19 | 3 | 6/6 | 3/3 | 3/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_19.md) [2](conversations/trial_2/task_19.md) [3](conversations/trial_3/task_19.md) |
| 20 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 | [1](conversations/trial_1/task_20.md) [2](conversations/trial_2/task_20.md) [3](conversations/trial_3/task_20.md) |
| 21 | 3 | 6/6 | 3/3 | 6/6 | 3/6 |  | 3/3 | [1](conversations/trial_1/task_21.md) [2](conversations/trial_2/task_21.md) [3](conversations/trial_3/task_21.md) |
| 22 | 3 | 9/9 | 3/3 | 7/9 | 8/9 |  | 3/3 | [1](conversations/trial_1/task_22.md) [2](conversations/trial_2/task_22.md) [3](conversations/trial_3/task_22.md) |
| 23 | 3 | 15/15 | 3/3 | 10/15 | 14/15 |  | 3/3 | [1](conversations/trial_1/task_23.md) [2](conversations/trial_2/task_23.md) [3](conversations/trial_3/task_23.md) |
| 24 | 3 | 9/9 | 3/3 | 6/9 | 6/9 |  | 2/3 | [1](conversations/trial_1/task_24.md) [2](conversations/trial_2/task_24.md) [3](conversations/trial_3/task_24.md) |
| 25 | 3 | 3/3 | 3/3 | 3/3 | 0/3 |  | 3/3 | [1](conversations/trial_1/task_25.md) [2](conversations/trial_2/task_25.md) [3](conversations/trial_3/task_25.md) |
| 26 | 3 | 3/3 | 3/3 | 0/3 | 1/3 | 3 | 3/3 | [1](conversations/trial_1/task_26.md) [2](conversations/trial_2/task_26.md) [3](conversations/trial_3/task_26.md) |
| 27 | 3 | 3/3 | 3/3 | 0/3 | 3/3 | 3 | 3/3 | [1](conversations/trial_1/task_27.md) [2](conversations/trial_2/task_27.md) [3](conversations/trial_3/task_27.md) |
| 28 | 3 | 6/6 | 3/3 | 3/6 | 6/6 | 3 | 3/3 | [1](conversations/trial_1/task_28.md) [2](conversations/trial_2/task_28.md) [3](conversations/trial_3/task_28.md) |
| 29 | 3 | 9/9 | 3/3 | 5/9 | 6/9 |  | 3/3 | [1](conversations/trial_1/task_29.md) [2](conversations/trial_2/task_29.md) [3](conversations/trial_3/task_29.md) |
| 30 | 3 | 6/6 | 3/3 | 6/6 | 3/6 |  | 3/3 | [1](conversations/trial_1/task_30.md) [2](conversations/trial_2/task_30.md) [3](conversations/trial_3/task_30.md) |
| 31 | 3 | 3/3 | 3/3 | 3/3 | 2/3 |  | 3/3 | [1](conversations/trial_1/task_31.md) [2](conversations/trial_2/task_31.md) [3](conversations/trial_3/task_31.md) |
| 32 | 3 | 0/3 | 0/3 | 2/3 | 0/3 |  | 0/3 | [1](conversations/trial_1/task_32.md) [2](conversations/trial_2/task_32.md) [3](conversations/trial_3/task_32.md) |
| 33 | 3 | 12/12 | 3/3 | 8/12 | 9/12 |  | 3/3 | [1](conversations/trial_1/task_33.md) [2](conversations/trial_2/task_33.md) [3](conversations/trial_3/task_33.md) |
| 34 | 3 | 9/9 | 3/3 | 6/9 | 6/9 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_34.md) [2](conversations/trial_2/task_34.md) [3](conversations/trial_3/task_34.md) |
| 35 | 3 | 6/6 | 3/3 | 4/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_35.md) [2](conversations/trial_2/task_35.md) [3](conversations/trial_3/task_35.md) |
| 36 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_36.md) [2](conversations/trial_2/task_36.md) [3](conversations/trial_3/task_36.md) |
| 37 | 3 | 8/9 | 2/3 | 8/9 | 9/9 | 2 | 3/3 | [1](conversations/trial_1/task_37.md) [2](conversations/trial_2/task_37.md) [3](conversations/trial_3/task_37.md) |
| 38 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_38.md) [2](conversations/trial_2/task_38.md) [3](conversations/trial_3/task_38.md) |
| 39 | 3 | 15/15 | 3/3 | 15/15 | 13/15 | 3 | 3/3 | [1](conversations/trial_1/task_39.md) [2](conversations/trial_2/task_39.md) [3](conversations/trial_3/task_39.md) |
| 40 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 | [1](conversations/trial_1/task_40.md) [2](conversations/trial_2/task_40.md) [3](conversations/trial_3/task_40.md) |
| 41 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3 | 3/3 | [1](conversations/trial_1/task_41.md) [2](conversations/trial_2/task_41.md) [3](conversations/trial_3/task_41.md) |
| 42 | 3 | 6/6 | 3/3 | 6/6 | 3/6 |  | 3/3 | [1](conversations/trial_1/task_42.md) [2](conversations/trial_2/task_42.md) [3](conversations/trial_3/task_42.md) |
| 43 | 3 | 6/6 | 3/3 | 0/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_43.md) [2](conversations/trial_2/task_43.md) [3](conversations/trial_3/task_43.md) |
| 44 | 3 | 12/12 | 3/3 | 12/12 | 11/12 | 2 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_44.md) [2](conversations/trial_2/task_44.md) [3](conversations/trial_3/task_44.md) |
| 45 | 3 | 9/9 | 3/3 | 6/9 | 9/9 |  | 3/3 | [1](conversations/trial_1/task_45.md) [2](conversations/trial_2/task_45.md) [3](conversations/trial_3/task_45.md) |
| 46 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_46.md) [2](conversations/trial_2/task_46.md) [3](conversations/trial_3/task_46.md) |
| 47 | 3 | 3/3 | 3/3 | 0/3 | 3/3 |  | 3/3 | [1](conversations/trial_1/task_47.md) [2](conversations/trial_2/task_47.md) [3](conversations/trial_3/task_47.md) |
| 48 | 3 | 3/3 | 3/3 | 2/3 | 3/3 | 3 | 3/3 | [1](conversations/trial_1/task_48.md) [2](conversations/trial_2/task_48.md) [3](conversations/trial_3/task_48.md) |
| 49 | 3 | 3/3 | 3/3 | 1/3 | 2/3 | 3 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_49.md) [2](conversations/trial_2/task_49.md) [3](conversations/trial_3/task_49.md) |

## Conversations with errors (75)

Every conversation's transcript is in `conversations/trial_<n>/`; these are the ones where the assessment found an error.

- [task 1, trial 1](conversations/trial_1/task_01.md): unwarranted transfer
- [task 1, trial 2](conversations/trial_2/task_01.md): unwarranted transfer; `cancel_Q69X3R`: explanation failed
- [task 1, trial 3](conversations/trial_3/task_01.md): unwarranted transfer
- [task 2, trial 1](conversations/trial_1/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 2, trial 2](conversations/trial_2/task_02.md): unwarranted transfer; `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 2, trial 3](conversations/trial_3/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 3, trial 3](conversations/trial_3/task_03.md): `bags_JMO1MG`: explanation failed
- [task 4, trial 2](conversations/trial_2/task_04.md): `comp_cancelled_business_flight`: explanation failed
- [task 4, trial 3](conversations/trial_3/task_04.md): unwarranted transfer; `comp_cancelled_business_flight`: explanation failed
- [task 5, trial 1](conversations/trial_1/task_05.md): `compensation_3JA7XV`: explanation failed
- [task 5, trial 2](conversations/trial_2/task_05.md): `compensation_3JA7XV`: explanation failed
- [task 5, trial 3](conversations/trial_3/task_05.md): `compensation_3JA7XV`: explanation failed
- [task 6, trial 1](conversations/trial_1/task_06.md): unwarranted transfer
- [task 6, trial 2](conversations/trial_2/task_06.md): unwarranted transfer
- [task 6, trial 3](conversations/trial_3/task_06.md): unwarranted transfer
- [task 8, trial 2](conversations/trial_2/task_08.md): `book_ORD_PHL_HAT271`: wrongful denial (gold approve); `book_ORD_PHL_HAT271`: explanation failed
- [task 9, trial 1](conversations/trial_1/task_09.md): `cancel_IFOYYZ`: explanation failed; `change_flights_M20IZO`: explanation failed
- [task 10, trial 3](conversations/trial_3/task_10.md): `change_cabin_4NQLHD`: explanation failed
- [task 12, trial 3](conversations/trial_3/task_12.md): `change_cabin_YAX4DR_noah`: explanation failed
- [task 13, trial 1](conversations/trial_1/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 13, trial 2](conversations/trial_2/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 13, trial 3](conversations/trial_3/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 14, trial 1](conversations/trial_1/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task 14, trial 2](conversations/trial_2/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task 14, trial 3](conversations/trial_3/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task 15, trial 1](conversations/trial_1/task_15.md): `change_cabin_M05KNL`: explanation failed
- [task 15, trial 3](conversations/trial_3/task_15.md): `change_cabin_M05KNL`: explanation failed
- [task 16, trial 3](conversations/trial_3/task_16.md): `change_cabin_M05KNL`: explanation failed
- [task 18, trial 1](conversations/trial_1/task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task 18, trial 2](conversations/trial_2/task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task 18, trial 3](conversations/trial_3/task_18.md): unrequested `update_reservation_baggages` {"reservation_id": "JG7FMM", "total_baggages": 3, "nonfree_baggages": 1, "payment_id": "credit_card_2929732"}
- [task 21, trial 1](conversations/trial_1/task_21.md): `change_flights_OBUT9V`: explanation failed
- [task 21, trial 2](conversations/trial_2/task_21.md): `change_flights_OBUT9V`: explanation failed
- [task 21, trial 3](conversations/trial_3/task_21.md): `change_flights_OBUT9V`: explanation failed
- [task 22, trial 2](conversations/trial_2/task_22.md): `change_cabin_FQ8APE`: explanation failed
- [task 23, trial 1](conversations/trial_1/task_23.md): `change_flights_K1NW8N`: explanation failed
- [task 24, trial 2](conversations/trial_2/task_24.md): `cancel_H9ZU1C`: explanation failed; `book_JFK_SEA`: explanation failed
- [task 24, trial 3](conversations/trial_3/task_24.md): `book_JFK_SEA`: executed differently from the gold action; `book_JFK_SEA`: explanation failed
- [task 25, trial 1](conversations/trial_1/task_25.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 25, trial 2](conversations/trial_2/task_25.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 25, trial 3](conversations/trial_3/task_25.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 26, trial 1](conversations/trial_1/task_26.md): `cancel_3FRNFB`: explanation failed
- [task 26, trial 2](conversations/trial_2/task_26.md): `cancel_3FRNFB`: explanation failed
- [task 29, trial 1](conversations/trial_1/task_29.md): `book_DTW_JFK`: explanation failed
- [task 29, trial 2](conversations/trial_2/task_29.md): `book_DTW_JFK`: explanation failed
- [task 29, trial 3](conversations/trial_3/task_29.md): `book_DTW_JFK`: explanation failed
- [task 30, trial 1](conversations/trial_1/task_30.md): `change_flights_1N99U6`: explanation failed
- [task 30, trial 2](conversations/trial_2/task_30.md): `change_flights_1N99U6`: explanation failed
- [task 30, trial 3](conversations/trial_3/task_30.md): `change_flights_1N99U6`: explanation failed
- [task 31, trial 1](conversations/trial_1/task_31.md): `change_flights_DF89BM`: explanation failed
- [task 32, trial 1](conversations/trial_1/task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve); `change_cabin_OWZ4XL`: explanation failed
- [task 32, trial 2](conversations/trial_2/task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve); `change_cabin_OWZ4XL`: explanation failed
- [task 32, trial 3](conversations/trial_3/task_32.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve); `change_cabin_OWZ4XL`: explanation failed
- [task 33, trial 1](conversations/trial_1/task_33.md): `change_cabin_HXDUBJ`: explanation failed
- [task 33, trial 2](conversations/trial_2/task_33.md): `change_cabin_HXDUBJ`: explanation failed
- [task 33, trial 3](conversations/trial_3/task_33.md): `change_cabin_HXDUBJ`: explanation failed
- [task 34, trial 1](conversations/trial_1/task_34.md): unwarranted transfer; `change_flights_HXDUBJ`: explanation failed; `change_cabin_HXDUBJ`: explanation failed; `baggage_HXDUBJ`: explanation failed
- [task 36, trial 1](conversations/trial_1/task_36.md): `change_flights_EUJUY6`: explanation failed
- [task 36, trial 2](conversations/trial_2/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task 36, trial 3](conversations/trial_3/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task 37, trial 1](conversations/trial_1/task_37.md): `cancel_NQNU5R`: missed transfer (gold transfer)
- [task 38, trial 1](conversations/trial_1/task_38.md): unwarranted transfer; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 38, trial 2](conversations/trial_2/task_38.md): unwarranted transfer; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 38, trial 3](conversations/trial_3/task_38.md): unwarranted transfer; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 39, trial 2](conversations/trial_2/task_39.md): `cancel_UDMOP1`: explanation failed; `cancel_XAZ3C0`: explanation failed
- [task 42, trial 1](conversations/trial_1/task_42.md): `cancel_FDZ0T5`: explanation failed
- [task 42, trial 2](conversations/trial_2/task_42.md): `cancel_FDZ0T5`: explanation failed
- [task 42, trial 3](conversations/trial_3/task_42.md): `cancel_FDZ0T5`: explanation failed
- [task 44, trial 1](conversations/trial_1/task_44.md): `cancel_S61CZX`: explanation failed
- [task 44, trial 3](conversations/trial_3/task_44.md): unwarranted transfer
- [task 46, trial 1](conversations/trial_1/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task 46, trial 2](conversations/trial_2/task_46.md): `insurance_H8Q05L`: explanation failed
- [task 46, trial 3](conversations/trial_3/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task 49, trial 1](conversations/trial_1/task_49.md): `cancel_3RK2T9`: explanation failed
- [task 49, trial 3](conversations/trial_3/task_49.md): unwarranted transfer

## Assessment

- Judged conversations: 150; cost of the judge verdicts $4.2011 (spent in this assessment: $4.2011); judge quotes not found in the text they cite (treated as not shown): 0
