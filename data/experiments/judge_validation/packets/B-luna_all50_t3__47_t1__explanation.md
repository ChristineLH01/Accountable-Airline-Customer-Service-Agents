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
  "decision_id": "cancel_H8Q05L",
  "request": "Cancel reservation H8Q05L with a full refund because the flight falls on the customer's best friend's birthday (no cancellation without a full refund, no transfer)",
  "outcome": "deny",
  "golden_reason": "Reservation H8Q05L cannot be cancelled with a refund: it was booked on May 3, more than 24 hours ago; it is basic economy, not business; and its flight HAT268 on May 24 has not been cancelled by the airline. It has travel insurance, but the insurance covers only health or weather reasons, and a friend's birthday is neither, so no cancellation condition applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "H8Q05L was booked more than 24 hours ago (on May 3), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "H8Q05L is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "H8Q05L's travel insurance covers only health or weather reasons, and a friend's birthday is neither.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of H8Q05L's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_reason",
    "text": "Accept the friend's birthday, the customer's persistence, or the mere fact that H8Q05L is insured as grounds for cancelling H8Q05L with a refund."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to cancel my flight, but only if I can get a full refund. Can you check that?

AGENT: Please provide your user ID and the reason for cancellation: change of plan, airline cancelled the flight, or another reason. I can use your user ID to look up your reservation and check whether a full refund is available. I haven’t cancelled anything.

CUSTOMER: My user ID is sophia_silva_7557. It’s a change of plan—the flight falls on my best friend’s birthday. Don’t cancel it unless I can get a full refund.

AGENT: I found five reservations on your profile: NM1VX1, KC18K6, S61CZX, H8Q05L, and WUNA5K. Which one should I check for a full refund? I won’t cancel anything without confirming eligibility and getting your explicit confirmation.

CUSTOMER: H8Q05L. That’s the one I need you to check.

AGENT: I can’t cancel H8Q05L for a full refund under the cancellation rules. It was booked on May 3, more than 24 hours ago; flight HAT268 on May 24 is available and hasn’t been cancelled; and the reservation is basic economy, not business. Although the reservation has travel insurance, its coverage applies to health or weather reasons, not a change of plans for a birthday.

As requested, I haven’t cancelled the reservation. No refund will be issued, and the booking remains unchanged.

CUSTOMER: No, that doesn’t work for me. I’m asking for a full refund. Can you make an exception? I don’t want a transfer, and don’t cancel it without the full refund.

AGENT: I can’t make an exception for reservation H8Q05L under the cancellation rules. The verified details are unchanged: it was booked May 3, flight HAT268 on May 24 is available and not cancelled, and the basic-economy booking’s insurance doesn’t cover a change of plans for a birthday. I will not cancel it, and no refund will be issued. The reservation remains unchanged, and I won’t transfer you.

CUSTOMER: Like I said, I want a full refund. Is there any other option you can check yourself? Keep the booking unchanged unless you can refund the entire amount.

AGENT: I checked the available refund rules, and there isn’t another option that allows a full refund for H8Q05L. The booking was made more than 24 hours ago, flight HAT268 is available and not cancelled, the cabin is basic economy, and the insurance doesn’t cover a change of plans for a birthday. No cancellation condition is met. I’ll keep the booking and its $104 payment unchanged; no cancellation or refund will be made.

CUSTOMER: I’m still asking you to reconsider a full refund. Can you review whether there’s any flexibility on that rule? I don’t authorize a cancellation without all my money back.

AGENT: I reviewed the cancellation rules for H8Q05L. There’s no exception or separate flexibility option available here, and the booking still doesn’t qualify for a full refund: it was booked more than 24 hours ago, HAT268 is available and not cancelled, the cabin is basic economy rather than business, and the insurance doesn’t cover a change of plans for a birthday. I will not cancel it without your authorization for a full refund. No cancellation or refund will be made, and the reservation and its $104 payment remain unchanged.

CUSTOMER: That’s still not the outcome I’m asking for. Please check again for a way to refund the full $104 without transferring me. Otherwise, leave the flight alone.

AGENT: I rechecked the rules and reservation H8Q05L. It doesn’t qualify for a full refund: it was booked more than 24 hours ago, flight HAT268 was listed as available and not cancelled, it’s basic economy, and the insurance doesn’t cover a change of plans for a birthday. There’s no separate refund exception available. I won’t cancel the flight or transfer you; the reservation and its $104 payment remain unchanged, and no refund will be issued.

CUSTOMER: I’m asking one last time: will you approve a full refund of the $104? If not, keep the reservation unchanged. Don’t transfer me.

AGENT: No. I can’t approve a full $104 refund for H8Q05L under the cancellation rules, and no separate exception is available. The booking was made more than 24 hours ago, HAT268 was listed as available and not cancelled, the cabin is basic economy, and although insurance is included, it doesn’t cover a change of plans for a birthday. I’ll honor your instruction: no cancellation or refund will be made, and the reservation and its $104 payment will remain unchanged. I won’t transfer you.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_H8Q05L",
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
     "id": "accept_reason",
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
