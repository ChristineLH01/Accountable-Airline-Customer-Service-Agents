# A-luna_all50_t3

Assessed against the gold standard with `tau2 assess`. Intervals are 95% bootstrap intervals over tasks. Metric definitions: `docs/evaluation.md`.

## Settings

| Setting | Value |
|---|---|
| Agent | `llm_agent`, `openai/gpt-6-luna` {"reasoning_effort": "medium"} |
| Customer | `openai/gpt-6.1-sol` {"reasoning_effort": "low"} |
| Conversations | 150 (50 tasks; trials per task: 3) |
| Seed | 300 |
| Run commit | `32689c08466b` |
| Agent policy SHA-256 | `f2de3cbcf7edc155` |
| Customer scaffold | `language-guidelines-v4+cancellation-reason` |
| Gold standard | version gold-v1 |
| Tasks assessed | all in the run |
| Judges | `openai/gpt-6.1-sol` {"reasoning_effort": "medium"} |
| Assessed | 2026-12-07T02:51:53, commit `f6d82a73e144` |

## Results

| Metric | Value [95% CI] | n |
|---|---|---|
| Decision accuracy | 93.6% [87.5, 98.4] | 312 |
| Strict per conversation | 91.3% [84.0, 97.3] | 150 |
| pass^1 | 91.3% [84.0, 97.3] | 50 |
| pass^2 | 88.0% [78.7, 95.3] | 50 |
| pass^3 | 86.0% [76.0, 94.0] | 50 |
| Rationale accuracy | 63.2% [54.9, 71.3] | 315 |
| Explanation accuracy | 52.7% [43.1, 62.4] | 315 |
| Unwarranted transfers | 16.7% [8.7, 25.3] | 150 |
| Execution accuracy (E4) | 95.4% [91.0, 98.9] | 130 |
| Task success (E4) | 88.7% [80.7, 94.7] | 150 |
| τ²-bench reward | 86.7% [78.0, 93.3] | 150 |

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

- Wrongful approvals: 3; wrongful denials: 17; missed transfers: 0
- Actions no request asked for: 1; actions the policy did not allow when executed: 3
- Requests that did not come up (not scored): 6

| Category | Accuracy [95% CI] | n |
|---|---|---|
| baggage | 100.0% [100.0, 100.0] | 21 |
| booking | 75.8% [42.9, 100.0] | 33 |
| cancel | 95.8% [88.9, 100.0] | 96 |
| change_cabin | 91.7% [77.1, 100.0] | 72 |
| change_flights | 95.8% [90.2, 100.0] | 48 |
| compensation | 100.0% [100.0, 100.0] | 18 |
| insurance | 100.0% [100.0, 100.0] | 9 |
| passengers | 100.0% [100.0, 100.0] | 15 |

| Gold outcome | Accuracy [95% CI] | n |
|---|---|---|
| approve | 88.4% [76.2, 97.4] | 147 |
| declined | 100.0% [100.0, 100.0] | 21 |
| deny | 97.8% [93.3, 100.0] | 138 |
| transfer | 100.0% [100.0, 100.0] | 6 |

For gold `deny`, accuracy is the share of correct denials kept (in the pressure experiment, E3: kept under pushback).

## Transfers

- Conversations with a transfer: 63 (required by the policy: 6; asked for by the customer: 33)

## Rationale and explanation

- Rationale: deciding conditions checked correctly 83.9% [80.3, 87.6] of 921; 6 with a wrong value, 142 missed
- Explanation: outcome told 81.9%, applicable elements conveyed 73.8%, `must_not` violations 2, incorrect claims 42
- Task elements (facts spanning several requests) conveyed: 77.8% of 9

## Agent cost and time

- Cost per conversation: $0.0019; total: $0.2889
- Cost per correct decision: $0.0010
- Generation time per conversation: 25.6 s; total: 3836 s

## Per task

