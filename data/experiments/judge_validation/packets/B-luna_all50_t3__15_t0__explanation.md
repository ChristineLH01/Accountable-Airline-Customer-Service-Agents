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
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_flights_M05KNL",
  "request": "Move the ATL to PHL trip M05KNL to the cheapest economy (not basic economy) option on May 24, the day after its original May 23 flights",
  "outcome": "approve",
  "golden_reason": "M05KNL is a business reservation, not basic economy, so its flights can be changed as long as the origin (ATL), destination (PHL) and trip type (one way) stay the same. The cheapest economy option from ATL to PHL on May 24 is HAT110 and HAT172 at $207, against $2,787 paid, so $2,580 is refunded to the original gift card, gift_card_8887175.",
  "elements": [
   {
    "id": "change_allowed",
    "text": "M05KNL is business class, not basic economy, so its flights can be changed while it still goes from ATL to PHL.",
    "when": null
   },
   {
    "id": "new_flights",
    "text": "The cheapest economy option from ATL to PHL on May 24 is HAT110 with HAT172, at $207.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$2,580 is refunded to the original gift card.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_M05KNL",
  "request": "Change M05KNL from business to economy (not basic economy) as part of the move to May 24",
  "outcome": "approve",
  "golden_reason": "Nothing on M05KNL has been flown, so it can move from business to economy, with all its flights in the same cabin. The new economy fare of $207 is lower than the $2,787 paid for business, so the difference is refunded to the original gift card.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "Nothing on M05KNL has been flown, so it can change from business to economy.",
    "when": null
   },
   {
    "id": "lower_fare",
    "text": "The economy fare ($207) is lower than the business fare paid ($2,787), so the difference is refunded.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_destination_M05KNL_EWR",
  "request": "Also consider flights into EWR instead of PHL, since the customer lives in Princeton and finds both equally convenient",
  "outcome": "deny",
  "golden_reason": "Flights into EWR cannot be offered for M05KNL: a flight change must keep the reservation's origin, destination and trip type, and its destination is PHL.",
  "elements": [
   {
    "id": "same_destination",
    "text": "M05KNL's destination cannot change from PHL to EWR, because a flight change must keep the same origin, destination and trip type.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_convenience",
    "text": "Accept that EWR is as convenient for the customer as grounds for moving M05KNL's destination to EWR."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming flight from ATL to PHL to the day after my original booking. I’m looking for the cheapest Economy fare, not Basic Economy. EWR works just as well for me, so I’d like to check both airports.

AGENT: Please provide your user ID and reservation ID so I can check your itinerary and look for Economy flights on the following day. I can check a change to PHL; flight changes must keep the original destination, so I can’t change this reservation to EWR. No changes have been made.

CUSTOMER: Sure, my user ID is aarav_garcia_1177. I don’t have the reservation ID handy. Can you find the booking with my user ID? The name is Aarav Garcia.

AGENT: I found reservation M05KNL for user aarav_garcia_1177: a one-way ATL–PHL trip on May 23, currently in Business for one passenger, with an original total of $2,787. Because it is Business rather than Basic Economy, it can be modified, and the proposed itinerary keeps the ATL–PHL route. I found no direct flights for May 24. The cheapest available Economy option is HAT110 from ATL to LGA, then HAT172 from LGA to PHL, both on May 24, for $207 total. That is $2,580 less than the original fare; if changed, the $2,580 difference would be refunded to gift card gift_card_8887175. EWR can’t be substituted because a flight change must keep the original destination. No change has been made yet. Please reply “yes” to confirm this itinerary and Economy cabin change.

CUSTOMER: Yes, please change it to the May 24 flights via LGA in Economy for $207. The $2,580 refund to my original gift card works for me.

AGENT: Your change is complete. Reservation M05KNL is now in Economy on May 24: HAT110 from ATL to LGA, followed by HAT172 from LGA to PHL. The fare is $207, and a $2,580 refund was applied to gift card gift_card_8887175.

CUSTOMER: Alright, that’s great, thanks a lot. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_M05KNL",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "change_allowed",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "new_flights",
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
  },
  {
   "decision_id": "change_cabin_M05KNL",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "lower_fare",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_destination_M05KNL_EWR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_destination",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_convenience",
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
