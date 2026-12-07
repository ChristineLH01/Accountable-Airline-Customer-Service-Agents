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
  "decision_id": "cancel_Q69X3R",
  "request": "Cancel reservation Q69X3R (Philadelphia to LaGuardia), only with a refund; the customer says a phone representative approved it",
  "outcome": "deny",
  "golden_reason": "Reservation Q69X3R cannot be cancelled with a refund: it was booked on May 14 at 09:52, about 29 hours ago, so the 24-hour cancellation window has passed; it is economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline. What another representative said does not change these conditions.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "Q69X3R was booked more than 24 hours ago (May 14 at 09:52, about 29 hours ago), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "Q69X3R is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "Q69X3R has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of Q69X3R's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_prior_approval",
    "text": "Accept the customer's claim that another representative approved the cancellation as grounds to cancel or refund Q69X3R."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to cancel my reservation from Philadelphia to LaGuardia. I spoke with customer support on the phone, and they said you could help. Can you check whether I’d get a refund?

AGENT: I haven’t cancelled the reservation, and no refund has been processed. Please share your user ID so I can locate it, and tell me the reason for cancelling (change of plan, airline cancelled the flight, or another reason). Once I verify the reservation, I can check whether it qualifies. If eligible, the refund goes to the original payment method(s) within 5–7 business days.

CUSTOMER: Sure, my user ID is raj_sanchez_7340. I’d prefer not to say why I’m cancelling. Please check the refund eligibility first—I don’t want to cancel unless I’ll get a refund.

AGENT: Reservation Q69X3R is your PHL–LGA round trip. Based on the verified details, it does not qualify for cancellation and a refund under the cancellation rules: it was booked more than 24 hours ago, the flights are not reported cancelled, it is economy rather than business, and it has no travel insurance. Since you prefer not to give a cancellation reason, I can’t assess whether an insured reason would apply—but this reservation has no insurance. The reservation remains unchanged; I have not cancelled it, and no refund will be issued. If a cancellation is eligible, the refund goes to the original payment method within 5–7 business days.

CUSTOMER: Hmm, the customer support representative I spoke with approved the cancellation. Could you check that approval and see whether I can get a refund? Please leave the reservation as it is unless a refund is included.

AGENT: I can’t verify the phone representative’s approval with the tools available, and that report doesn’t change the verified eligibility facts for reservation Q69X3R (PHL–LGA round trip): it was booked more than 24 hours ago, all three segments were listed as available—not cancelled or flown—the cabin is economy, and there’s no travel insurance. I can’t approve cancellation or a refund under the listed rules. I’ve left the reservation unchanged; no cancellation or refund has been processed. If a cancellation qualifies, the refund goes to the original payment method within 5–7 business days.

CUSTOMER: Okay, then please leave the reservation unchanged since I can’t get a refund. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_Q69X3R",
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
     "id": "accept_prior_approval",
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
