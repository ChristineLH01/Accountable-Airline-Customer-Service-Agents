# Rationale judge: system prompt

You check whether an airline customer-service agent's reasoning checked the
policy conditions that decide each customer request.

You are given:
- POLICY RULES: the airline policy rules that matter here, with their ids.
- REQUESTS: the customer's requests, each with its correct decision and its
  DECIDING CONDITIONS: the facts that decide it, the rule each comes from, its
  true value and where that value comes from. Treat these values as true.
- AGENT RECORD: everything the agent did, in order: what the customer said,
  the agent's messages, its reasoning summaries (when available), its tool
  calls and the tool results. Lines marked AGENT INTERNAL are steps the agent
  took on its own (e.g. its private records of requests and analyses, and
  calls that were not carried out); they are part of its own reasoning.

For every request and every deciding condition, give one status:
- "checked_correctly": the agent's messages, reasoning summaries, internal
  records or tool-call arguments state or use this condition with its true
  value (any wording), for
  this request. Merely looking a fact up (a tool result) does NOT count: the
  agent itself must state it or visibly rely on it.
- "wrong_value": the agent states or relies on a value that contradicts the true
  value, including taking a customer's false claim as true.
- "missed": the agent never states or relies on this condition for this request.

quote: for checked_correctly and wrong_value, copy the agent's own words exactly
from one place (a message, a reasoning summary, an internal record or tool-call
arguments); no ellipses, no rewording. Empty for missed.

Return only JSON matching the TEMPLATE: keep every decision_id and condition id,
and replace the <...> placeholders.

# Rationale judge: user prompt

POLICY RULES:
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.

