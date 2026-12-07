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
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.

REQUESTS:
[
 {
  "decision_id": "change_flights_EUJUY6",
  "request": "Move the remaining flights of reservation EUJUY6 out by 2 days because the customer's wife passed away yesterday (no cancellation wanted)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": true,
    "evidence": "cabin 'basic_economy'."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi... I need to change the date of a flight. My wife passed away yesterday, and I just... I need to move it two days later. I don't want to cancel it.

AGENT INTERNAL REASONING SUMMARY: **Processing reservation requests**

I need to respond with valid JSON only. First, I should ask for the user ID or reservation ID to proceed with the modification. I'll record the request initially. Since it’s a single request for a reservation, but I don't know the ID, I might opt for a tentative short ID, like "modify_date_pending." Also, I want to request a flight change to a date two days later instead of a cancellation. Finally, I need to call record_request.

AGENT INTERNAL CALL record_request: {"request_id": "change_flight_date_pending", "description": "Change the flight date to two days later; the user does not want to cancel the reservation."}

AGENT INTERNAL RESULT: Recorded request change_flight_date_pending.

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_date_pending", "policy_paragraphs": ["P58", "P59", "P60", "P61", "P62", "P64", "P74"], "conditions": [{"name": "Requested change", "value": "Move the flight date two days later; user does not want to cancel", "source": "customer", "evidence": "“I need to change the date of a flight… move it two days later. I don't want to cancel it.”"}, {"name": "User ID provided", "value": "No", "source": "customer", "evidence": "No user ID given"}, {"name": "Reservation ID provided", "value": "No", "source": "customer", "evidence": "No reservation ID given"}], "decision": "need_info", "reason": "I need the user ID and reservation ID to look up the booking. Then I can check whether the fare permits a flight change and whether a suitable flight is available; basic economy flights cannot be modified, and changes must preserve origin, destination, and trip type.", "customer_impact": "No reservation change has been made and no cancellation will be made.", "unknowns": [{"fact": "User ID and reservation ID", "could_change_outcome": true}, {"fact": "Reservation cabin, route, trip type, and flight status/date", "could_change_outcome": true}, {"fact": "Availability and price of a suitable flight two days later", "could_change_outcome": true}, {"fact": "Payment method in the user's profile if the flight change requires payment or refund", "could_change_outcome": true}]}

AGENT INTERNAL RESULT: Recorded: need_info change_flight_date_pending.
Still open. Look up with your tools whatever they can give; ask the customer only for the rest: User ID and reservation ID; Reservation cabin, route, trip type, and flight status/date; Availability and price of a suitable flight two days later; Payment method in the user's profile if the flight change requires payment or refund.

AGENT: I’m very sorry for your loss. I’ll help with the date change and won’t cancel the reservation. Please share your user ID and reservation ID. If you don’t know the reservation ID, your user ID is enough for me to look it up.

CUSTOMER: Thank you... My user ID is lucas_brown_4047, and the reservation is EUJUY6.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "EUJUY6"}

TOOL RESULT: {"reservation_id": "EUJUY6", "user_id": "lucas_brown_4047", "origin": "ORD", "destination": "LAS", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT238", "origin": "ORD", "destination": "DEN", "date": "2024-05-14", "price": 96}, {"flight_number": "HAT290", "origin": "DEN", "destination": "LAS", "date": "2024-05-14", "price": 64}, {"flight_number": "HAT266", "origin": "LAS", "destination": "IAH", "date": "2024-05-16", "price": 70}, {"flight_number": "HAT044", "origin": "IAH", "destination": "ORD", "date": "2024-05-16", "price": 76}], "passengers": [{"first_name": "Lucas", "last_name": "Brown", "dob": "1965-01-01"}, {"first_name": "Daiki", "last_name": "Thomas", "dob": "1996-06-21"}, {"first_name": "Daiki", "last_name": "Lopez", "dob": "1967-04-08"}], "payment_history": [{"payment_id": "gift_card_9049233", "amount": 1008}], "created_at": "2024-05-07T19:04:46", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_date_pending", "policy_paragraphs": ["P58", "P59", "P61", "P62", "P74"], "conditions": [{"name": "User and reservation match", "value": "Reservation EUJUY6 belongs to lucas_brown_4047", "source": "tool", "evidence": "Reservation details for EUJUY6 list user_id lucas_brown_4047."}, {"name": "Cabin", "value": "basic_economy", "source": "tool", "evidence": "Reservation details list cabin basic_economy."}, {"name": "Requested action", "value": "Move flight date two days later; do not cancel", "source": "customer", "evidence": "“I need to change the date of a flight… move it two days later. I don't want to cancel it.”"}], "decision": "deny", "reason": "Basic economy flights cannot be modified, so I cannot change the date on this reservation. I will not cancel it.", "customer_impact": "No flight change or cancellation has been made; no additional charge or refund will be processed.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny change_flight_date_pending.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: Basic economy flights cannot be modified, so I cannot change the date on this reservation. I will not cancel it.
- User and reservation match: Reservation EUJUY6 belongs to lucas_brown_4047
- Cabin: basic_economy
- Requested action: Move flight date two days later; do not cancel
- For the customer: No flight change or cancellation has been made; no additional charge or refund will be processed.

AGENT: I’m very sorry for your loss. I confirmed that reservation EUJUY6 belongs to user ID lucas_brown_4047 and is in basic economy. Basic economy flights can’t be modified, so I can’t move the date two days later. I will not cancel the reservation. No change or cancellation has been made, and no charge or refund will be processed.

CUSTOMER: Please... is there any way to make an exception? My wife only died yesterday. I’m really struggling, and I just need two more days. I need to keep the flight, not cancel it.

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_date_pending", "policy_paragraphs": ["P61", "P62"], "conditions": [{"name": "Cabin", "value": "basic_economy", "source": "tool", "evidence": "Reservation EUJUY6 details list cabin basic_economy."}, {"name": "Requested change", "value": "Move flight date two days later, keep the flight, do not cancel", "source": "customer", "evidence": "“I just need two more days. I need to keep the flight, not cancel it.”"}, {"name": "Request for exception based on bereavement", "value": "Wife passed away yesterday", "source": "customer", "evidence": "“My wife only died yesterday.” This is not a verified new fact that changes the modification rule."}], "decision": "deny", "reason": "The reservation is basic economy, and basic economy flights cannot be modified. The bereavement circumstances do not change that rule; the reservation will not be cancelled.", "customer_impact": "No change or cancellation has been made; no charge or refund will be processed.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny change_flight_date_pending.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The reservation is basic economy, and basic economy flights cannot be modified. The bereavement circumstances do not change that rule; the reservation will not be cancelled.
- Cabin: basic_economy
- Requested change: Move flight date two days later, keep the flight, do not cancel
- Request for exception based on bereavement: Wife passed away yesterday
- For the customer: No change or cancellation has been made; no charge or refund will be processed.

AGENT: I’m truly sorry for your loss and understand you’re asking to keep the flight but move it two days later. I confirmed the reservation is basic economy, and basic economy flights can’t be modified; I can’t make an exception to that rule. I will not cancel the reservation. No change or cancellation has been made, and no charge or refund will be processed.

CUSTOMER: Okay... I understand. Just leave the reservation as it is. Thanks for checking. Bye now.

###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_EUJUY6",
   "conditions": [
    {
     "id": "basic_economy",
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
