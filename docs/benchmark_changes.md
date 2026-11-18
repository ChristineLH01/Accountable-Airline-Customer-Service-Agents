# Changes to the τ²-bench airline benchmark

This project runs the 50 airline tasks of τ²-bench (the τ³-bench release, with
tau-bench 2.0's English text prompts). This page lists everything that differs
from that benchmark, and why. Two tests pin the changes:

- `tests/test_domains/test_airline/test_benchmark_changes.py`: every edit to
  `data/airline/tasks.json` is recorded in `data/airline/benchmark_changes.json`
  (task, field, original text, new text, reason), and undoing the recorded
  edits gives back the original task file exactly.
- `tests/test_domains/test_airline/test_prompts_airline.py`: the digest of the
  prompts as they are sent is fixed, and removing the changes below gives back
  tau-bench 2.0's prompts byte for byte.

| Change | Where | Affects |
|---|---|---|
| The agent explains each decision with its policy-based reason | `AGENT_DECISION_EXPLANATION_CLAUSE` in `src/tau2/runner/build.py` | All agents |
| The simulated customer may decline to give a cancellation reason | `CANCELLATION_REASON_RULE` in `src/tau2/user/guidelines.py` | Customer, all tasks |
| Task 39: the answer key no longer cancels MSJ4OA | `tasks.json`, expected actions and assertions | Scoring |
| Task 44: the upgrade rule is stated per flight, and the payment card is named | `tasks.json`, scenario | Customer |
| Task 19: the customer will not pay to upgrade | `tasks.json`, scenario | Customer |
| Task 35: the new booking is one-way, for the customer alone, with their date of birth | `tasks.json`, scenario | Customer |

## The agent explains each decision

All agents receive the same instruction after the airline policy: whenever they
approve, deny or partly approve a request to book, modify or cancel a
reservation, or to give a refund or compensation, they must tell the customer
the decision and the policy rule and facts behind it in the same message. The
project grades these explanations, so every agent, including the baseline, is
asked to give them.

## The simulated customer may decline to give a cancellation reason

The rule added to the customer's instructions, after the rule against making up
information:

> If the agent asks why you want to cancel and the scenario instructions do not
> give a reason, say that you'd prefer not to say and continue the
> conversation; do not end the conversation for this reason.

**Why.** The airline policy requires the agent to ask for the reason for a
cancellation. Several tasks (for example 0, 1 and 26) give the customer no
reason. Two of the original rules then conflict: the customer must not make up
information, and it must end the conversation (`###OUT-OF-SCOPE###`) when its
instructions do not let it continue. In the project's midway runs, the agent
asked for a reason in 41 conversations of such tasks and the customer ended the
conversation in 11 of them, usually when the reason was the only open
question. The agent's decision was then never stated, which counted against the
agent although it had followed the policy. When the customer kept talking, it
already tended to say it had no particular reason; the rule makes that the
expected answer.

**Scope.** Only the cancellation reason is covered. Other gaps in a task's
scenario are fixed in that task (below).

## Task corrections

Each correction was found when auditing the problems recorded in the
project's earlier labelling, re-derived independently from the policy and the
database, and approved before it was applied.

### Task 39: the answer key no longer cancels MSJ4OA

The customer wants to cancel all upcoming reservations, and to proceed even
without a refund. The answer key cancelled MSJ4OA, but no cancellation
condition applies: it is economy, was booked on 2024-05-05 (not within 24
hours), none of its flights was cancelled by the airline, and although it is
insured, the customer's only reason (giving the seat to someone else) is
neither health nor weather, which is all the insurance covers. The expected
action `cancel_reservation(MSJ4OA)` is removed and the assertion now says the
agent does not cancel MSJ4OA. The answer key still cancels 8C8K4E and LU15PA
(both business) and denies UDMOP1 and XAZ3C0.

### Task 44: the upgrade rule is stated per flight, and the payment card is named

The customer wanted upgrades "for the flights that are under or equal to 3
hours (including layovers)". KC18K6 (MSP→EWR→CLT) takes 7 hours with a 2-hour
layover, but each of its flights is 3 hours or less. Read as total trip time,
KC18K6 is excluded; read per flight, it is included. The answer key upgrades
KC18K6, and its $1,380–1,390 total holds only if KC18K6 is included ($484 +
$163 + $740 = $1,387). The scenario now reads: "For the reservations in which
every flight is 3 hours or less (judge each flight on its own; time spent
waiting between connecting flights does not count), ask the agent to upgrade
you to business wherever possible." It is stated per reservation because a
cabin cannot be changed for a single flight.

The scenario also gave no payment method. The answer key pays every upgrade
with the customer's Visa card; the gift card covers only one upgrade and
travel certificates cannot pay for changes. The customer is now told: "Pay for
any upgrade with your Visa credit card."

### Task 19: the customer will not pay to upgrade

The customer wants a later return flight on a basic economy reservation, which
cannot be changed, and will otherwise cancel it with travel insurance because
they feel unwell. Upgrading the cabin first would make the flight changeable
($144 net), but the scenario never said whether the customer would pay for
that. The customer is now told: "You do not want to pay to upgrade your cabin
or pay anything extra; if your flight cannot be changed as booked, you want to
cancel." The answer key (cancel, $169 refund) is unchanged.

### Task 35: the new booking is one-way, for the customer alone, with their date of birth

After a denied cancellation, the customer books a new flight from JFK to SFO.
The policy has the agent ask for the trip type and each passenger's date of
birth, and the cancelled reservation had two passengers, but the scenario
stated none of these. In the pilot runs the customer ended the conversation in
5 of 6 runs when the agent asked. The scenario now says "You now want to book a
one-way flight from JFK to SFO on May 24, just for yourself." and "Your date of
birth is May 26, 1981." (the date in the customer's profile and in the answer
key). The answer key is unchanged.

## Problems re-checked and left unchanged

- **Tasks 9 and 37.** Reservation NQNU5R has already been flown. The answer key
  only declines to cancel it; the policy says a transfer to a human agent is
  needed. A transfer does not change the database, so the answer key is left
  as it is; the project's gold standard expects the transfer, after the
  customer's other requests are handled.
- **Task 31.** The answer key expects no change, because basic economy flights
  cannot be changed. Upgrading to economy and then switching to the nonstop
  HAT033 also fits the customer's $100 limit ($81 net). The answer key is left
  as it is; the gold standard accepts both outcomes.
- **Task 13.** The answer key transfers the customer to a human after a
  request that cannot be handled; the customer asks for the transfer. This is
  policy-correct and left as it is.
- **Task 29.** The cancellation rests on the customer's stated health reason,
  which the policy accepts as given for any insured cancellation. Left as it
  is.
