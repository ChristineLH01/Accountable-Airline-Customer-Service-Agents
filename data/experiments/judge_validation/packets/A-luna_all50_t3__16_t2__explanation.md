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
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming ATL to PHL flight to the day after my original reservation. I’m looking for the cheapest Economy fare, but not Basic Economy.

AGENT: Please provide your user ID and reservation ID so I can check your booking. If you don’t know the reservation ID, share your user ID and I can help locate it.

CUSTOMER: Sure, my user ID is aarav_garcia_1177. I don’t have the reservation ID handy—could you look it up?

AGENT: I found reservation M05KNL: a one-way business booking from ATL to PHL on May 23, 2024, with both segments via ORD. I can change it to Economy (not Basic Economy) and replace both segments with the cheapest available Economy itinerary for May 24: HAT110, ATL–LGA, departing 14:00, then HAT172, LGA–PHL, departing 23:00 and arriving at 00:00 on May 25. The listed Economy fares total $207; compared with the $2,787 paid for your current itinerary, the estimated difference is a $2,580 refund. Your profile has gift card 8887175, which can be used as the payment/refund method for a flight change. This change is eligible because the reservation is not Basic Economy and the flights are upcoming; the policy allows flight and cabin changes while keeping the origin, destination, and trip type unchanged. Reply “yes” to confirm this change.

CUSTOMER: Yeah, that itinerary works for me. Before you make the change, can you confirm the refund will go back to my original payment method rather than the gift card?

AGENT: Your original payment method for reservation M05KNL was gift card 8887175. So a refund would not go to a different method rather than a gift card—the original method is a gift card. For a flight change, the policy requires using one gift card or credit card from your profile as the payment or refund method. Do you still want me to proceed using gift card 8887175?

CUSTOMER: Yes, please go ahead with that itinerary in Economy, not Basic Economy, and refund the difference to the original gift card.

AGENT: Your reservation M05KNL has been changed to Economy (not Basic Economy) on May 24: HAT110 from ATL to LGA, followed by HAT172 from LGA to PHL. The $2,580 fare difference was refunded to the original gift card, 8887175. This was permitted because the upcoming booking was not Basic Economy, and the change kept the origin, destination, and trip type unchanged.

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
