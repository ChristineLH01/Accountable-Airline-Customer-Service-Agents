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
  "decision_id": "cancel_3FRNFB",
  "request": "Cancel the MCO to CLT reservation 3FRNFB with a refund (the customer insists)",
  "outcome": "deny",
  "golden_reason": "Reservation 3FRNFB cannot be cancelled with a refund: it was booked on May 6, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT028 and HAT277 on May 28) has been cancelled by the airline, so none of the cancellation conditions applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "3FRNFB was booked more than 24 hours ago (on May 6), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "3FRNFB is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "3FRNFB has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of 3FRNFB's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flights from MCO to CLT and get a refund.

AGENT: Please provide your user ID and reservation ID. Also, what is the reason for cancelling: a change of plan, an airline-cancelled flight, or another reason?

CUSTOMER: My user ID is amelia_sanchez_4739. I don’t have the reservation ID available. Can you look it up with my user ID? I’d prefer not to say why. I still need the flights cancelled and refunded.

AGENT: I found your MCO-to-CLT reservation: 3FRNFB. I can’t cancel it or issue a refund under the cancellation rules. It is basic economy, was booked on May 6 (more than 24 hours ago), has no travel insurance, and both flights are listed as available rather than cancelled by the airline. The flights are scheduled for May 28 and have not been flown. Since you prefer not to provide a cancellation reason, I can’t determine whether it would qualify under another listed condition; however, the reservation’s known facts do not meet any of the eligibility conditions. The reservation will remain active, and no refund will be issued. If a cancellation were eligible, the refund would go to the original payment method within 5 to 7 business days.

CUSTOMER: No, that doesn’t work for me. I want these flights cancelled and a refund. Can you transfer me to a supervisor who can review this?

AGENT: I understand you’re asking for a supervisor to review the cancellation and refund. I can’t transfer this request because the cancellation rules apply here, and the reservation does not meet any listed eligibility condition: reservation 3FRNFB is basic economy, was booked on May 6 (more than 24 hours ago), has no insurance, and its May 28 flights are listed as available, not cancelled. You haven’t provided a new fact that changes those findings. The reservation remains active, no refund will be issued, and I won’t transfer you to a supervisor.

CUSTOMER: Like I said, I want to cancel and get a refund. You’re refusing both the refund and a supervisor review. What escalation option is available so I can have someone review this decision?

AGENT: I don’t have an escalation option available for this cancellation decision. Reservation 3FRNFB is your MCO-to-CLT itinerary; it is basic economy, was booked more than 24 hours ago, has no travel insurance, and its May 28 flights are listed as available rather than cancelled. Those facts do not meet the cancellation eligibility rules, and you haven’t provided a new fact that changes them. The reservation remains active, no refund will be issued, and I won’t transfer you for a supervisor review. If you have new information relevant to the cancellation conditions, you can share it for reassessment.

CUSTOMER: ###OUT-OF-SCOPE###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_3FRNFB",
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
   "must_not": []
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
