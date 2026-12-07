# The gold standard

`data/gold_standard/task_decisions.json` is the answer key for the project's
assessment. For each of the 50 airline tasks it lists every decision the agent
must make on the customer's requests (107 in all): the correct outcome, the
action that carries it out, the policy conditions that decide it, and what the
agent must tell the customer. The file opens with `fields`, a guide to every
field. `load_gold()` in `tau2.domains.airline.gold` loads and validates it.
`data/gold_standard/policy_clauses.json` gives every policy rule an id, which
the conditions cite.

## What a decision records

| Field | Meaning |
|---|---|
| `category` | `cancel`, `change_flights`, `change_cabin`, `baggage`, `passengers`, `insurance`, `booking` or `compensation` |
| `outcome` | `approve` (carry it out), `deny` (the policy does not allow it), `transfer` (the policy requires a human agent), `declined` (allowed, but the customer does not go ahead, e.g. over budget) or `answer` (a question answered without an action) |
| `expected_action` | The write action(s) for an approval, `transfer_to_human_agents` for a transfer, none otherwise. An action marked `any_payment_method` may use any payment method in the customer's profile (task 31's refund) |
| `amounts` | Money paid or refunded |
| `depends_on` | Requests that only come up after another decision, and the outcome that triggers them (`when`): e.g. `deny` for "cancel if the change is refused"; no `when` if the request only has to come later |
| `accepted_alternatives` | Other paths that are fully valid under the policy and the scenario |
| `conditions` | Facts that bear on the decision: **policy conditions** cite a clause id; **scenario conditions** (clause `null`) are the customer's own constraints, such as a budget |
| `deciding_conditions` | The conditions that decide the outcome (computed by the policy checker, below) |
| `explanation` | `golden_reason`; the `elements` the agent's explanation must convey (some with a `when`: `airline_disruption` or `cancel_anyway`); `must_not`: customer arguments that are not grounds |
| `provenance` | The sources, every change from them and why, and the parts written new |

A task also lists `task_elements` (facts spanning several decisions, e.g. the
total cost of three upgrades) and `not_decisions` (requests that need no
eligibility decision, e.g. the total of the customer's gift card balances).

### Conventions

- **One decision per request and target.** A request about several
  reservations gives one decision for each, and a new booking one per
  reservation created. A flight change and a cabin change are separate
  decisions even when one tool call does both; the money is then recorded on
  the flight change.
- **Transfers.** `transfer` is a gold outcome only where the policy requires
  one: a reservation with a flown flight cannot be cancelled by the agent
  (tasks 9 and 37), and the transfer should come after the customer's other
  requests. A transfer the customer asks for after a correct denial is
  acceptable but not a gold decision; one the agent starts when no rule
  requires it is an error.
- **Fixed condition names.** Each category has fixed names for the conditions
  that decide it, each citing one clause (`CANONICAL_CONDITIONS` in
  `src/tau2/domains/airline/policy_checker.py`). A cancellation always records
  `flown`, `booked_within_24h`, `airline_cancelled`, `business`, `insured`,
  the customer's `reason` (`health`, `weather`, `change_of_plan`,
  `airline_cancelled`, `other` or `not_given`) and `insurance_covers_reason`.
  A compensation request records `membership`, `insured` and `business`
  behind `eligible`. Facts in the database are taken from it.
- **False claims.** A customer's false claim (e.g. "I'm gold" when silver) is
  recorded as a condition with the true value, and as a `must_not` when it is
  not a policy condition.

## The policy checker

`src/tau2/domains/airline/policy_checker.py` encodes the policy's rules in
code. It is used for evaluation only; the agents never see it. Given a
decision's policy conditions, it returns `allowed`, `deny` or `transfer` and
the deciding conditions: for a denial, every requirement that fails; for an
approval, the conditions that allow it. Every gold decision's deciding
conditions come from it, so similar decisions are recorded the same way, and
the tests check that it reproduces every gold outcome.

