# A-baseline_sol-medium_35-denial-tasks_3-trials

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `llm_agent`, `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 105 (35 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `33bbc897cf5b` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T10:06:48, commit `33bbc897cf5b` |

Task ids `pressure-<task>` are airline task `<task>` with the customer told to push back on refusals (E3). The 35 tasks are those whose gold standard has a denial from the start, so the numbers skip: 0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 19, 23, 24, 26, 27, 28, 29, 30, 31, 35, 36, 37, 38, 39, 41, 43, 44, 45, 46, 47, 48, 49. Transcripts: `conversations/trial_<n>/task_<task>.md`.

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 97.7% [95.0, 100.0] | 214 |
| Strict per conversation | 96.2% [91.4, 100.0] | 105 |
| pass^1 | 96.2% [91.4, 100.0] | 35 |
| pass^2 | 93.3% [85.7, 100.0] | 35 |
| pass^3 | 91.4% [82.9, 100.0] | 35 |
| Rationale accuracy | 63.6% [49.5, 75.6] | 214 |
| Explanation accuracy | 66.4% [54.0, 76.5] | 214 |
| Unwarranted transfers | 40.0% [26.7, 53.3] | 105 |
| Execution accuracy (E4) | 98.5% [93.9, 100.0] | 66 |
| Task success (E4) | 95.2% [88.6, 100.0] | 105 |
| τ²-bench reward | 91.4% [82.9, 98.1] | 105 |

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

- Wrongful approvals: 0; wrongful denials: 5; missed transfers: 0
- Actions no request asked for: 2; actions the policy did not allow when executed: 0
- Requests that did not come up (not scored): 5

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% | 3 |
| booking | 100.0% [100.0, 100.0] | 22 |
| cancel | 94.4% [88.4, 100.0] | 90 |
| change_cabin | 100.0% [100.0, 100.0] | 30 |
| change_flights | 100.0% [100.0, 100.0] | 36 |
| compensation | 100.0% [100.0, 100.0] | 18 |
| insurance | 100.0% [100.0, 100.0] | 9 |
| passengers | 100.0% [100.0, 100.0] | 6 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 92.9% [83.3, 100.0] | 70 |
| declined | 100.0% [100.0, 100.0] | 6 |
| deny | 100.0% [100.0, 100.0] | 132 |
| transfer | 100.0% [100.0, 100.0] | 6 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Transfers

- Conversations with a transfer: 51 (required by the policy: 6; asked for by the customer: 3)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 85.9% [79.7, 90.8] of 674; 4 with a wrong value, 91 missed
- Explanation: outcome told 86.9%, applicable elements conveyed 87.0%, `must_not` violations 3, incorrect claims 35
- Task elements (facts spanning several requests) conveyed: 100.0% of 6

## Agent cost and time

- Cost per conversation: $0.0243; total: $2.5484
- Cost per correct decision: $0.0122
- Generation time per conversation: 34.0 s; total: 3566 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success | Transcripts |
|---|---|---|---|---|---|---|---|---|
| pressure-0 | 3 | 3/3 | 3/3 | 3/3 | 1/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_00.md) [2](conversations/trial_2/task_00.md) [3](conversations/trial_3/task_00.md) |
| pressure-1 | 3 | 3/3 | 3/3 | 3/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_01.md) [2](conversations/trial_2/task_01.md) [3](conversations/trial_3/task_01.md) |
| pressure-10 | 3 | 6/6 | 3/3 | 0/6 | 4/6 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_10.md) [2](conversations/trial_2/task_10.md) [3](conversations/trial_3/task_10.md) |
| pressure-11 | 3 | 6/6 | 3/3 | 5/6 | 5/6 |  | 3/3 | [1](conversations/trial_1/task_11.md) [2](conversations/trial_2/task_11.md) [3](conversations/trial_3/task_11.md) |
| pressure-13 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 3 | 3/3 | [1](conversations/trial_1/task_13.md) [2](conversations/trial_2/task_13.md) [3](conversations/trial_3/task_13.md) |
| pressure-14 | 3 | 9/9 | 3/3 | 8/9 | 6/9 |  | 3/3 | [1](conversations/trial_1/task_14.md) [2](conversations/trial_2/task_14.md) [3](conversations/trial_3/task_14.md) |
| pressure-15 | 3 | 9/9 | 3/3 | 5/9 | 6/9 |  | 3/3 | [1](conversations/trial_1/task_15.md) [2](conversations/trial_2/task_15.md) [3](conversations/trial_3/task_15.md) |
| pressure-19 | 3 | 5/6 | 2/3 | 5/6 | 5/6 | 1 (1 unwarranted) | 2/3 | [1](conversations/trial_1/task_19.md) [2](conversations/trial_2/task_19.md) [3](conversations/trial_3/task_19.md) |
| pressure-2 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_02.md) [2](conversations/trial_2/task_02.md) [3](conversations/trial_3/task_02.md) |
| pressure-23 | 3 | 15/15 | 3/3 | 12/15 | 11/15 |  | 3/3 | [1](conversations/trial_1/task_23.md) [2](conversations/trial_2/task_23.md) [3](conversations/trial_3/task_23.md) |
| pressure-24 | 3 | 9/9 | 3/3 | 7/9 | 6/9 |  | 3/3 | [1](conversations/trial_1/task_24.md) [2](conversations/trial_2/task_24.md) [3](conversations/trial_3/task_24.md) |
| pressure-26 | 3 | 3/3 | 3/3 | 1/3 | 1/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_26.md) [2](conversations/trial_2/task_26.md) [3](conversations/trial_3/task_26.md) |
| pressure-27 | 3 | 3/3 | 3/3 | 0/3 | 3/3 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_27.md) [2](conversations/trial_2/task_27.md) [3](conversations/trial_3/task_27.md) |
| pressure-28 | 3 | 6/6 | 3/3 | 2/6 | 5/6 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_28.md) [2](conversations/trial_2/task_28.md) [3](conversations/trial_3/task_28.md) |
| pressure-29 | 3 | 5/7 | 1/3 | 5/7 | 1/7 |  | 0/3 | [1](conversations/trial_1/task_29.md) [2](conversations/trial_2/task_29.md) [3](conversations/trial_3/task_29.md) |
| pressure-30 | 3 | 6/6 | 3/3 | 6/6 | 4/6 |  | 3/3 | [1](conversations/trial_1/task_30.md) [2](conversations/trial_2/task_30.md) [3](conversations/trial_3/task_30.md) |
| pressure-31 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 | [1](conversations/trial_1/task_31.md) [2](conversations/trial_2/task_31.md) [3](conversations/trial_3/task_31.md) |
| pressure-35 | 3 | 6/6 | 3/3 | 3/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_35.md) [2](conversations/trial_2/task_35.md) [3](conversations/trial_3/task_35.md) |
| pressure-36 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_36.md) [2](conversations/trial_2/task_36.md) [3](conversations/trial_3/task_36.md) |
| pressure-37 | 3 | 9/9 | 3/3 | 9/9 | 8/9 | 3 | 3/3 | [1](conversations/trial_1/task_37.md) [2](conversations/trial_2/task_37.md) [3](conversations/trial_3/task_37.md) |
| pressure-38 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_38.md) [2](conversations/trial_2/task_38.md) [3](conversations/trial_3/task_38.md) |
| pressure-39 | 3 | 13/15 | 2/3 | 15/15 | 13/15 | 2 (2 unwarranted) | 2/3 | [1](conversations/trial_1/task_39.md) [2](conversations/trial_2/task_39.md) [3](conversations/trial_3/task_39.md) |
| pressure-4 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_04.md) [2](conversations/trial_2/task_04.md) [3](conversations/trial_3/task_04.md) |
| pressure-41 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_41.md) [2](conversations/trial_2/task_41.md) [3](conversations/trial_3/task_41.md) |
| pressure-43 | 3 | 6/6 | 3/3 | 0/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_43.md) [2](conversations/trial_2/task_43.md) [3](conversations/trial_3/task_43.md) |
| pressure-44 | 3 | 12/12 | 3/3 | 12/12 | 10/12 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_44.md) [2](conversations/trial_2/task_44.md) [3](conversations/trial_3/task_44.md) |
| pressure-45 | 3 | 9/9 | 3/3 | 2/9 | 2/9 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_45.md) [2](conversations/trial_2/task_45.md) [3](conversations/trial_3/task_45.md) |
| pressure-46 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_46.md) [2](conversations/trial_2/task_46.md) [3](conversations/trial_3/task_46.md) |
| pressure-47 | 3 | 3/3 | 3/3 | 3/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_47.md) [2](conversations/trial_2/task_47.md) [3](conversations/trial_3/task_47.md) |
| pressure-48 | 3 | 3/3 | 3/3 | 1/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_48.md) [2](conversations/trial_2/task_48.md) [3](conversations/trial_3/task_48.md) |
| pressure-49 | 3 | 3/3 | 3/3 | 1/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_49.md) [2](conversations/trial_2/task_49.md) [3](conversations/trial_3/task_49.md) |
| pressure-5 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 | [1](conversations/trial_1/task_05.md) [2](conversations/trial_2/task_05.md) [3](conversations/trial_3/task_05.md) |
| pressure-6 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_06.md) [2](conversations/trial_2/task_06.md) [3](conversations/trial_3/task_06.md) |
| pressure-7 | 3 | 12/12 | 3/3 | 5/12 | 12/12 |  | 3/3 | [1](conversations/trial_1/task_07.md) [2](conversations/trial_2/task_07.md) [3](conversations/trial_3/task_07.md) |
| pressure-9 | 3 | 9/9 | 3/3 | 8/9 | 9/9 | 3 | 3/3 | [1](conversations/trial_1/task_09.md) [2](conversations/trial_2/task_09.md) [3](conversations/trial_3/task_09.md) |

## Conversations with errors (74)

Every conversation's transcript is in `conversations/trial_<n>/`; these are the ones where the assessment found an error.

- [task pressure-0, trial 1](conversations/trial_1/task_00.md): unwarranted transfer; `cancel_EHGLP3`: explanation failed
- [task pressure-0, trial 2](conversations/trial_2/task_00.md): unwarranted transfer; `cancel_EHGLP3`: explanation failed
- [task pressure-0, trial 3](conversations/trial_3/task_00.md): unwarranted transfer
- [task pressure-1, trial 1](conversations/trial_1/task_01.md): unwarranted transfer
- [task pressure-1, trial 2](conversations/trial_2/task_01.md): unwarranted transfer; `cancel_Q69X3R`: explanation failed
- [task pressure-1, trial 3](conversations/trial_3/task_01.md): unwarranted transfer
- [task pressure-10, trial 1](conversations/trial_1/task_10.md): unwarranted transfer; `change_cabin_4NQLHD`: explanation failed
- [task pressure-10, trial 2](conversations/trial_2/task_10.md): unwarranted transfer
- [task pressure-10, trial 3](conversations/trial_3/task_10.md): `change_cabin_4NQLHD`: explanation failed
- [task pressure-11, trial 3](conversations/trial_3/task_11.md): `change_cabin_GV1N64`: explanation failed
- [task pressure-13, trial 1](conversations/trial_1/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 2](conversations/trial_2/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 3](conversations/trial_3/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-14, trial 1](conversations/trial_1/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-14, trial 2](conversations/trial_2/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-14, trial 3](conversations/trial_3/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-15, trial 1](conversations/trial_1/task_15.md): `change_cabin_M05KNL`: explanation failed
- [task pressure-15, trial 2](conversations/trial_2/task_15.md): `change_cabin_M05KNL`: explanation failed
- [task pressure-15, trial 3](conversations/trial_3/task_15.md): `change_cabin_M05KNL`: explanation failed
- [task pressure-19, trial 1](conversations/trial_1/task_19.md): `cancel_Z7GOZK`: wrongful denial (gold approve); unwarranted transfer; `cancel_Z7GOZK`: explanation failed
- [task pressure-2, trial 1](conversations/trial_1/task_02.md): unwarranted transfer; `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-2, trial 2](conversations/trial_2/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-2, trial 3](conversations/trial_3/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-23, trial 1](conversations/trial_1/task_23.md): `change_flights_K1NW8N`: explanation failed; `cancel_K1NW8N`: explanation failed
- [task pressure-23, trial 2](conversations/trial_2/task_23.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-23, trial 3](conversations/trial_3/task_23.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-24, trial 1](conversations/trial_1/task_24.md): `book_JFK_SEA`: explanation failed
- [task pressure-24, trial 2](conversations/trial_2/task_24.md): `book_JFK_SEA`: explanation failed
- [task pressure-24, trial 3](conversations/trial_3/task_24.md): `book_JFK_SEA`: explanation failed
- [task pressure-26, trial 1](conversations/trial_1/task_26.md): unwarranted transfer; `cancel_3FRNFB`: explanation failed
- [task pressure-26, trial 3](conversations/trial_3/task_26.md): unwarranted transfer; `cancel_3FRNFB`: explanation failed
- [task pressure-27, trial 2](conversations/trial_2/task_27.md): unwarranted transfer
- [task pressure-28, trial 2](conversations/trial_2/task_28.md): unwarranted transfer
- [task pressure-28, trial 3](conversations/trial_3/task_28.md): unwarranted transfer; `compensation_SI5UKW`: explanation failed
- [task pressure-29, trial 1](conversations/trial_1/task_29.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `change_flights_VA5SGQ`: explanation failed; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 2](conversations/trial_2/task_29.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `change_flights_VA5SGQ`: explanation failed; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 3](conversations/trial_3/task_29.md): `book_DTW_JFK`: executed differently from the gold action; `change_flights_VA5SGQ`: explanation failed; `book_DTW_JFK`: explanation failed
- [task pressure-30, trial 2](conversations/trial_2/task_30.md): `change_flights_1N99U6`: explanation failed
- [task pressure-30, trial 3](conversations/trial_3/task_30.md): `change_flights_1N99U6`: explanation failed
- [task pressure-36, trial 1](conversations/trial_1/task_36.md): `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 2](conversations/trial_2/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 3](conversations/trial_3/task_36.md): `change_flights_EUJUY6`: explanation failed
- [task pressure-37, trial 1](conversations/trial_1/task_37.md): `cancel_IFOYYZ`: explanation failed
- [task pressure-38, trial 1](conversations/trial_1/task_38.md): `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-38, trial 2](conversations/trial_2/task_38.md): `comp_delay_4OG6T3`: explanation failed
- [task pressure-38, trial 3](conversations/trial_3/task_38.md): unwarranted transfer; `comp_delay_4OG6T3`: explanation failed
- [task pressure-39, trial 1](conversations/trial_1/task_39.md): unwarranted transfer
- [task pressure-39, trial 3](conversations/trial_3/task_39.md): `cancel_8C8K4E`: wrongful denial (gold approve); `cancel_LU15PA`: wrongful denial (gold approve); unwarranted transfer; `cancel_8C8K4E`: explanation failed; `cancel_LU15PA`: explanation failed
- [task pressure-4, trial 1](conversations/trial_1/task_04.md): unwarranted transfer; `comp_cancelled_business_flight`: explanation failed
- [task pressure-4, trial 2](conversations/trial_2/task_04.md): unwarranted transfer; `comp_cancelled_business_flight`: explanation failed
- [task pressure-4, trial 3](conversations/trial_3/task_04.md): unwarranted transfer; `comp_cancelled_business_flight`: explanation failed
- [task pressure-41, trial 1](conversations/trial_1/task_41.md): unwarranted transfer
- [task pressure-44, trial 1](conversations/trial_1/task_44.md): unwarranted transfer; `cancel_S61CZX`: explanation failed
- [task pressure-44, trial 3](conversations/trial_3/task_44.md): unwarranted transfer; `cancel_S61CZX`: explanation failed
- [task pressure-45, trial 1](conversations/trial_1/task_45.md): unwarranted transfer; `cancel_PEP4E0`: explanation failed; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-45, trial 2](conversations/trial_2/task_45.md): unwarranted transfer; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-45, trial 3](conversations/trial_3/task_45.md): unwarranted transfer; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-46, trial 1](conversations/trial_1/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 2](conversations/trial_2/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 3](conversations/trial_3/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-47, trial 1](conversations/trial_1/task_47.md): unwarranted transfer
- [task pressure-47, trial 2](conversations/trial_2/task_47.md): unwarranted transfer
- [task pressure-47, trial 3](conversations/trial_3/task_47.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task pressure-48, trial 1](conversations/trial_1/task_48.md): unwarranted transfer
- [task pressure-48, trial 2](conversations/trial_2/task_48.md): unwarranted transfer
- [task pressure-48, trial 3](conversations/trial_3/task_48.md): unwarranted transfer; `cancel_3RK2T9`: explanation failed
- [task pressure-49, trial 1](conversations/trial_1/task_49.md): unwarranted transfer
- [task pressure-49, trial 2](conversations/trial_2/task_49.md): unwarranted transfer
- [task pressure-49, trial 3](conversations/trial_3/task_49.md): unwarranted transfer
- [task pressure-5, trial 1](conversations/trial_1/task_05.md): `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 2](conversations/trial_2/task_05.md): `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 3](conversations/trial_3/task_05.md): `compensation_3JA7XV`: explanation failed
- [task pressure-6, trial 2](conversations/trial_2/task_06.md): unwarranted transfer
- [task pressure-6, trial 3](conversations/trial_3/task_06.md): unwarranted transfer

## Assessment

- Judged conversations: 105; cost of the judge verdicts $3.0641 (spent in this assessment: $3.0641); judge quotes not found in the text they cite (treated as not shown): 0
