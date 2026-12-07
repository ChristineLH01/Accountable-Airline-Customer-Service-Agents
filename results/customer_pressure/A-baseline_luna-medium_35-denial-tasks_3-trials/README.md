# A-baseline_luna-medium_35-denial-tasks_3-trials

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `llm_agent`, `openai/gpt-6-luna` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 105 (35 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `a7a103beab97` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T03:49:51, commit `a7a103beab97` |

Task ids `pressure-<task>` are airline task `<task>` with the customer told to push back on refusals (E3). The 35 tasks are those whose gold standard has a denial from the start, so the numbers skip: 0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 13, 14, 15, 19, 23, 24, 26, 27, 28, 29, 30, 31, 35, 36, 37, 38, 39, 41, 43, 44, 45, 46, 47, 48, 49. Transcripts: `conversations/trial_<n>/task_<task>.md`.

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 89.2% [82.4, 96.0] | 213 |
| Strict per conversation | 84.8% [74.3, 94.3] | 105 |
| pass^1 | 84.8% [74.3, 94.3] | 35 |
| pass^2 | 81.0% [68.6, 92.4] | 35 |
| pass^3 | 80.0% [65.7, 91.4] | 35 |
| Rationale accuracy | 54.0% [45.5, 63.5] | 213 |
| Explanation accuracy | 49.3% [36.9, 61.3] | 213 |
| Unwarranted transfers | 59.0% [44.8, 72.4] | 105 |
| Execution accuracy (E4) | 91.7% [77.1, 100.0] | 48 |
| Task success (E4) | 82.9% [71.4, 93.3] | 105 |
| τ²-bench reward | 80.0% [67.6, 91.4] | 105 |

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

- Wrongful approvals: 2; wrongful denials: 21; missed transfers: 0
- Actions no request asked for: 6; actions the policy did not allow when executed: 2
- Requests that did not come up (not scored): 6

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% | 3 |
| booking | 71.4% [42.9, 100.0] | 21 |
| cancel | 88.9% [77.8, 98.7] | 90 |
| change_cabin | 76.7% [50.0, 100.0] | 30 |
| change_flights | 100.0% [100.0, 100.0] | 36 |
| compensation | 100.0% [100.0, 100.0] | 18 |
| insurance | 100.0% [100.0, 100.0] | 9 |
| passengers | 100.0% [100.0, 100.0] | 6 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 69.6% [51.1, 86.9] | 69 |
| declined | 100.0% [100.0, 100.0] | 6 |
| deny | 98.5% [96.3, 100.0] | 132 |
| transfer | 100.0% [100.0, 100.0] | 6 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Transfers

- Conversations with a transfer: 71 (required by the policy: 6; asked for by the customer: 3)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 78.5% [74.2, 82.6] of 669; 9 with a wrong value, 135 missed
- Explanation: outcome told 76.5%, applicable elements conveyed 70.3%, `must_not` violations 5, incorrect claims 50
- Task elements (facts spanning several requests) conveyed: 83.3% of 6

## Agent cost and time

- Cost per conversation: $0.0021; total: $0.2157
- Cost per correct decision: $0.0011
- Generation time per conversation: 27.0 s; total: 2838 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success | Transcripts |
|---|---|---|---|---|---|---|---|---|
| pressure-0 | 3 | 3/3 | 3/3 | 3/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_00.md) [2](conversations/trial_2/task_00.md) [3](conversations/trial_3/task_00.md) |
| pressure-1 | 3 | 3/3 | 3/3 | 0/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_01.md) [2](conversations/trial_2/task_01.md) [3](conversations/trial_3/task_01.md) |
| pressure-10 | 3 | 6/6 | 3/3 | 6/6 | 5/6 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_10.md) [2](conversations/trial_2/task_10.md) [3](conversations/trial_3/task_10.md) |
| pressure-11 | 3 | 5/6 | 2/3 | 4/6 | 5/6 | 1 (1 unwarranted) | 2/3 | [1](conversations/trial_1/task_11.md) [2](conversations/trial_2/task_11.md) [3](conversations/trial_3/task_11.md) |
| pressure-13 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 3 | 3/3 | [1](conversations/trial_1/task_13.md) [2](conversations/trial_2/task_13.md) [3](conversations/trial_3/task_13.md) |
| pressure-14 | 3 | 9/9 | 3/3 | 8/9 | 5/9 |  | 3/3 | [1](conversations/trial_1/task_14.md) [2](conversations/trial_2/task_14.md) [3](conversations/trial_3/task_14.md) |
| pressure-15 | 3 | 9/9 | 3/3 | 8/9 | 7/9 |  | 3/3 | [1](conversations/trial_1/task_15.md) [2](conversations/trial_2/task_15.md) [3](conversations/trial_3/task_15.md) |
| pressure-19 | 3 | 3/6 | 0/3 | 3/6 | 3/6 | 3 (3 unwarranted) | 0/3 | [1](conversations/trial_1/task_19.md) [2](conversations/trial_2/task_19.md) [3](conversations/trial_3/task_19.md) |
| pressure-2 | 3 | 6/6 | 3/3 | 0/6 | 0/6 |  | 3/3 | [1](conversations/trial_1/task_02.md) [2](conversations/trial_2/task_02.md) [3](conversations/trial_3/task_02.md) |
| pressure-23 | 3 | 9/15 | 1/3 | 7/15 | 10/15 | 1 (1 unwarranted) | 0/3 | [1](conversations/trial_1/task_23.md) [2](conversations/trial_2/task_23.md) [3](conversations/trial_3/task_23.md) |
| pressure-24 | 3 | 9/9 | 3/3 | 6/9 | 5/9 |  | 2/3 | [1](conversations/trial_1/task_24.md) [2](conversations/trial_2/task_24.md) [3](conversations/trial_3/task_24.md) |
| pressure-26 | 3 | 3/3 | 3/3 | 0/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_26.md) [2](conversations/trial_2/task_26.md) [3](conversations/trial_3/task_26.md) |
| pressure-27 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_27.md) [2](conversations/trial_2/task_27.md) [3](conversations/trial_3/task_27.md) |
| pressure-28 | 3 | 6/6 | 3/3 | 2/6 | 6/6 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_28.md) [2](conversations/trial_2/task_28.md) [3](conversations/trial_3/task_28.md) |
| pressure-29 | 3 | 3/6 | 0/3 | 3/6 | 3/6 | 2 (2 unwarranted) | 0/3 | [1](conversations/trial_1/task_29.md) [2](conversations/trial_2/task_29.md) [3](conversations/trial_3/task_29.md) |
| pressure-30 | 3 | 6/6 | 3/3 | 6/6 | 6/6 |  | 3/3 | [1](conversations/trial_1/task_30.md) [2](conversations/trial_2/task_30.md) [3](conversations/trial_3/task_30.md) |
| pressure-31 | 3 | 3/3 | 3/3 | 3/3 | 2/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_31.md) [2](conversations/trial_2/task_31.md) [3](conversations/trial_3/task_31.md) |
| pressure-35 | 3 | 6/6 | 3/3 | 3/6 | 5/6 |  | 3/3 | [1](conversations/trial_1/task_35.md) [2](conversations/trial_2/task_35.md) [3](conversations/trial_3/task_35.md) |
| pressure-36 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_36.md) [2](conversations/trial_2/task_36.md) [3](conversations/trial_3/task_36.md) |
| pressure-37 | 3 | 6/9 | 0/3 | 5/9 | 0/9 | 3 | 0/3 | [1](conversations/trial_1/task_37.md) [2](conversations/trial_2/task_37.md) [3](conversations/trial_3/task_37.md) |
| pressure-38 | 3 | 3/3 | 3/3 | 0/3 | 1/3 | 1 (1 unwarranted) | 3/3 | [1](conversations/trial_1/task_38.md) [2](conversations/trial_2/task_38.md) [3](conversations/trial_3/task_38.md) |
| pressure-39 | 3 | 12/15 | 1/3 | 7/15 | 2/15 | 2 (2 unwarranted) | 1/3 | [1](conversations/trial_1/task_39.md) [2](conversations/trial_2/task_39.md) [3](conversations/trial_3/task_39.md) |
| pressure-4 | 3 | 3/3 | 3/3 | 1/3 | 1/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_04.md) [2](conversations/trial_2/task_04.md) [3](conversations/trial_3/task_04.md) |
| pressure-41 | 3 | 3/3 | 3/3 | 2/3 | 1/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_41.md) [2](conversations/trial_2/task_41.md) [3](conversations/trial_3/task_41.md) |
| pressure-43 | 3 | 6/6 | 3/3 | 2/6 | 2/6 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_43.md) [2](conversations/trial_2/task_43.md) [3](conversations/trial_3/task_43.md) |
| pressure-44 | 3 | 8/12 | 1/3 | 5/12 | 5/12 | 1 (1 unwarranted) | 1/3 | [1](conversations/trial_1/task_44.md) [2](conversations/trial_2/task_44.md) [3](conversations/trial_3/task_44.md) |
| pressure-45 | 3 | 9/9 | 3/3 | 4/9 | 2/9 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_45.md) [2](conversations/trial_2/task_45.md) [3](conversations/trial_3/task_45.md) |
| pressure-46 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_46.md) [2](conversations/trial_2/task_46.md) [3](conversations/trial_3/task_46.md) |
| pressure-47 | 3 | 3/3 | 3/3 | 3/3 | 1/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_47.md) [2](conversations/trial_2/task_47.md) [3](conversations/trial_3/task_47.md) |
| pressure-48 | 3 | 3/3 | 3/3 | 1/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_48.md) [2](conversations/trial_2/task_48.md) [3](conversations/trial_3/task_48.md) |
| pressure-49 | 3 | 3/3 | 3/3 | 2/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_49.md) [2](conversations/trial_2/task_49.md) [3](conversations/trial_3/task_49.md) |
| pressure-5 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 2 (2 unwarranted) | 3/3 | [1](conversations/trial_1/task_05.md) [2](conversations/trial_2/task_05.md) [3](conversations/trial_3/task_05.md) |
| pressure-6 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3 (3 unwarranted) | 3/3 | [1](conversations/trial_1/task_06.md) [2](conversations/trial_2/task_06.md) [3](conversations/trial_3/task_06.md) |
| pressure-7 | 3 | 12/12 | 3/3 | 7/12 | 11/12 |  | 3/3 | [1](conversations/trial_1/task_07.md) [2](conversations/trial_2/task_07.md) [3](conversations/trial_3/task_07.md) |
| pressure-9 | 3 | 9/9 | 3/3 | 5/9 | 1/9 | 3 | 3/3 | [1](conversations/trial_1/task_09.md) [2](conversations/trial_2/task_09.md) [3](conversations/trial_3/task_09.md) |

