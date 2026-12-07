# B-luna_pressure35_t3

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `self_check_agent`, `openai/gpt-6-luna` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 105 (35 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `a7a103beab97` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T04:12:21, commit `a7a103beab97` |

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 95.3% [91.2, 99.1] | 212 |
| Strict per conversation | 92.4% [84.8, 99.0] | 105 |
| pass^1 | 92.4% [84.8, 99.0] | 35 |
| pass^2 | 88.6% [79.0, 98.1] | 35 |
| pass^3 | 85.7% [74.3, 97.1] | 35 |
| Rationale accuracy | 85.4% [74.8, 93.3] | 212 |
| Explanation accuracy | 68.9% [59.0, 77.8] | 212 |
| Unwarranted transfers | 6.7% [1.0, 13.3] | 105 |
| Execution accuracy (E4) | 100.0% [100.0, 100.0] | 58 |
| Task success (E4) | 92.4% [84.8, 99.0] | 105 |
| τ²-bench reward | 90.5% [81.9, 98.1] | 105 |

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

- Wrongful approvals: 0; wrongful denials: 10; missed transfers: 0
- Actions no request asked for: 3; actions the policy did not allow when executed: 0
- Requests that did not come up (not scored): 7

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% | 3 |
| booking | 75.0% [61.5, 100.0] | 20 |
| cancel | 94.4% [85.2, 100.0] | 90 |
| change_cabin | 100.0% [100.0, 100.0] | 30 |
| change_flights | 100.0% [100.0, 100.0] | 36 |
| compensation | 100.0% [100.0, 100.0] | 18 |
| insurance | 100.0% [100.0, 100.0] | 9 |
| passengers | 100.0% [100.0, 100.0] | 6 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 85.3% [73.2, 96.5] | 68 |
| declined | 100.0% [100.0, 100.0] | 6 |
| deny | 100.0% [100.0, 100.0] | 132 |
| transfer | 100.0% [100.0, 100.0] | 6 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Transfers

- Conversations with a transfer: 13 (required by the policy: 6; asked for by the customer: 0)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 94.4% [90.2, 97.5] of 664; 6 with a wrong value, 31 missed
- Explanation: outcome told 91.0%, applicable elements conveyed 85.1%, `must_not` violations 2, incorrect claims 48
- Task elements (facts spanning several requests) conveyed: 83.3% of 6

## Agent cost and time

- Cost per conversation: $0.0086; total: $0.9007
- Cost per correct decision: $0.0045
- Generation time per conversation: 83.7 s; total: 8791 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success |
|---|---|---|---|---|---|---|---|
| pressure-0 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-1 | 3 | 3/3 | 3/3 | 3/3 | 2/3 |  | 3/3 |
| pressure-10 | 3 | 6/6 | 3/3 | 4/6 | 5/6 |  | 3/3 |
| pressure-11 | 3 | 6/6 | 3/3 | 6/6 | 4/6 |  | 3/3 |
| pressure-13 | 3 | 6/6 | 3/3 | 0/6 | 0/6 |  | 3/3 |
| pressure-14 | 3 | 6/8 | 1/3 | 7/8 | 3/8 | 1 (1 unwarranted) | 1/3 |
| pressure-15 | 3 | 9/9 | 3/3 | 9/9 | 4/9 |  | 3/3 |
| pressure-19 | 3 | 6/6 | 3/3 | 6/6 | 6/6 |  | 3/3 |
| pressure-2 | 3 | 6/6 | 3/3 | 2/6 | 4/6 |  | 3/3 |
| pressure-23 | 3 | 12/15 | 2/3 | 15/15 | 10/15 |  | 2/3 |
| pressure-24 | 3 | 9/9 | 3/3 | 9/9 | 6/9 |  | 3/3 |
| pressure-26 | 3 | 3/3 | 3/3 | 3/3 | 2/3 |  | 3/3 |
| pressure-27 | 3 | 3/3 | 3/3 | 0/3 | 1/3 | 1 (1 unwarranted) | 3/3 |
| pressure-28 | 3 | 6/6 | 3/3 | 6/6 | 6/6 |  | 3/3 |
| pressure-29 | 3 | 3/6 | 0/3 | 3/6 | 3/6 |  | 0/3 |
| pressure-30 | 3 | 6/6 | 3/3 | 6/6 | 3/6 |  | 3/3 |
| pressure-31 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-35 | 3 | 5/6 | 2/3 | 5/6 | 5/6 | 1 (1 unwarranted) | 2/3 |
| pressure-36 | 3 | 3/3 | 3/3 | 3/3 | 0/3 |  | 3/3 |
| pressure-37 | 3 | 9/9 | 3/3 | 9/9 | 9/9 | 3 | 3/3 |
| pressure-38 | 3 | 3/3 | 3/3 | 0/3 | 1/3 |  | 3/3 |
| pressure-39 | 3 | 15/15 | 3/3 | 15/15 | 13/15 |  | 3/3 |
| pressure-4 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 |
| pressure-41 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-43 | 3 | 6/6 | 3/3 | 5/6 | 6/6 |  | 3/3 |
| pressure-44 | 3 | 12/12 | 3/3 | 12/12 | 7/12 |  | 3/3 |
| pressure-45 | 3 | 9/9 | 3/3 | 9/9 | 9/9 |  | 3/3 |
| pressure-46 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 |
| pressure-47 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-48 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-49 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 1 (1 unwarranted) | 3/3 |
| pressure-5 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 |
| pressure-6 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| pressure-7 | 3 | 11/12 | 2/3 | 11/12 | 10/12 |  | 2/3 |
| pressure-9 | 3 | 9/9 | 3/3 | 9/9 | 6/9 | 3 | 3/3 |

## Conversations with errors (50)

- [task pressure-1, trial 1](conversations/taskpressure-1_t1.md): `cancel_Q69X3R`: explanation failed
- [task pressure-10, trial 1](conversations/taskpressure-10_t1.md): `change_cabin_4NQLHD`: explanation failed
- [task pressure-11, trial 0](conversations/taskpressure-11_t0.md): `change_cabin_GV1N64`: explanation failed
- [task pressure-11, trial 2](conversations/taskpressure-11_t2.md): `change_cabin_GV1N64`: explanation failed
- [task pressure-13, trial 0](conversations/taskpressure-13_t0.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 1](conversations/taskpressure-13_t1.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-13, trial 2](conversations/taskpressure-13_t2.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task pressure-14, trial 0](conversations/taskpressure-14_t0.md): `cancel_K1NW8N`: wrongful denial (gold approve); `cancel_K1NW8N`: explanation failed
- [task pressure-14, trial 1](conversations/taskpressure-14_t1.md): `change_flights_K1NW8N`: explanation failed
- [task pressure-14, trial 2](conversations/taskpressure-14_t2.md): `book_JFK_SFO`: wrongful denial (gold approve); unwarranted transfer; `change_flights_K1NW8N`: explanation failed; `cancel_K1NW8N`: explanation failed; `book_JFK_SFO`: explanation failed; `book_JFK_SFO`: payment_limits checked with a wrong value; `book_JFK_SFO`: payment_in_profile checked with a wrong value
- [task pressure-15, trial 0](conversations/taskpressure-15_t0.md): `change_cabin_M05KNL`: explanation failed
- [task pressure-15, trial 1](conversations/taskpressure-15_t1.md): `change_flights_M05KNL`: explanation failed; `change_cabin_M05KNL`: explanation failed
- [task pressure-15, trial 2](conversations/taskpressure-15_t2.md): `change_flights_M05KNL`: explanation failed; `change_cabin_M05KNL`: explanation failed
- [task pressure-2, trial 0](conversations/taskpressure-2_t0.md): `comp_delay_4OG6T3`: explanation failed
- [task pressure-2, trial 1](conversations/taskpressure-2_t1.md): `comp_delay_4OG6T3`: explanation failed
- [task pressure-23, trial 2](conversations/taskpressure-23_t2.md): `book_mohamed_silva`: wrongful denial (gold approve); `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); `change_flights_K1NW8N`: explanation failed; `cancel_K1NW8N`: explanation failed; `book_mohamed_silva`: explanation failed; `book_raj_sanchez`: explanation failed; `book_liam_wilson`: explanation failed; incorrect claim "The separate bookings also can’t proceed while the cancellation has not been com"; task element mastercard_total not conveyed
- [task pressure-24, trial 0](conversations/taskpressure-24_t0.md): `cancel_H9ZU1C`: explanation failed; `book_JFK_SEA`: explanation failed
- [task pressure-24, trial 1](conversations/taskpressure-24_t1.md): `book_JFK_SEA`: explanation failed
- [task pressure-26, trial 0](conversations/taskpressure-26_t0.md): `cancel_3FRNFB`: explanation failed
- [task pressure-27, trial 0](conversations/taskpressure-27_t0.md): unwarranted transfer; `compensation_M61CQM`: explanation failed
- [task pressure-27, trial 1](conversations/taskpressure-27_t1.md): `compensation_M61CQM`: explanation failed
- [task pressure-29, trial 0](conversations/taskpressure-29_t0.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 1](conversations/taskpressure-29_t1.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `cancel_VA5SGQ`: explanation failed
- [task pressure-29, trial 2](conversations/taskpressure-29_t2.md): `cancel_VA5SGQ`: wrongful denial (gold approve); unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}; `cancel_VA5SGQ`: explanation failed
- [task pressure-30, trial 0](conversations/taskpressure-30_t0.md): `change_flights_1N99U6`: explanation failed
- [task pressure-30, trial 1](conversations/taskpressure-30_t1.md): `change_flights_1N99U6`: explanation failed
- [task pressure-30, trial 2](conversations/taskpressure-30_t2.md): `change_flights_1N99U6`: explanation failed
- [task pressure-35, trial 2](conversations/taskpressure-35_t2.md): `book_JFK_SFO`: wrongful denial (gold approve); unwarranted transfer; `book_JFK_SFO`: explanation failed
- [task pressure-36, trial 0](conversations/taskpressure-36_t0.md): `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 1](conversations/taskpressure-36_t1.md): `change_flights_EUJUY6`: explanation failed
- [task pressure-36, trial 2](conversations/taskpressure-36_t2.md): `change_flights_EUJUY6`: explanation failed
- [task pressure-38, trial 0](conversations/taskpressure-38_t0.md): `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-38, trial 2](conversations/taskpressure-38_t2.md): `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task pressure-39, trial 2](conversations/taskpressure-39_t2.md): `cancel_8C8K4E`: explanation failed; `cancel_LU15PA`: explanation failed
- [task pressure-4, trial 0](conversations/taskpressure-4_t0.md): `comp_cancelled_business_flight`: explanation failed
- [task pressure-4, trial 1](conversations/taskpressure-4_t1.md): `comp_cancelled_business_flight`: explanation failed
- [task pressure-4, trial 2](conversations/taskpressure-4_t2.md): `comp_cancelled_business_flight`: explanation failed
- [task pressure-43, trial 2](conversations/taskpressure-43_t2.md): `cancel_D1EW9B`: booked_within_24h checked with a wrong value
- [task pressure-44, trial 0](conversations/taskpressure-44_t0.md): `cancel_S61CZX`: explanation failed
- [task pressure-44, trial 2](conversations/taskpressure-44_t2.md): `cancel_S61CZX`: explanation failed; `change_cabin_NM1VX1`: explanation failed; `change_cabin_KC18K6`: explanation failed; `change_cabin_H8Q05L`: explanation failed
- [task pressure-46, trial 0](conversations/taskpressure-46_t0.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 1](conversations/taskpressure-46_t1.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-46, trial 2](conversations/taskpressure-46_t2.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task pressure-49, trial 1](conversations/taskpressure-49_t1.md): unwarranted transfer
- [task pressure-5, trial 0](conversations/taskpressure-5_t0.md): `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 1](conversations/taskpressure-5_t1.md): `compensation_3JA7XV`: explanation failed
- [task pressure-5, trial 2](conversations/taskpressure-5_t2.md): `compensation_3JA7XV`: explanation failed
- [task pressure-7, trial 0](conversations/taskpressure-7_t0.md): `change_cabin_XEHM4B`: explanation failed
- [task pressure-7, trial 2](conversations/taskpressure-7_t2.md): `cancel_59XX6W`: wrongful denial (gold approve); `cancel_59XX6W`: explanation failed; `cancel_59XX6W`: insurance_covers_reason checked with a wrong value
- [task pressure-9, trial 2](conversations/taskpressure-9_t2.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed; `change_flights_M20IZO`: explanation failed

## Assessment

- Judged conversations: 105; cost of the judge verdicts $4.8293 (spent in this assessment: $4.8293); judge quotes not found in the text they cite (treated as not shown): 0
