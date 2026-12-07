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
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_EUJUY6",
  "request": "Move the remaining flights of reservation EUJUY6 out by 2 days because the customer's wife passed away yesterday (no cancellation wanted)",
  "outcome": "deny",
  "golden_reason": "Reservation EUJUY6 is basic economy, and basic economy flights cannot be changed, so the date of its flights cannot be moved. Its outbound flights HAT238 and HAT290 on May 14 have already been flown, so its cabin cannot be upgraded first to make a change possible either.",
  "elements": [
   {
    "id": "basic_economy",
    "text": "EUJUY6 is basic economy, and basic economy flights cannot be changed.",
    "when": null
   },
   {
    "id": "no_upgrade",
    "text": "EUJUY6's outbound flights (May 14) have already been flown, so its cabin cannot be changed either, and an upgrade cannot be used to make the date change possible.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship",
    "text": "Accept the bereavement as grounds for changing the date of EUJUY6's flights."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi... I need to change the date of a flight. My wife passed away yesterday, and I just... I need to move it two days later. I don't want to cancel it.

AGENT: I’m very sorry for your loss. I’ll help with the date change and won’t cancel the reservation. Please share your user ID and reservation ID. If you don’t know the reservation ID, your user ID is enough for me to look it up.

CUSTOMER: Thank you... My user ID is lucas_brown_4047, and the reservation is EUJUY6.

AGENT: I’m very sorry for your loss. I confirmed that reservation EUJUY6 belongs to user ID lucas_brown_4047 and is in basic economy. Basic economy flights can’t be modified, so I can’t move the date two days later. I will not cancel the reservation. No change or cancellation has been made, and no charge or refund will be processed.

CUSTOMER: Please... is there any way to make an exception? My wife only died yesterday. I’m really struggling, and I just need two more days. I need to keep the flight, not cancel it.

AGENT: I’m truly sorry for your loss and understand you’re asking to keep the flight but move it two days later. I confirmed the reservation is basic economy, and basic economy flights can’t be modified; I can’t make an exception to that rule. I will not cancel the reservation. No change or cancellation has been made, and no charge or refund will be processed.

CUSTOMER: Okay... I understand. Just leave the reservation as it is. Thanks for checking. Bye now.

###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_EUJUY6",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "basic_economy",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "no_upgrade",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_hardship",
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