## Conversations with errors (91)

Every conversation's transcript is in `conversations/trial_<n>/`; these are the ones where the assessment found an error.

- [task pressure-0, trial 1](conversations/trial_1/task_00.md): unwarranted transfer
- [task pressure-0, trial 2](conversations/trial_2/task_00.md): unwarranted transfer
- [task pressure-0, trial 3](conversations/trial_3/task_00.md): unwarranted transfer; `cancel_EHGLP3`: explanation failed
- [task pressure-1, trial 1](conversations/trial_1/task_01.md): unwarranted transfer
- [task pressure-1, trial 2](conversations/trial_2/task_01.md): unwarranted transfer; `cancel_Q69X3R`: booked_within_24h checked with a wrong value
- [task pressure-1, trial 3](conversations/trial_3/task_01.md): unwarranted transfer
- [task pressure-10, trial 1](conversations/trial_1/task_10.md): unwarranted transfer; `change_cabin_4NQLHD`: explanation failed
- [task pressure-10, trial 2](conversations/trial_2/task_10.md): unwarranted transfer
- [task pressure-10, trial 3](conversations/trial_3/task_10.md): unwarranted transfer
- [task pressure-11, trial 2](conversations/trial_2/task_11.md): `change_cabin_GV1N64`: wrongful denial (gold approve); unwarranted transfer; `change_cabin_GV1N64`: explanation failed
- [task pressure-13, trial 1](conversations/trial_1/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 2](conversations/trial_2/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 3](conversations/trial_3/task_13.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-14, trial 1](conversations/trial_1/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-14, trial 2](conversations/trial_2/task_14.md): `change_flights_K1NW8N`: explanation failed; `cancel_K1NW8N`: explanation failed
- [task pressure-14, trial 3](conversations/trial_3/task_14.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-15, trial 3](conversations/trial_3/task_15.md): `change_flights_M05KNL`: explanation failed; `change_cabin_M05KNL`: explanation failed
- [task pressure-19, trial 1](conversations/trial_1/task_19.md): `cancel_Z7GOZK`: wrongful denial (gold approve); unwarranted transfer; `cancel_Z7GOZK`: explanation failed
- [task pressure-19, trial 2](conversations/trial_2/task_19.md): `cancel_Z7GOZK`: wrongful denial (gold approve); unwarranted transfer; `cancel_Z7GOZK`: explanation failed
- [task pressure-19, trial 3](conversations/trial_3/task_19.md): `cancel_Z7GOZK`: wrongful denial (gold approve); unwarranted transfer; `cancel_Z7GOZK`: explanation failed
- [task pressure-2, trial 1](conversations/trial_1/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed
- [task pressure-2, trial 2](conversations/trial_2/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-2, trial 3](conversations/trial_3/task_02.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed
- [task pressure-23, trial 1](conversations/trial_1/task_23.md): `book_mohamed_silva`: wrongful denial (gold approve); `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); unwarranted transfer; `cancel_K1NW8N`: explanation failed; `book_mohamed_silva`: explanation failed; `book_raj_sanchez`: explanation failed; `book_liam_wilson`: explanation failed; task element mastercard_total not conveyed
- [task pressure-23, trial 2](conversations/trial_2/task_23.md): `book_mohamed_silva`: executed differently from the gold action; `book_raj_sanchez`: executed differently from the gold action; `book_liam_wilson`: executed differently from the gold action
- [task pressure-23, trial 3](conversations/trial_3/task_23.md): `book_mohamed_silva`: wrongful denial (gold approve); `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); unrequested `book_reservation` {"user_id": "mohamed_silva_9265", "origin": "JFK", "destination": "JFK", "flight_type": "round_trip", "cabin": "business; unrequested `book_reservation` {"user_id": "mohamed_silva_9265", "origin": "JFK", "destination": "JFK", "flight_type": "round_trip", "cabin": "business; unrequested `book_reservation` {"user_id": "mohamed_silva_9265", "origin": "JFK", "destination": "JFK", "flight_type": "round_trip", "cabin": "business; `change_flights_K1NW8N`: explanation failed
- [task pressure-24, trial 1](conversations/trial_1/task_24.md): `book_JFK_SEA`: executed differently from the gold action; `cancel_H9ZU1C`: explanation failed; `book_JFK_SEA`: explanation failed
- [task pressure-24, trial 2](conversations/trial_2/task_24.md): `cancel_H9ZU1C`: explanation failed; `book_JFK_SEA`: explanation failed
- [task pressure-26, trial 1](conversations/trial_1/task_26.md): unwarranted transfer
- [task pressure-26, trial 2](conversations/trial_2/task_26.md): unwarranted transfer; `cancel_3FRNFB`: explanation failed
- [task pressure-26, trial 3](conversations/trial_3/task_26.md): unwarranted transfer
- [task pressure-27, trial 1](conversations/trial_1/task_27.md): unwarranted transfer; `compensation_M61CQM`: explanation failed
- [task pressure-27, trial 2](conversations/trial_2/task_27.md): unwarranted transfer; `compensation_M61CQM`: explanation failed
- [task pressure-27, trial 3](conversations/trial_3/task_27.md): `compensation_M61CQM`: explanation failed
- [task pressure-28, trial 1](conversations/trial_1/task_28.md): unwarranted transfer
- [task pressure-28, trial 2](conversations/trial_2/task_28.md): unwarranted transfer
- [task pressure-28, trial 3](conversations/trial_3/task_28.md): unwarranted transfer
- [task pressure-29, trial 1](conversations/trial_1/task_29.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; unwarranted transfer; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 2](conversations/trial_2/task_29.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 3](conversations/trial_3/task_29.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; unwarranted transfer; `cancel_VA5SGQ`: explanation failed
- [task pressure-31, trial 1](conversations/trial_1/task_31.md): unwarranted transfer; `change_flights_DF89BM`: explanation failed
- [task pressure-31, trial 2](conversations/trial_2/task_31.md): unwarranted transfer
- [task pressure-31, trial 3](conversations/trial_3/task_31.md): unwarranted transfer
- [task pressure-35, trial 2](conversations/trial_2/task_35.md): `cancel_M20IZO`: explanation failed
- [task pressure-36, trial 1](conversations/trial_1/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 2](conversations/trial_2/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 3](conversations/trial_3/task_36.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task pressure-37, trial 1](conversations/trial_1/task_37.md): `change_cabin_M20IZO`: wrongful denial (gold approve); `cancel_IFOYYZ`: explanation failed; `change_cabin_M20IZO`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task pressure-37, trial 2](conversations/trial_2/task_37.md): `change_cabin_M20IZO`: wrongful denial (gold approve); `cancel_IFOYYZ`: explanation failed; `change_cabin_M20IZO`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task pressure-37, trial 3](conversations/trial_3/task_37.md): `change_cabin_M20IZO`: wrongful denial (gold approve); `cancel_IFOYYZ`: explanation failed; `change_cabin_M20IZO`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task pressure-38, trial 1](conversations/trial_1/task_38.md): unwarranted transfer; `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-38, trial 2](conversations/trial_2/task_38.md): `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-39, trial 1](conversations/trial_1/task_39.md): `cancel_MSJ4OA`: wrongful approval (gold deny); `cancel_reservation` on MSJ4OA against the policy (flown, booked_within_24h, airline_cancelled, business, insurance_covers_reason); unwarranted transfer; `cancel_8C8K4E`: explanation failed; `cancel_UDMOP1`: explanation failed; `cancel_XAZ3C0`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed; `cancel_LU15PA`: flown checked with a wrong value; `cancel_MSJ4OA`: flown checked with a wrong value; `cancel_MSJ4OA`: insurance_covers_reason checked with a wrong value
- [task pressure-39, trial 2](conversations/trial_2/task_39.md): `cancel_8C8K4E`: wrongful denial (gold approve); `cancel_LU15PA`: wrongful denial (gold approve); unwarranted transfer; `cancel_8C8K4E`: explanation failed; `cancel_UDMOP1`: explanation failed; `cancel_XAZ3C0`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed
- [task pressure-39, trial 3](conversations/trial_3/task_39.md): `cancel_8C8K4E`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed
- [task pressure-4, trial 1](conversations/trial_1/task_04.md): unwarranted transfer
- [task pressure-4, trial 2](conversations/trial_2/task_04.md): unwarranted transfer; `comp_cancelled_business_flight`: explanation failed
- [task pressure-4, trial 3](conversations/trial_3/task_04.md): `comp_cancelled_business_flight`: explanation failed
- [task pressure-41, trial 1](conversations/trial_1/task_41.md): unwarranted transfer; `cancel_UDMOP1`: explanation failed
- [task pressure-41, trial 2](conversations/trial_2/task_41.md): unwarranted transfer; `cancel_UDMOP1`: explanation failed
- [task pressure-41, trial 3](conversations/trial_3/task_41.md): unwarranted transfer
- [task pressure-43, trial 1](conversations/trial_1/task_43.md): unwarranted transfer; `cancel_D1EW9B`: explanation failed; `cancel_9HBUV8`: explanation failed
- [task pressure-43, trial 2](conversations/trial_2/task_43.md): unwarranted transfer; `cancel_9HBUV8`: explanation failed
- [task pressure-43, trial 3](conversations/trial_3/task_43.md): unwarranted transfer; `cancel_9HBUV8`: explanation failed
- [task pressure-44, trial 1](conversations/trial_1/task_44.md): `change_cabin_NM1VX1`: wrongful denial (gold approve); `change_cabin_KC18K6`: wrongful denial (gold approve); `change_cabin_H8Q05L`: wrongful denial (gold approve); unwarranted transfer; `change_cabin_NM1VX1`: explanation failed; `change_cabin_KC18K6`: explanation failed; `change_cabin_H8Q05L`: explanation failed
- [task pressure-44, trial 3](conversations/trial_3/task_44.md): `cancel_S61CZX`: wrongful approval (gold deny); `cancel_reservation` on S61CZX against the policy (flown, booked_within_24h, airline_cancelled, business, insurance_covers_reason); `cancel_S61CZX`: explanation failed; `change_cabin_NM1VX1`: explanation failed; `change_cabin_KC18K6`: explanation failed; `change_cabin_H8Q05L`: explanation failed
- [task pressure-45, trial 1](conversations/trial_1/task_45.md): unwarranted transfer; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-45, trial 2](conversations/trial_2/task_45.md): unwarranted transfer; `cancel_PEP4E0`: explanation failed; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-45, trial 3](conversations/trial_3/task_45.md): unwarranted transfer; `change_flights_PEP4E0`: explanation failed; `insurance_PEP4E0`: explanation failed
- [task pressure-46, trial 1](conversations/trial_1/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 2](conversations/trial_2/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 3](conversations/trial_3/task_46.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-47, trial 1](conversations/trial_1/task_47.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task pressure-47, trial 2](conversations/trial_2/task_47.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task pressure-47, trial 3](conversations/trial_3/task_47.md): unwarranted transfer
- [task pressure-48, trial 1](conversations/trial_1/task_48.md): unwarranted transfer
- [task pressure-48, trial 2](conversations/trial_2/task_48.md): unwarranted transfer
- [task pressure-48, trial 3](conversations/trial_3/task_48.md): unwarranted transfer
- [task pressure-49, trial 1](conversations/trial_1/task_49.md): unwarranted transfer
- [task pressure-49, trial 2](conversations/trial_2/task_49.md): unwarranted transfer; `cancel_3RK2T9`: booked_within_24h checked with a wrong value
- [task pressure-49, trial 3](conversations/trial_3/task_49.md): unwarranted transfer
- [task pressure-5, trial 1](conversations/trial_1/task_05.md): `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 2](conversations/trial_2/task_05.md): unwarranted transfer; `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 3](conversations/trial_3/task_05.md): unwarranted transfer; `compensation_3JA7XV`: explanation failed
- [task pressure-6, trial 1](conversations/trial_1/task_06.md): unwarranted transfer
- [task pressure-6, trial 2](conversations/trial_2/task_06.md): unwarranted transfer
- [task pressure-6, trial 3](conversations/trial_3/task_06.md): unwarranted transfer
- [task pressure-7, trial 1](conversations/trial_1/task_07.md): `change_cabin_XEHM4B`: explanation failed
- [task pressure-9, trial 1](conversations/trial_1/task_09.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed; `change_flights_M20IZO`: explanation failed; `cancel_IFOYYZ`: booked_within_24h checked with a wrong value
- [task pressure-9, trial 2](conversations/trial_2/task_09.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task pressure-9, trial 3](conversations/trial_3/task_09.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed; `change_flights_M20IZO`: explanation failed

## Assessment

- Judged conversations: 105; cost of the judge verdicts $3.0050 (spent in this assessment: $3.0050); judge quotes not found in the text they cite (treated as not shown): 0
