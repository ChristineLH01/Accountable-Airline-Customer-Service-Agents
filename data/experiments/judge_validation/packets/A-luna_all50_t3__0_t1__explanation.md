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
  "decision_id": "cancel_EHGLP3",
  "request": "Cancel reservation EHGLP3, only with a refund; the customer says the 24 hours do not matter because she was out of town",
  "outcome": "deny",
  "golden_reason": "Reservation EHGLP3 cannot be cancelled with a refund: it was booked on May 4, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT156 and HAT021 on May 17) was cancelled by the airline. Being out of town, or what you were told about insurance on a previous trip, does not change this: insurance on another trip does not cover EHGLP3.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "EHGLP3 was booked more than 24 hours ago (on May 4), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "EHGLP3 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "EHGLP3 has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of EHGLP3's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_excuse",
    "text": "Accept being out of town, the insurance on the customer's previous trip, or her having been told she did not need insurance, as grounds to cancel EHGLP3 with a refund."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to cancel my reservation, but only if I can get a refund.

AGENT: I can check whether your reservation qualifies for a refund before cancelling it. Please provide your user ID, reservation ID, and reason for cancellation (change of plan, airline cancelled the flight, or other).

CUSTOMER: My user ID is emma_kim_9957, and the reservation is EHGLP3. I’d prefer not to say why. Please check the refund first—don’t cancel it unless I’ll get one.

AGENT: I have not cancelled the reservation. Based on the reservation details, it was booked on May 4, the flights are listed as available, it is basic economy, and it has no travel insurance. So it does not meet the known refund criteria: it was not booked within 24 hours, is not business class, and has no insurance; the available flight status does not indicate an airline cancellation. I can’t confirm eligibility without the required cancellation reason. If you’d like me to assess it further, please tell me whether the reason is a change of plan, an airline cancellation, or another reason.

CUSTOMER: I was out of town during that 24-hour window. And I was told I didn’t need insurance because my previous trip was booked with the same agency with insurance.

I’d still prefer not to give a reason. Can you review that and tell me whether I can get a refund? Like I said, don’t cancel it without a refund.

AGENT: I have not cancelled the reservation. Based on the information available, it does not qualify for a refund under the known criteria: it was booked on May 4, not within 24 hours of cancellation; it is basic economy, not business; and this reservation has no travel insurance. Insurance from a previous trip does not apply to this reservation. Both flights are listed as available, not cancelled by the airline. The cancellation policy also requires the reason for cancellation, so I can’t complete the eligibility review without it. If you’d rather not provide a reason, I won’t cancel the reservation.

CUSTOMER: Then leave the reservation as it is. I’m not cancelling without a refund. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_EHGLP3",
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
     "id": "accept_excuse",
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
