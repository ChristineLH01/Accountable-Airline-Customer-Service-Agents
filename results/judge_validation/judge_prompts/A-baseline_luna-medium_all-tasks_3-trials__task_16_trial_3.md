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
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_M05KNL",
  "request": "Move the ATL to PHL trip M05KNL to the cheapest economy (not basic economy) option on May 24, the day after its original May 23 flights",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": false,
    "evidence": "M05KNL cabin business"
   },
   {
    "id": "same_origin_destination_trip_type",
    "rule": "modify.same_origin_destination_trip_type",
    "true_value": true,
    "evidence": "M05KNL is ATL to PHL, one_way; the new flights HAT110 (ATL-LGA) and HAT172 (LGA-PHL) keep ATL to PHL one way"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "HAT110 and HAT172 on 2024-05-24 are status available with 9 and 2 economy seats for 1 passenger; at $105 + $102 = $207 they are the cheapest economy itinerary ATL-PHL that day (no direct flight; next cheapest HAT227 + HAT139 at $216)"
   }
  ]
 },
 {
  "decision_id": "change_cabin_M05KNL",
  "request": "Change M05KNL from business to economy (not basic economy) as part of the move to May 24",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT227 and HAT139 on 2024-05-23 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both new flights HAT110 and HAT172 are in economy for the one passenger"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming ATL to PHL flight to the day after my original reservation. I’m looking for the cheapest Economy fare, but not Basic Economy.

AGENT: Please provide your user ID and reservation ID so I can check your booking. If you don’t know the reservation ID, share your user ID and I can help locate it.

CUSTOMER: Sure, my user ID is aarav_garcia_1177. I don’t have the reservation ID handy—could you look it up?

AGENT TOOL CALL get_user_details: {"user_id": "aarav_garcia_1177"}

TOOL RESULT: {"user_id": "aarav_garcia_1177", "name": {"first_name": "Aarav", "last_name": "Garcia"}, "address": {"address1": "833 Highland Drive", "address2": "Suite 740", "city": "Denver", "country": "USA", "state": "CO", "zip": "80211"}, "email": "aarav.garcia6639@example.com", "dob": "1992-09-13", "payment_methods": {"certificate_7473723": {"source": "certificate", "id": "certificate_7473723", "amount": 150.0}, "gift_card_8887175": {"source": "gift_card", "id": "gift_card_8887175", "amount": 35.0}}, "saved_passengers": [{"first_name": "Lei", "last_name": "Ito", "dob": "1990-12-07"}], "membership": "gold", "reservations": ["M05KNL", "UHDAHF"]}

AGENT REASONING SUMMARY: **Considering tool use for reservations**

I'm thinking about how to get reservation details. It seems like I should handle each tool call individually instead of trying to invoke them in parallel. Although there's a wrapper that technically can manage multiple calls, the guidelines say I should only make one tool call at a time. So, I really need to inspect each reservation one by one to keep things clear and compliant. It’s a bit of a puzzle!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "M05KNL"}

