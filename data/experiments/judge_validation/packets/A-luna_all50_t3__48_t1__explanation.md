# SYSTEM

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

# USER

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