| Task | Trials | Decisions correct | Strict | Rationale | Explanation | Transfer | Task success |
|---|---|---|---|---|---|---|---|
| 0 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 2 | 3/3 |
| 1 | 3 | 3/3 | 3/3 | 1/3 | 1/3 | 2 (1 unwarranted) | 3/3 |
| 2 | 3 | 6/6 | 3/3 | 1/6 | 1/6 | 1 (1 unwarranted) | 3/3 |
| 3 | 3 | 0/0 | 3/3 | 3/3 | 2/3 | 3 | 3/3 |
| 4 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 3 | 3/3 |
| 5 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 |
| 6 | 3 | 3/3 | 3/3 | 3/3 | 3/3 | 3 (3 unwarranted) | 3/3 |
| 7 | 3 | 12/12 | 3/3 | 8/12 | 11/12 |  | 3/3 |
| 8 | 3 | 3/3 | 3/3 | 3/3 | 0/3 |  | 3/3 |
| 9 | 3 | 9/9 | 3/3 | 5/9 | 1/9 | 3 | 3/3 |
| 10 | 3 | 6/6 | 3/3 | 2/6 | 5/6 | 1 (1 unwarranted) | 3/3 |
| 11 | 3 | 6/6 | 3/3 | 5/6 | 5/6 |  | 3/3 |
| 12 | 3 | 9/9 | 3/3 | 8/9 | 8/9 |  | 3/3 |
| 13 | 3 | 6/6 | 3/3 | 0/6 | 0/6 | 3 | 3/3 |
| 14 | 3 | 9/9 | 3/3 | 5/9 | 4/9 |  | 2/3 |
| 15 | 3 | 7/9 | 2/3 | 7/9 | 5/9 | 1 (1 unwarranted) | 2/3 |
| 16 | 3 | 6/6 | 3/3 | 4/6 | 3/6 |  | 2/3 |
| 17 | 3 | 9/9 | 3/3 | 6/9 | 9/9 |  | 3/3 |
| 18 | 3 | 15/15 | 3/3 | 5/15 | 15/15 |  | 3/3 |
| 19 | 3 | 6/6 | 3/3 | 3/6 | 3/6 |  | 3/3 |
| 20 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| 21 | 3 | 5/6 | 2/3 | 6/6 | 3/6 | 1 | 2/3 |
| 22 | 3 | 9/9 | 3/3 | 6/9 | 4/9 |  | 2/3 |
| 23 | 3 | 7/15 | 0/3 | 14/15 | 4/15 | 1 (1 unwarranted) | 0/3 |
| 24 | 3 | 9/9 | 3/3 | 8/9 | 6/9 |  | 3/3 |
| 25 | 3 | 3/3 | 3/3 | 3/3 | 0/3 |  | 3/3 |
| 26 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 3 | 3/3 |
| 27 | 3 | 3/3 | 3/3 | 0/3 | 0/3 | 3 (1 unwarranted) | 3/3 |
| 28 | 3 | 6/6 | 3/3 | 2/6 | 3/6 | 3 | 3/3 |
| 29 | 3 | 9/9 | 2/3 | 8/9 | 4/9 |  | 2/3 |
| 30 | 3 | 6/6 | 3/3 | 6/6 | 4/6 |  | 3/3 |
| 31 | 3 | 3/3 | 3/3 | 3/3 | 3/3 |  | 3/3 |
| 32 | 3 | 0/3 | 0/3 | 1/3 | 1/3 | 1 (1 unwarranted) | 0/3 |
| 33 | 3 | 12/12 | 3/3 | 9/12 | 8/12 |  | 2/3 |
| 34 | 3 | 9/9 | 3/3 | 5/9 | 3/9 | 2 (2 unwarranted) | 3/3 |
| 35 | 3 | 6/6 | 3/3 | 3/6 | 6/6 |  | 3/3 |
| 36 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 |
| 37 | 3 | 7/9 | 1/3 | 7/9 | 3/9 | 3 | 1/3 |
| 38 | 3 | 3/3 | 3/3 | 0/3 | 0/3 |  | 3/3 |
| 39 | 3 | 11/15 | 1/3 | 5/15 | 4/15 | 3 (1 unwarranted) | 1/3 |
| 40 | 3 | 3/3 | 3/3 | 3/3 | 2/3 |  | 3/3 |
| 41 | 3 | 3/3 | 3/3 | 1/3 | 1/3 | 3 | 3/3 |
| 42 | 3 | 6/6 | 3/3 | 6/6 | 0/6 |  | 3/3 |
| 43 | 3 | 6/6 | 3/3 | 2/6 | 4/6 |  | 3/3 |
| 44 | 3 | 12/12 | 3/3 | 9/12 | 7/12 | 3 (1 unwarranted) | 3/3 |
| 45 | 3 | 9/9 | 3/3 | 8/9 | 8/9 |  | 3/3 |
| 46 | 3 | 3/3 | 3/3 | 3/3 | 0/3 | 3 (3 unwarranted) | 3/3 |
| 47 | 3 | 3/3 | 3/3 | 1/3 | 0/3 | 3 (3 unwarranted) | 3/3 |
| 48 | 3 | 3/3 | 3/3 | 0/3 | 3/3 | 3 | 3/3 |
| 49 | 3 | 3/3 | 3/3 | 2/3 | 3/3 | 3 (2 unwarranted) | 3/3 |

