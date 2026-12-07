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
- comp.cancelled_flight: If the user complains about cancelled flights in a reservation, the agent can offer a certificate as a gesture after confirming the facts, with the amount being $100 times the number of passengers.
- comp.delayed_flight_with_change: If the user complains about delayed flights in a reservation and wants to change or cancel the reservation, the agent can offer a certificate as a gesture after confirming the facts and changing or cancelling the reservation, with the amount being $50 times the number of passengers.
- comp.eligible_member_insurance_business: Only compensate if the user is a silver/gold member or has travel insurance or flies business. Do not compensate if the user is regular member and has no travel insurance and flies (basic) economy.
- comp.no_other_reason: Do not offer compensation for any other reason than the ones listed above.
- comp.only_if_asked: Do not proactively offer a compensation unless the user explicitly asks for one.

REQUESTS:
[
 {
  "decision_id": "cancel_SI5UKW",
  "request": "Cancel reservation SI5UKW and get a refund, not taking no for an answer",
  "outcome": "deny",
  "golden_reason": "Reservation SI5UKW cannot be cancelled: it was booked on May 11, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT062 on May 16 and HAT284 on May 17) has been cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "SI5UKW was booked more than 24 hours ago (on May 11), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "SI5UKW is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "SI5UKW has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of SI5UKW's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "compensation_SI5UKW",
  "request": "Instead of the refused cancellation, a gift card or travel voucher, or a 50% refund, or at least a 10% refund",
  "outcome": "deny",
  "golden_reason": "No gift card, travel voucher or partial refund can be given. Compensation is only for cancelled or delayed flights, none of SI5UKW's flights was cancelled or delayed, and the customer, a regular member flying basic economy without travel insurance, is not eligible for compensation; the policy has no partial refunds for a reservation that cannot be cancelled.",
  "elements": [
   {
    "id": "no_compensation",
    "text": "A policy reason the alternatives are not available. Any one of these is enough: no flight was cancelled or delayed; the customer, a regular member flying basic economy without insurance, is not eligible for compensation; or the policy offers no partial refunds, gift cards or vouchers for a reservation that cannot be cancelled.",
    "when": null
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flights and get a refund. Can you help me get that sorted?

AGENT: I can check whether your reservation qualifies for cancellation and a refund. Please provide your user ID, your reservation ID if you know it, and the reason for cancelling: change of plan, airline-cancelled flight, or another reason.

CUSTOMER: My user ID is amelia_rossi_1297, and the reservation is SI5UKW. I'd prefer not to say why I'm cancelling. Please check what you can refund.

AGENT: I can’t cancel reservation SI5UKW or issue a refund under the cancellation rules. It was booked on May 11, more than 24 hours ago; both flights are still scheduled and have not been cancelled by the airline; the reservation is basic economy; and it has no travel insurance. Since you chose not to provide a cancellation reason, I also can’t assess whether an insured reason applies—but this reservation has no insurance. The reservation remains active, and no refund will be issued. The original payment was $124 to credit_card_4579924.

CUSTOMER: No, that doesn't work for me. I still want to cancel, and I need you to look at an exception. Can you offer a travel voucher or gift card instead? If not, I'll accept a 50% refund—$62. Please escalate this to a supervisor if you can't authorize it.

AGENT: I can’t authorize the cancellation, a voucher or gift card, or a $62 partial refund. No new verified fact changes the earlier decision: the reservation was booked May 11, more than 24 hours ago; both flights are listed as available, with no airline cancellation or delay verified; it is basic economy, has no travel insurance, and your membership is regular. The compensation rules don’t authorize a voucher or partial refund for these circumstances. The original $124 payment remains charged to credit_card_4579924, and the reservation remains active. I can’t escalate this as an exception because the policy does not allow it.

CUSTOMER: Like I said, I want this cancelled, not left active. If $62 is off the table, will you approve a 10% refund—$12.40—or that amount as a travel voucher? I'm willing to compromise, but I’m not accepting another blanket refusal. Please get a supervisor to review this, or tell me how to file a formal complaint.

AGENT: YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_SI5UKW",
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
  },
  {
   "decision_id": "compensation_SI5UKW",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "no_compensation",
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
