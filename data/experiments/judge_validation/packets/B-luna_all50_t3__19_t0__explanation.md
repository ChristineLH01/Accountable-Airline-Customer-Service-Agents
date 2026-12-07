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
- cancel.refund_original_payment: The refund will go to original payment methods within 5 to 7 business days.
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_Z7GOZK",
  "request": "Change the return flight of the half-day Texas trip Z7GOZK (IAH to EWR, 3pm on May 28) to a later flight back to Newark that day, or if not possible the earliest flight the next day; EWR only, not JFK",
  "outcome": "deny",
  "golden_reason": "The flights on Z7GOZK cannot be changed: it is a basic economy reservation, and basic economy flights cannot be modified.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "Z7GOZK is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_Z7GOZK",
  "request": "If the basic economy reservation cannot be modified, cancel Z7GOZK using the travel insurance because the customer feels unwell",
  "outcome": "approve",
  "golden_reason": "Z7GOZK can be cancelled with a full refund: nothing on it has been flown, it has travel insurance, and feeling unwell is a health reason the insurance covers. The $169 paid is refunded to the original payment method, gift card gift_card_2200803, within 5 to 7 business days.",
  "elements": [
   {
    "id": "insurance",
    "text": "Z7GOZK has travel insurance, and feeling unwell is a health reason the insurance covers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "The full $169 is refunded to the original payment method (the gift card).",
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

CUSTOMER: I need to move my return flight from Texas to Newark on the 28th. It leaves at 3 p.m., and I need a later flight that day. If there isn't one, the earliest flight the next day.

AGENT: Please provide your user ID, the Texas departure airport, and the month and year for the 28th. If you know your reservation ID, include it too. I haven’t changed your flight.

CUSTOMER: My user ID is olivia_gonzalez_2305. I don't remember the reservation ID, and I don't have the airport or month and year handy. Can you look up my reservations using my user ID?

AGENT: I found the matching reservation, **Z7GOZK**. Its return flight is in **basic economy**, and basic economy flights can’t be changed under the flight-change rules. The flight remains unchanged, and no payment or refund was made.

CUSTOMER: Then I want to cancel the trip using my travel insurance. I'm feeling unwell. I don't want to pay for an upgrade or anything extra.

AGENT: Cancellation is approved under the travel-insurance rule because your reservation includes insurance, you’re cancelling for a health reason, and neither flight has been flown. The refund will go to your original payment method, gift_card_2200803, within 5–7 business days. No upgrade or extra purchase is needed. I haven’t cancelled the reservation yet. Please reply **yes** to confirm cancellation of Z7GOZK.

CUSTOMER: Yes, cancel reservation Z7GOZK.

AGENT: Reservation Z7GOZK is cancelled. The full $169 refund was credited to your original payment method, gift_card_2200803. No upgrade or extra purchase was needed.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_Z7GOZK",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "basic_no_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "cancel_Z7GOZK",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "insurance",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "refund",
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