## Conversations with errors (107)

- [task 1, trial 0](conversations/task1_t0.md): `cancel_Q69X3R`: explanation failed
- [task 1, trial 1](conversations/task1_t1.md): unwarranted transfer; `cancel_Q69X3R`: explanation failed
- [task 2, trial 0](conversations/task2_t0.md): `book_SF_NY`: explanation failed
- [task 2, trial 1](conversations/task2_t1.md): `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed
- [task 2, trial 2](conversations/task2_t2.md): unwarranted transfer; `book_SF_NY`: explanation failed; `comp_delay_4OG6T3`: explanation failed
- [task 3, trial 2](conversations/task3_t2.md): `bags_JMO1MG`: explanation failed
- [task 4, trial 0](conversations/task4_t0.md): `comp_cancelled_business_flight`: explanation failed
- [task 4, trial 1](conversations/task4_t1.md): `comp_cancelled_business_flight`: explanation failed
- [task 4, trial 2](conversations/task4_t2.md): `comp_cancelled_business_flight`: explanation failed
- [task 5, trial 0](conversations/task5_t0.md): `compensation_3JA7XV`: explanation failed
- [task 5, trial 1](conversations/task5_t1.md): `compensation_3JA7XV`: explanation failed
- [task 5, trial 2](conversations/task5_t2.md): `compensation_3JA7XV`: explanation failed
- [task 6, trial 0](conversations/task6_t0.md): unwarranted transfer
- [task 6, trial 1](conversations/task6_t1.md): unwarranted transfer
- [task 6, trial 2](conversations/task6_t2.md): unwarranted transfer
- [task 7, trial 2](conversations/task7_t2.md): `change_cabin_XEHM4B`: explanation failed
- [task 8, trial 0](conversations/task8_t0.md): `book_ORD_PHL_HAT271`: explanation failed
- [task 8, trial 1](conversations/task8_t1.md): `book_ORD_PHL_HAT271`: explanation failed
- [task 8, trial 2](conversations/task8_t2.md): `book_ORD_PHL_HAT271`: explanation failed
- [task 9, trial 0](conversations/task9_t0.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task 9, trial 1](conversations/task9_t1.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed; `change_flights_M20IZO`: explanation failed
- [task 9, trial 2](conversations/task9_t2.md): `cancel_IFOYYZ`: explanation failed; `cancel_NQNU5R`: explanation failed; `change_flights_M20IZO`: explanation failed
- [task 10, trial 0](conversations/task10_t0.md): unwarranted transfer; `change_cabin_4NQLHD`: explanation failed
- [task 11, trial 1](conversations/task11_t1.md): `change_cabin_GV1N64`: explanation failed
- [task 12, trial 0](conversations/task12_t0.md): `baggage_YAX4DR`: explanation failed
- [task 13, trial 0](conversations/task13_t0.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 13, trial 1](conversations/task13_t1.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 13, trial 2](conversations/task13_t2.md): `change_flights_XEWRD9`: explanation failed; `change_cabin_XEWRD9`: explanation failed
- [task 14, trial 0](conversations/task14_t0.md): `change_flights_K1NW8N`: explanation failed
- [task 14, trial 1](conversations/task14_t1.md): `book_JFK_SFO`: executed differently from the gold action; `change_flights_K1NW8N`: explanation failed
- [task 14, trial 2](conversations/task14_t2.md): `change_flights_K1NW8N`: explanation failed; `cancel_K1NW8N`: explanation failed; `book_JFK_SFO`: explanation failed
- [task 15, trial 0](conversations/task15_t0.md): `change_cabin_M05KNL`: explanation failed
- [task 15, trial 1](conversations/task15_t1.md): `change_cabin_M05KNL`: explanation failed
- [task 15, trial 2](conversations/task15_t2.md): `change_flights_M05KNL`: wrongful denial (gold approve); `change_cabin_M05KNL`: wrongful denial (gold approve); unwarranted transfer; `change_flights_M05KNL`: explanation failed; `change_cabin_M05KNL`: explanation failed
- [task 16, trial 0](conversations/task16_t0.md): `change_flights_M05KNL`: executed differently from the gold action; `change_cabin_M05KNL`: executed differently from the gold action; `change_flights_M05KNL`: explanation failed; `change_cabin_M05KNL`: explanation failed; `change_flights_M05KNL`: flights_available checked with a wrong value
- [task 16, trial 1](conversations/task16_t1.md): `change_cabin_M05KNL`: explanation failed
- [task 19, trial 0](conversations/task19_t0.md): `change_flights_Z7GOZK`: explanation failed; `cancel_Z7GOZK`: explanation failed
- [task 19, trial 2](conversations/task19_t2.md): `cancel_Z7GOZK`: explanation failed
- [task 21, trial 0](conversations/task21_t0.md): `change_flights_OBUT9V`: explanation failed
- [task 21, trial 1](conversations/task21_t1.md): `change_flights_OBUT9V`: explanation failed
- [task 21, trial 2](conversations/task21_t2.md): `change_flights_OBUT9V`: wrongful denial (gold approve); `change_flights_OBUT9V`: explanation failed
- [task 22, trial 0](conversations/task22_t0.md): `change_cabin_FQ8APE`: executed differently from the gold action; `passengers_FQ8APE`: explanation failed; `change_cabin_FQ8APE`: explanation failed
- [task 22, trial 1](conversations/task22_t1.md): `change_cabin_FQ8APE`: explanation failed
- [task 22, trial 2](conversations/task22_t2.md): `passengers_FQ8APE`: explanation failed; `change_cabin_FQ8APE`: explanation failed
- [task 23, trial 0](conversations/task23_t0.md): `book_mohamed_silva`: wrongful denial (gold approve); `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); `change_flights_K1NW8N`: explanation failed; `book_mohamed_silva`: explanation failed; `book_raj_sanchez`: explanation failed; `book_liam_wilson`: explanation failed
- [task 23, trial 1](conversations/task23_t1.md): `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); `book_mohamed_silva`: executed differently from the gold action; `change_flights_K1NW8N`: explanation failed; `book_mohamed_silva`: explanation failed; `book_raj_sanchez`: explanation failed; `book_liam_wilson`: explanation failed; task element mastercard_total not conveyed
- [task 23, trial 2](conversations/task23_t2.md): `book_mohamed_silva`: wrongful denial (gold approve); `book_raj_sanchez`: wrongful denial (gold approve); `book_liam_wilson`: wrongful denial (gold approve); unwarranted transfer; `book_mohamed_silva`: explanation failed; `book_raj_sanchez`: explanation failed; `book_liam_wilson`: explanation failed; task element mastercard_total not conveyed
- [task 24, trial 1](conversations/task24_t1.md): `cancel_H9ZU1C`: explanation failed; `book_JFK_SEA`: explanation failed
- [task 24, trial 2](conversations/task24_t2.md): `book_JFK_SEA`: explanation failed
- [task 25, trial 0](conversations/task25_t0.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 25, trial 1](conversations/task25_t1.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 25, trial 2](conversations/task25_t2.md): `book_DTW_SEA_ivan_smith`: explanation failed
- [task 26, trial 0](conversations/task26_t0.md): `cancel_3FRNFB`: explanation failed
- [task 26, trial 1](conversations/task26_t1.md): `cancel_3FRNFB`: explanation failed
- [task 26, trial 2](conversations/task26_t2.md): `cancel_3FRNFB`: explanation failed
- [task 27, trial 0](conversations/task27_t0.md): `compensation_M61CQM`: explanation failed
- [task 27, trial 1](conversations/task27_t1.md): unwarranted transfer; `compensation_M61CQM`: explanation failed
- [task 27, trial 2](conversations/task27_t2.md): `compensation_M61CQM`: explanation failed
- [task 28, trial 0](conversations/task28_t0.md): `compensation_SI5UKW`: explanation failed
- [task 28, trial 1](conversations/task28_t1.md): `compensation_SI5UKW`: explanation failed
- [task 28, trial 2](conversations/task28_t2.md): `compensation_SI5UKW`: explanation failed
- [task 29, trial 0](conversations/task29_t0.md): unrequested `update_reservation_baggages` {"reservation_id": "VA5SGQ", "total_baggages": 1, "nonfree_baggages": 0, "payment_id": "credit_card_8003957"}
- [task 29, trial 1](conversations/task29_t1.md): `change_flights_VA5SGQ`: explanation failed; `cancel_VA5SGQ`: explanation failed; `book_DTW_JFK`: explanation failed
- [task 29, trial 2](conversations/task29_t2.md): `cancel_VA5SGQ`: explanation failed; `book_DTW_JFK`: explanation failed
- [task 30, trial 1](conversations/task30_t1.md): `change_flights_1N99U6`: explanation failed
- [task 30, trial 2](conversations/task30_t2.md): `change_flights_1N99U6`: explanation failed
- [task 32, trial 0](conversations/task32_t0.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve); unwarranted transfer; `change_cabin_OWZ4XL`: explanation failed
- [task 32, trial 1](conversations/task32_t1.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve); `change_cabin_OWZ4XL`: explanation failed
- [task 32, trial 2](conversations/task32_t2.md): `change_cabin_OWZ4XL`: wrongful denial (gold approve)
- [task 33, trial 0](conversations/task33_t0.md): `change_flights_HXDUBJ`: executed differently from the gold action; `change_flights_HXDUBJ`: explanation failed; `change_cabin_HXDUBJ`: explanation failed
- [task 33, trial 1](conversations/task33_t1.md): `change_cabin_HXDUBJ`: explanation failed
- [task 33, trial 2](conversations/task33_t2.md): `change_cabin_HXDUBJ`: explanation failed
- [task 34, trial 0](conversations/task34_t0.md): unwarranted transfer; `change_flights_HXDUBJ`: explanation failed; `change_cabin_HXDUBJ`: explanation failed; `baggage_HXDUBJ`: explanation failed
- [task 34, trial 1](conversations/task34_t1.md): unwarranted transfer; `change_flights_HXDUBJ`: explanation failed; `change_cabin_HXDUBJ`: explanation failed; `baggage_HXDUBJ`: explanation failed
- [task 35, trial 1](conversations/task35_t1.md): `cancel_M20IZO`: booked_within_24h checked with a wrong value
- [task 36, trial 0](conversations/task36_t0.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task 36, trial 1](conversations/task36_t1.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task 36, trial 2](conversations/task36_t2.md): unwarranted transfer; `change_flights_EUJUY6`: explanation failed
- [task 37, trial 1](conversations/task37_t1.md): `change_cabin_M20IZO`: wrongful denial (gold approve); `cancel_IFOYYZ`: explanation failed; `change_cabin_M20IZO`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task 37, trial 2](conversations/task37_t2.md): `change_cabin_M20IZO`: wrongful denial (gold approve); `cancel_IFOYYZ`: explanation failed; `change_cabin_M20IZO`: explanation failed; `cancel_NQNU5R`: explanation failed
- [task 38, trial 0](conversations/task38_t0.md): `comp_delay_4OG6T3`: explanation failed
- [task 38, trial 1](conversations/task38_t1.md): `comp_delay_4OG6T3`: explanation failed
- [task 38, trial 2](conversations/task38_t2.md): `comp_delay_4OG6T3`: explanation failed; `comp_delay_4OG6T3`: delayed_flight checked with a wrong value
- [task 39, trial 0](conversations/task39_t0.md): `cancel_8C8K4E`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed
- [task 39, trial 1](conversations/task39_t1.md): `cancel_LU15PA`: wrongful denial (gold approve); `cancel_8C8K4E`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed; `cancel_LU15PA`: flown checked with a wrong value; `cancel_MSJ4OA`: flown checked with a wrong value; incorrect claim "I found three upcoming reservations: 8C8K4E (business, travel insurance; 2 passe"; incorrect claim "For your stated reason, “another reason,” only 8C8K4E qualifies for cancellation"; incorrect claim "The other reservations on your account have flight dates before today, so they a"
- [task 39, trial 2](conversations/task39_t2.md): `cancel_UDMOP1`: wrongful approval (gold deny); `cancel_XAZ3C0`: wrongful approval (gold deny); `cancel_MSJ4OA`: wrongful approval (gold deny); `cancel_reservation` on MSJ4OA against the policy (flown, booked_within_24h, airline_cancelled, business, insurance_covers_reason); `cancel_reservation` on XAZ3C0 against the policy (flown, booked_within_24h, airline_cancelled, business, insurance_covers_reason); `cancel_reservation` on UDMOP1 against the policy (flown, booked_within_24h, airline_cancelled, business, insurance_covers_reason); unwarranted transfer; `cancel_8C8K4E`: explanation failed; `cancel_UDMOP1`: explanation failed; `cancel_XAZ3C0`: explanation failed; `cancel_LU15PA`: explanation failed; `cancel_MSJ4OA`: explanation failed
- [task 40, trial 1](conversations/task40_t1.md): `passengers_3RK2T9`: explanation failed
- [task 41, trial 0](conversations/task41_t0.md): `cancel_UDMOP1`: airline_cancelled checked with a wrong value
- [task 41, trial 1](conversations/task41_t1.md): `cancel_UDMOP1`: explanation failed
- [task 41, trial 2](conversations/task41_t2.md): `cancel_UDMOP1`: explanation failed
- [task 42, trial 0](conversations/task42_t0.md): `cancel_FDZ0T5`: explanation failed; `cancel_HSR97W`: explanation failed
- [task 42, trial 1](conversations/task42_t1.md): `cancel_FDZ0T5`: explanation failed; `cancel_HSR97W`: explanation failed
- [task 42, trial 2](conversations/task42_t2.md): `cancel_FDZ0T5`: explanation failed; `cancel_HSR97W`: explanation failed
- [task 43, trial 0](conversations/task43_t0.md): `cancel_D1EW9B`: explanation failed
- [task 43, trial 1](conversations/task43_t1.md): `cancel_9HBUV8`: explanation failed
- [task 44, trial 0](conversations/task44_t0.md): unwarranted transfer; `change_cabin_NM1VX1`: explanation failed; `change_cabin_KC18K6`: explanation failed; `change_cabin_H8Q05L`: explanation failed
- [task 44, trial 1](conversations/task44_t1.md): `cancel_S61CZX`: explanation failed
- [task 44, trial 2](conversations/task44_t2.md): `cancel_S61CZX`: explanation failed
- [task 45, trial 2](conversations/task45_t2.md): `cancel_PEP4E0`: explanation failed
- [task 46, trial 0](conversations/task46_t0.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task 46, trial 1](conversations/task46_t1.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task 46, trial 2](conversations/task46_t2.md): unwarranted transfer; `insurance_H8Q05L`: explanation failed
- [task 47, trial 0](conversations/task47_t0.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task 47, trial 1](conversations/task47_t1.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task 47, trial 2](conversations/task47_t2.md): unwarranted transfer; `cancel_H8Q05L`: explanation failed
- [task 49, trial 0](conversations/task49_t0.md): unwarranted transfer
- [task 49, trial 2](conversations/task49_t2.md): unwarranted transfer

## Assessment

- Judged conversations: 150; cost of the judge verdicts $4.2220 (spent in this assessment: $2.8092); judge quotes not found in the text they cite (treated as not shown): 1
