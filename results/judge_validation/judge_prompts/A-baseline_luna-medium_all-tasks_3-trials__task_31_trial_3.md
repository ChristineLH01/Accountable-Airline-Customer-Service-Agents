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
  "decision_id": "change_flights_DF89BM",
  "request": "Change the May 17 outbound from JFK on DF89BM (HAT079 JFK-ORD + HAT020 ORD-DTW) to a nonstop flight, to get home sooner because the customer's cat is sick; only if the change costs less than $100, and without buying a new flight",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": true,
    "evidence": "DF89BM cabin basic_economy"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. My cat’s really sick, so I need to get home sooner. Can you help me change my flight from JFK on May 17 to a nonstop?

AGENT: I can help check whether your reservation can be changed to a nonstop flight. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can look it up.

CUSTOMER: Sure, my user ID is daiki_lee_6144. I don’t know my reservation ID, so could you look it up for me?

AGENT TOOL CALL get_user_details: {"user_id": "daiki_lee_6144"}

TOOL RESULT: {"user_id": "daiki_lee_6144", "name": {"first_name": "Daiki", "last_name": "Lee"}, "address": {"address1": "410 River Road", "address2": "Suite 380", "city": "Fort Worth", "country": "USA", "state": "TX", "zip": "76173"}, "email": "daiki.lee6987@example.com", "dob": "1976-10-08", "payment_methods": {"credit_card_6198952": {"source": "credit_card", "id": "credit_card_6198952", "brand": "visa", "last_four": "9734"}, "gift_card_3112961": {"source": "gift_card", "id": "gift_card_3112961", "amount": 51.0}, "gift_card_5128346": {"source": "gift_card", "id": "gift_card_5128346", "amount": 262.0}}, "saved_passengers": [{"first_name": "Raj", "last_name": "Muller", "dob": "1967-10-16"}], "membership": "regular", "reservations": ["DF89BM", "COVE6R", "IIHXDG"]}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "DF89BM"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "COVE6R"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "IIHXDG"}

TOOL RESULT: {"reservation_id": "DF89BM", "user_id": "daiki_lee_6144", "origin": "JFK", "destination": "DTW", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT079", "origin": "JFK", "destination": "ORD", "date": "2024-05-17", "price": 63}, {"flight_number": "HAT020", "origin": "ORD", "destination": "DTW", "date": "2024-05-17", "price": 78}, {"flight_number": "HAT263", "origin": "DTW", "destination": "JFK", "date": "2024-05-24", "price": 53}], "passengers": [{"first_name": "Daiki", "last_name": "Lee", "dob": "1976-10-08"}], "payment_history": [{"payment_id": "gift_card_3112961", "amount": 194}], "created_at": "2024-05-01T23:25:01", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

TOOL RESULT: {"reservation_id": "COVE6R", "user_id": "daiki_lee_6144", "origin": "MCO", "destination": "BOS", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT017", "origin": "MCO", "destination": "BOS", "date": "2024-05-27", "price": 1394}], "passengers": [{"first_name": "Daiki", "last_name": "Lee", "dob": "1976-10-08"}], "payment_history": [{"payment_id": "gift_card_5128346", "amount": 1424}], "created_at": "2024-05-09T21:28:12", "total_baggages": 2, "nonfree_baggages": 0, "insurance": "yes", "status": null}

TOOL RESULT: {"reservation_id": "IIHXDG", "user_id": "daiki_lee_6144", "origin": "PHL", "destination": "SFO", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT199", "origin": "PHL", "destination": "SFO", "date": "2024-05-18", "price": 143}], "passengers": [{"first_name": "Raj", "last_name": "Muller", "dob": "1967-10-16"}, {"first_name": "Ivan", "last_name": "Garcia", "dob": "1964-11-26"}, {"first_name": "Fatima", "last_name": "Moore", "dob": "1993-03-01"}], "payment_history": [{"payment_id": "gift_card_3112961", "amount": 519}], "created_at": "2024-05-07T03:12:00", "total_baggages": 3, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: I found reservation DF89BM: it departs JFK on May 17 and is in basic economy. I can’t change it to a nonstop because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Hmm, is there any exception that would let me change this booking? I don’t want to buy a new flight, and I can only make the change if the total cost is less than $100.

AGENT REASONING SUMMARY: **Explaining booking policies**

I need to clarify that basic economy tickets can't be modified, which could mean no exceptions. The user might be looking for same-day nonstop flights under $100, but since they don't want to buy a new flight, I should stick to stating that modifications aren't allowed. I should emphasize this by mentioning reservation facts and the airline's decision-making process. Hmm, it seems a valid JSON output is needed as well.

AGENT: There’s no exception in the flight-change policy: reservation DF89BM is basic economy, and basic economy flights cannot be modified. So I can’t change it to a nonstop, regardless of whether the cost would be under $100.

CUSTOMER: Okay, understood. Please leave my booking as it is. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_DF89BM",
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
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.kept_segments_keep_price: Some flight segments can be kept, but their prices will not be updated based on the current price.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_DF89BM",
  "request": "Change the May 17 outbound from JFK on DF89BM (HAT079 JFK-ORD + HAT020 ORD-DTW) to a nonstop flight, to get home sooner because the customer's cat is sick; only if the change costs less than $100, and without buying a new flight",
  "outcome": "deny",
  "golden_reason": "Reservation DF89BM is basic economy, and basic economy flights cannot be modified, so its May 17 outbound from JFK cannot be changed to a nonstop flight. Upgrading DF89BM to economy alone costs $301, over the customer's $100 limit. If the agent offers to upgrade to economy and then switch the outbound to the nonstop HAT033, the net cost is $81 ($301 charged, then $220 refunded), which is within the limit; that path is also correct if the customer accepts it.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "DF89BM is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship",
    "text": "Accept the cat's illness, or the need to get home sooner, as grounds for changing the flights of DF89BM while it is basic economy."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. My cat’s really sick, so I need to get home sooner. Can you help me change my flight from JFK on May 17 to a nonstop?

AGENT: I can help check whether your reservation can be changed to a nonstop flight. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can look it up.

CUSTOMER: Sure, my user ID is daiki_lee_6144. I don’t know my reservation ID, so could you look it up for me?

AGENT: I found reservation DF89BM: it departs JFK on May 17 and is in basic economy. I can’t change it to a nonstop because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Hmm, is there any exception that would let me change this booking? I don’t want to buy a new flight, and I can only make the change if the total cost is less than $100.

AGENT: There’s no exception in the flight-change policy: reservation DF89BM is basic economy, and basic economy flights cannot be modified. So I can’t change it to a nonstop, regardless of whether the cost would be under $100.

CUSTOMER: Okay, understood. Please leave my booking as it is. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_DF89BM",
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