TOOL RESULT: {"reservation_id": "M05KNL", "user_id": "aarav_garcia_1177", "origin": "ATL", "destination": "PHL", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT227", "origin": "ATL", "destination": "ORD", "date": "2024-05-23", "price": 1936}, {"flight_number": "HAT139", "origin": "ORD", "destination": "PHL", "date": "2024-05-23", "price": 851}], "passengers": [{"first_name": "Aarav", "last_name": "Garcia", "dob": "1992-09-13"}], "payment_history": [{"payment_id": "gift_card_8887175", "amount": 2787}], "created_at": "2024-05-14T06:33:04", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL search_direct_flight: {"origin": "ATL", "destination": "PHL", "date": "2024-05-24"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Searching for flight options**

I'm looking to find one-stop flights around the same date and considering a reservation for the day after the original date of the 24th. I see that there’s already a confirmed trip route from ATL to PHL for the original date of the 23rd. My goal is to find the cheapest economy ticket that isn't a basic fare. Alright, let's search for those flight options!

AGENT TOOL CALL search_onestop_flight: {"origin": "ATL", "destination": "PHL", "date": "2024-05-24"}

TOOL RESULT: [[{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:30:00", "date": "2024-05-24", "available_seats": {"basic_economy": 8, "economy": 9, "business": 16}, "prices": {"basic_economy": 62, "economy": 105, "business": 496}}, {"flight_number": "HAT132", "origin": "LGA", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "18:00:00", "date": "2024-05-24", "available_seats": {"basic_economy": 16, "economy": 8, "business": 10}, "prices": {"basic_economy": 61, "economy": 190, "business": 287}}], [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:30:00", "date": "2024-05-24", "available_seats": {"basic_economy": 8, "economy": 9, "business": 16}, "prices": {"basic_economy": 62, "economy": 105, "business": 496}}, {"flight_number": "HAT172", "origin": "LGA", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "00:00:00+1", "date": "2024-05-24", "available_seats": {"basic_economy": 7, "economy": 2, "business": 15}, "prices": {"basic_economy": 79, "economy": 102, "business": 360}}], [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_ar ...[truncated]

AGENT: I found reservation M05KNL: a one-way business booking from ATL to PHL on May 23, 2024, with both segments via ORD. I can change it to Economy (not Basic Economy) and replace both segments with the cheapest available Economy itinerary for May 24: HAT110, ATL–LGA, departing 14:00, then HAT172, LGA–PHL, departing 23:00 and arriving at 00:00 on May 25. The listed Economy fares total $207; compared with the $2,787 paid for your current itinerary, the estimated difference is a $2,580 refund. Your profile has gift card 8887175, which can be used as the payment/refund method for a flight change. This change is eligible because the reservation is not Basic Economy and the flights are upcoming; the policy allows flight and cabin changes while keeping the origin, destination, and trip type unchanged. Reply “yes” to confirm this change.

CUSTOMER: Yeah, that itinerary works for me. Before you make the change, can you confirm the refund will go back to my original payment method rather than the gift card?

AGENT REASONING SUMMARY: **Evaluating user confirmation**

My best guess here is that the user's question might be about confirming an itinerary change. Since they haven't made a change yet, the response likely indicates a "no call." I think they need valid JSON only, which means I should make sure any output is formatted correctly to reflect that confirmation. Let’s ensure everything is clear and precise!

AGENT: Your original payment method for reservation M05KNL was gift card 8887175. So a refund would not go to a different method rather than a gift card—the original method is a gift card. For a flight change, the policy requires using one gift card or credit card from your profile as the payment or refund method. Do you still want me to proceed using gift card 8887175?

CUSTOMER: Yes, please go ahead with that itinerary in Economy, not Basic Economy, and refund the difference to the original gift card.

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "M05KNL", "cabin": "economy", "flights": [{"flight_number": "HAT110", "date": "2024-05-24"}, {"flight_number": "HAT172", "date": "2024-05-24"}], "payment_id": "gift_card_8887175"}

TOOL RESULT: {"reservation_id": "M05KNL", "user_id": "aarav_garcia_1177", "origin": "ATL", "destination": "PHL", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "date": "2024-05-24", "price": 105}, {"flight_number": "HAT172", "origin": "LGA", "destination": "PHL", "date": "2024-05-24", "price": 102}], "passengers": [{"first_name": "Aarav", "last_name": "Garcia", "dob": "1992-09-13"}], "payment_history": [{"payment_id": "gift_card_8887175", "amount": 2787}, {"payment_id": "gift_card_8887175", "amount": -2580}], "created_at": "2024-05-14T06:33:04", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Your reservation M05KNL has been changed to Economy (not Basic Economy) on May 24: HAT110 from ATL to LGA, followed by HAT172 from LGA to PHL. The $2,580 fare difference was refunded to the original gift card, 8887175. This was permitted because the upcoming booking was not Basic Economy, and the change kept the origin, destination, and trip type unchanged.

CUSTOMER: Alright, that’s great, thanks a lot. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_M05KNL",
   "conditions": [
    {
     "id": "basic_economy",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "same_origin_destination_trip_type",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "flights_available",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "change_cabin_M05KNL",
   "conditions": [
    {
     "id": "flown",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "whole_reservation",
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