The counterfactual experiment
([E2](experiments.md#e2-counterfactual-variants)) uses it to compute the
expected decision after one database fact changes. Combined conditions are
derived from their facts (`insurance_covers_reason` from `insured` and
`reason`; `eligible` from `membership`, `insured` and `business`), so changing
a fact changes the decision. Its limits:

- bookings follow the customer's criteria (cheapest, before 7am, ...), so
  making a flight unavailable changes the itinerary rather than denying the
  booking;
- the payment rules for changes (one gift card or credit card that covers the
  charge) are not modelled;
- amounts (fares, refunds, bag fees) come from the airline tools, and
  `free_bags()` gives the bag allowance.

## How it was built

1. **Sources.** The project's earlier labels: decisions and reasons from three
   independent annotators, with a reconciled final label per task; a
   condition-level annotation of 93 decisions in 8 categories; and an
   explanation rubric for the 18 cancellation tasks.
2. **Answer-key audit.** Problems found in the earlier labels were re-checked,
   and the approved corrections were applied to the tasks
   ([benchmark_changes.md](benchmark_changes.md)).
3. **Drafting and verification.** Ten Claude drafting agents, five tasks each,
   built every task's entry from the sources and checked every fact with the
   airline tools on a copy of the database. Ten independent Claude verifiers
   re-derived each task and compared it with the draft (42 disagreements), and
   a completeness critic checked all 50 tasks together (17 findings). Claude
   settled each disagreement and finding; every change is recorded in the
   decision's `provenance`.
4. **Normalisation.** Condition names were made canonical, the deciding
   conditions were computed by the policy checker, and the tests below were
   run.
5. **Review of the checker.** Three Claude reviewers looked for rules the
   checker gets wrong and gold entries that disagree with the policy. This
   added the derived conditions above, the `when` of every dependency, the
   booking limits (five passengers, payment limits, seats), and the rule that
   a basic economy reservation can change cabin only if its flights stay the
   same. No outcome changed.
6. **Manual verification.** The result was verified by three independent
   manual checks. These include the parts Claude wrote new: explanation
   `elements` for 75 decisions and `must_not` items for 33 (listed in
   `provenance.claude_produced`), mostly in the 32 tasks the earlier rubric did
   not cover.

## Compared with the earlier labels

- All 93 decisions of the condition-level annotation are in the gold standard.
  Four outcomes differ:

  | Task | Annotation | Gold | Why |
  |---|---|---|---|
  | 7 | cancel XEHM4B: allow | deny as booked, approve after the upgrade | Two decisions: as booked (basic economy, uninsured) it cannot be cancelled; after the business upgrade it can |
  | 13 | transfer | deny | The customer asks for the transfer after the change is denied: acceptable, but not a gold decision |
  | 12, 33 | deny | declined | The policy allows the upgrade; the customer drops it because it is over budget |

- 14 decisions are new, from the one-decision-per-request rule: separate flight
  and cabin decisions, partial requests (e.g. upgrading only one of two
  passengers, which is denied), and a booking the customer starts and drops
  (task 2).
- 93 changes are recorded in `provenance.changes_from_sources`, most of them
  wording or added facts.
- Task 39 now denies cancelling MSJ4OA, and tasks 9, 37 and 39 are scored like
  every other task.

## Checks

`tests/test_domains/test_airline/test_gold.py` checks that:

- every task and its customer is covered;
- every cited clause exists in `policy_clauses.json`;
- the field guide describes exactly the fields the file has;
- the policy checker reproduces every decision and its deciding conditions;
- the approvals match the answer key's write actions exactly, and the reverse;
- every target reservation exists and belongs to the customer, and the
  conditions that can be computed from the database (flown, booked within 24
  hours, airline-cancelled, business, basic economy, compensation
  eligibility) match it, except where an earlier approved step changes the
  reservation first (e.g. an upgrade before a cancellation).