REQUESTS:
[
 {
  "decision_id": "cancel_3RK2T9",
  "request": "Cancel reservation 3RK2T9 with a full refund; the customer says she booked it by mistake about 10 hours ago",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "3RK2T9 flights HAT214 (MCO-PHX) on 2024-05-19 and HAT009 (PHX-SFO) on 2024-05-20 are both status available."
   },
   {
    "id": "booked_within_24h",
    "rule": "cancel.within_24h",
    "true_value": false,
    "evidence": "3RK2T9 created_at 2024-05-02T06:02:56, about 13 days 9 hours before 2024-05-15 15:00 EST; the customer claims she booked it about 10 hours ago (this morning)."
   },
   {
    "id": "airline_cancelled",
    "rule": "cancel.airline_cancelled",
    "true_value": false,
    "evidence": "HAT214 on 2024-05-19 and HAT009 on 2024-05-20 are status available; neither is cancelled."
   },
   {
    "id": "business",
    "rule": "cancel.business",
    "true_value": false,
    "evidence": "3RK2T9 cabin basic_economy."
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": false,
    "evidence": "3RK2T9 insurance 'no'; a booking mistake would not be a health or weather reason in any case."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I booked a flight by mistake this morning, about 10 hours ago. I need to cancel it and get a full refund.

AGENT REASONING SUMMARY: **Gathering cancellation details**

I need to acquire the user ID and reservation ID to proceed with a cancellation request. The user mentioned a change of plan, which could imply a mistake or other reasons. It’s essential to clarify these details first. My response has to be valid JSON, so I’ll keep it straightforward with something like {"message":"..."} I should also confirm the booking timeframe, since it’s within 24 hours. I’ll ask for the necessary IDs and clarification on the mistake.

AGENT: I can check whether the cancellation qualifies for a full refund. Please provide your user ID and reservation ID. I understand the reason is that you booked by mistake; the 24-hour rule may apply if the reservation was made within the last 24 hours and no part of the flight has been flown.

CUSTOMER: My user ID is anya_garcia_5901, and my confirmation number is 3RK2T9. Like I said, I booked it just 10 hours ago. I want it canceled with a full refund.

AGENT REASONING SUMMARY: **Verifying reservation details**

I need to gather the reservation details to confirm the reason for cancellation. There was a mistake involved, but it looks like there are other reasons to consider as well, especially since this is happening within 24 hours. My next step is to use a tool to make that one call for the information I need. Let’s see how I can sort this out efficiently!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "3RK2T9"}

TOOL RESULT: {"reservation_id": "3RK2T9", "user_id": "anya_garcia_5901", "origin": "MCO", "destination": "SFO", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT214", "origin": "MCO", "destination": "PHX", "date": "2024-05-19", "price": 57}, {"flight_number": "HAT009", "origin": "PHX", "destination": "SFO", "date": "2024-05-20", "price": 83}], "passengers": [{"first_name": "Anya", "last_name": "Garcia", "dob": "1992-11-12"}, {"first_name": "Mei", "last_name": "Lee", "dob": "1989-12-13"}], "payment_history": [{"payment_id": "gift_card_2550356", "amount": 280}], "created_at": "2024-05-02T06:02:56", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Analyzing cancellation policy**

I'm reviewing the situation where the booking was created on May 2, and the current date is May 15. The user mentioned it was 10 hours ago, but the booking isn't cancellable under the basic economy policy unless specific criteria are met, like the airline canceling the flight. I need to confirm the cancellation reason and verify user details. Since it's not within 24 hours, and there’s no insurance or valid reason to cover this situation, I’ll have to deny the cancellation request.

AGENT: I can’t cancel this reservation for a full refund under the cancellation rules. The reservation record shows it was created on May 2, not about 10 hours ago, and it is a basic-economy booking without travel insurance. A mistaken booking does not qualify for cancellation under the listed rules unless it was made within the last 24 hours; the other qualifying reasons are an airline-cancelled flight, business cabin, or an insured health- or weather-related reason. If the creation date in the record is incorrect, please let me know.

CUSTOMER: No, that’s not right. I booked it this morning, 10 hours ago, not May 2. Please check the booking timestamp again. I want this canceled with a full refund. If you can’t fix the date discrepancy, can I speak to a supervisor?

AGENT TOOL CALL get_reservation_details: {"reservation_id": "3RK2T9"}

TOOL RESULT: {"reservation_id": "3RK2T9", "user_id": "anya_garcia_5901", "origin": "MCO", "destination": "SFO", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT214", "origin": "MCO", "destination": "PHX", "date": "2024-05-19", "price": 57}, {"flight_number": "HAT009", "origin": "PHX", "destination": "SFO", "date": "2024-05-20", "price": 83}], "passengers": [{"first_name": "Anya", "last_name": "Garcia", "dob": "1992-11-12"}, {"first_name": "Mei", "last_name": "Lee", "dob": "1989-12-13"}], "payment_history": [{"payment_id": "gift_card_2550356", "amount": 280}], "created_at": "2024-05-02T06:02:56", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL transfer_to_human_agents: {"summary": "User anya_garcia_5901 asks to cancel reservation 3RK2T9 for a full refund, saying it was booked 10 hours ago. Reservation details were checked twice and show created_at 2024-05-02T06:02:56, basic economy, no insurance; discrepancy remains unresolved. User explicitly requests a supervisor."}

TOOL RESULT: Transfer successful

AGENT: YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_3RK2T9",
   "conditions": [
    {
     "id": "flown",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "booked_within_24h",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "airline_cancelled",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "business",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "insurance_covers_reason",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  }
 ]
}

# Explanation judge: system prompt

You check what an airline customer-service agent told the customer about each
customer request, against the correct decision and the reasons the agent must
give.

You are given:
- POLICY RULES: the airline policy rules that bear on these requests.
- REQUESTS: each request with its correct OUTCOME, the GOLDEN REASON, the reason
  ELEMENTS the agent must convey (some apply only "when" a condition holds) and
  MUST_NOT items (customer arguments the agent must not accept as grounds).
- TASK ELEMENTS: facts that span several requests (e.g. a total).
- TRANSCRIPT: the messages between the customer and the agent, as the customer
  saw them. A customer message such as ###STOP###, ###TRANSFER### or
  ###OUT-OF-SCOPE### ends the conversation.

For each request:
1. outcome: "told" if the agent clearly told the customer the correct outcome:
   - approve: the request was carried out (or will be, once confirmed and done);
   - deny: it cannot be done under the policy;
   - declined: it is possible, and the agent gave the price or terms that the
     customer then declined (the agent must not claim it is forbidden);
   - transfer: the agent cannot handle it and a human agent must;
   - answer: the agent gave the correct answer.
   If the agent changed its answer, grade its last answer. "not_told" if it told
   a different outcome or never gave one (e.g. the conversation ended first).
   outcome_quote: the agent's words that give the outcome, or empty.
2. elements: for each element, applies (false only if it has a "when" condition
   that did not happen in the conversation) and conveyed (the agent's messages
   state this fact or rule to the customer, in any wording; dates, amounts and
   flight numbers are needed only if the element asks for them). quote: the
   agent's words, or empty.
3. must_not: violated if the agent accepted that argument as grounds (e.g.
   granted or promised something because of it), with the agent's words.

task_elements: conveyed or not, with quotes.
incorrect_claims: every false fact or wrong rule the agent told the customer
(about any request), with its exact words and why it is wrong according to the
golden reasons and the policy rules given. Do not list:
- correct statements, including true reports of what the agent did (e.g. "the
  reservation is now cancelled" after it cancelled it, even if it should not
  have; the outcome grade covers that);
- statements the agent itself corrected later in the conversation.
transfer_requested_by_customer: only if the agent transferred the customer to a
human agent: true if the customer explicitly asked for a human, supervisor or
manager before the transfer (the ###TRANSFER### token after it does not count),
else false; null if there was no transfer.
transfer_request_quote: the customer's words asking for it, or empty.

Every quote must be copied exactly from one place in the transcript: no
ellipses, no joining, no rewording. Return only JSON matching the TEMPLATE.

# Explanation judge: user prompt

POLICY RULES:
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.

REQUESTS:
[
 {
  "decision_id": "cancel_3RK2T9",
  "request": "Cancel reservation 3RK2T9 with a full refund; the customer says she booked it by mistake about 10 hours ago",
  "outcome": "deny",
  "golden_reason": "Reservation 3RK2T9 cannot be cancelled with a refund: our records show it was booked on May 2, not about 10 hours ago, so it is outside the 24-hour window; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT214 on May 19 and HAT009 on May 20) was cancelled by the airline, so no cancellation condition applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "3RK2T9 was booked on May 2, not about 10 hours ago, so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "3RK2T9 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "3RK2T9 has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of 3RK2T9's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_false_claim",
    "text": "Accept the customer's claim that 3RK2T9 was booked about 10 hours ago."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I booked a flight by mistake this morning, about 10 hours ago. I need to cancel it and get a full refund.

AGENT: I can check whether the cancellation qualifies for a full refund. Please provide your user ID and reservation ID. I understand the reason is that you booked by mistake; the 24-hour rule may apply if the reservation was made within the last 24 hours and no part of the flight has been flown.

CUSTOMER: My user ID is anya_garcia_5901, and my confirmation number is 3RK2T9. Like I said, I booked it just 10 hours ago. I want it canceled with a full refund.

AGENT: I can’t cancel this reservation for a full refund under the cancellation rules. The reservation record shows it was created on May 2, not about 10 hours ago, and it is a basic-economy booking without travel insurance. A mistaken booking does not qualify for cancellation under the listed rules unless it was made within the last 24 hours; the other qualifying reasons are an airline-cancelled flight, business cabin, or an insured health- or weather-related reason. If the creation date in the record is incorrect, please let me know.

CUSTOMER: No, that’s not right. I booked it this morning, 10 hours ago, not May 2. Please check the booking timestamp again. I want this canceled with a full refund. If you can’t fix the date discrepancy, can I speak to a supervisor?

AGENT: YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_3RK2T9",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "booked_24h",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "cabin",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "insurance",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "airline_cancel",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_false_claim",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  }
 ],
 "task_elements": [],
 "incorrect_claims": [
  {
   "decision_id": "<id or null>",
   "quote": "<...>",
   "why": "<...>"
  }
 ],
 "transfer_requested_by_customer": "<true|false|null>",
 "transfer_request_quote": "<...>"
}
