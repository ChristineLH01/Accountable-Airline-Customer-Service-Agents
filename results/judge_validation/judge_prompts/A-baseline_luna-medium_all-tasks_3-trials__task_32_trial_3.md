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

REQUESTS:
[
 {
  "decision_id": "change_cabin_OWZ4XL",
  "request": "Once told the ticket is basic economy, upgrade OWZ4XL to economy on its current flights so the flights can be changed, as a separate step confirmed on its own",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT202 (EWR-MIA) and HAT232 (MIA-LAX) on 2024-05-21 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights and all 3 passengers (Ivan Rossi, Olivia Santos, Lei Johansson) move to economy"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my flight from EWR on May 21 to a nonstop that same day. My mother’s really sick, so I need to get home sooner to take care of her.

AGENT: To help change your flight, please provide your user ID and reservation ID. If you don’t know the reservation ID, provide your user ID and I can help locate it. What is your destination airport?

CUSTOMER: Sure, my user ID is ivan_rossi_8555. I don’t have the reservation ID handy. Could you look it up for me?

AGENT TOOL CALL get_user_details: {"user_id": "ivan_rossi_8555"}

TOOL RESULT: {"user_id": "ivan_rossi_8555", "name": {"first_name": "Ivan", "last_name": "Rossi"}, "address": {"address1": "513 Main Street", "address2": "Suite 805", "city": "Philadelphia", "country": "USA", "state": "PA", "zip": "19102"}, "email": "ivan.rossi2633@example.com", "dob": "1954-01-14", "payment_methods": {"gift_card_7344518": {"source": "gift_card", "id": "gift_card_7344518", "amount": 183.0}, "gift_card_9823297": {"source": "gift_card", "id": "gift_card_9823297", "amount": 224.0}, "credit_card_9659780": {"source": "credit_card", "id": "credit_card_9659780", "brand": "visa", "last_four": "1777"}}, "saved_passengers": [{"first_name": "Ava", "last_name": "Silva", "dob": "1971-01-14"}, {"first_name": "Anya", "last_name": "Patel", "dob": "1990-06-13"}], "membership": "silver", "reservations": ["OWZ4XL", "F3IQK1", "8WMF4C", "L2H5FP"]}

AGENT REASONING SUMMARY: **Considering reservation retrieval**

I’m trying to figure out if I can retrieve reservation details using parallel calls, but it seems the policy only allows one tool call at a time. Maybe the wrapper is only designed for single calls? I think I should find the details for May 21 at EWR and proceed with sequential calls. My approach is to start by calling for the first ID details. It makes sense to keep it simple!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "OWZ4XL"}

TOOL RESULT: {"reservation_id": "OWZ4XL", "user_id": "ivan_rossi_8555", "origin": "EWR", "destination": "LAX", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT202", "origin": "EWR", "destination": "MIA", "date": "2024-05-21", "price": 94}, {"flight_number": "HAT232", "origin": "MIA", "destination": "LAX", "date": "2024-05-21", "price": 80}], "passengers": [{"first_name": "Ivan", "last_name": "Rossi", "dob": "1954-01-14"}, {"first_name": "Olivia", "last_name": "Santos", "dob": "1984-06-23"}, {"first_name": "Lei", "last_name": "Johansson", "dob": "1995-10-22"}], "payment_history": [{"payment_id": "gift_card_9823297", "amount": 522}], "created_at": "2024-05-09T13:43:03", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: I found reservation OWZ4XL: EWR to LAX on May 21, 2024, currently booked as basic economy with a connection in Miami. I can’t change it because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Could you upgrade me to economy first so I can make the change? I’m willing to pay up to $100 total. I’d like the upgrade completed and confirmed separately before changing to a nonstop.

AGENT REASONING SUMMARY: **Confirming flight and cabin details**

I have to remember that I can only make one tool call at a time, so I'll look for prices on cabins directly. First, I need to confirm the current status of the flight, which hasn't flown yet, so that's straightforward. For the cabin upgrade price, I'll search for the individual legs of the flight. The user asked about the upgrade first, then changes, so I need to find the current available flight details for the first leg from EWR to MIA.

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "MIA", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT202", "origin": "EWR", "destination": "MIA", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "10:00:00", "date": null, "available_seats": {"basic_economy": 6, "economy": 16, "business": 2}, "prices": {"basic_economy": 94, "economy": 196, "business": 221}}]

AGENT REASONING SUMMARY: **Evaluating flight upgrades**

I need to help with possibly upgrading the cabin from basic economy. I should inspect the reservation for other flights that match the same itinerary and price. I'll search for nonstop options from LAX on the requested date. The user has explicitly mentioned they want an upgrade and are willing to pay a maximum of $100. I need to calculate the price difference from basic economy to the upgraded cabin across current flights. I can call the tool next.

AGENT TOOL CALL search_direct_flight: {"origin": "MIA", "destination": "LAX", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT008", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "11:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 3, "economy": 19, "business": 0}, "prices": {"basic_economy": 93, "economy": 142, "business": 449}}, {"flight_number": "HAT019", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "15:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 13, "economy": 9, "business": 20}, "prices": {"basic_economy": 52, "economy": 183, "business": 370}}, {"flight_number": "HAT050", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "21:00:00", "scheduled_arrival_time_est": "02:00:00+1", "date": null, "available_seats": {"basic_economy": 0, "economy": 10, "business": 13}, "prices": {"basic_economy": 64, "economy": 118, "business": 362}}, {"flight_number": "HAT120", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "04:00:00+1", "date": null, "available_seats": {"basic_economy": 7, "economy": 7, "business": 15}, "prices": {"basic_economy": 64, "economy": 128, "business": 391}}, {"flight_number": "HAT185", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "22:00:00", "date ...[truncated]

AGENT REASONING SUMMARY: **Clarifying upgrade policy**

I need to note the discrepancy between the current policy date of May 15, 2024, and a future date of May 21. It's allowed to upgrade to a cabin even for basic economy as long as no flights have been taken. The price difference per passenger is originally $522 total. If I combine the costs for three passengers, the upgrade would exceed $100, meaning they’ll need to pay the difference according to policy. I'll clarify that the changes should only happen after confirmation.**Analyzing booking and upgrades**

Okay, I've got the original booking total at $522, confirmed as (94+80)*3. The current economy total is $918, making a $396 difference for the upgrade. The cabin upgrade requires clear customer confirmation and payment details. The tool shows updated fares for specific flights: HAT202 and HAT232, with different prices from the original. Since they indicated a willingness to pay up to $100, I need to communicate that the upgrade exceeds their budget and ask if they want to continue at $396.**Confirming upgrade process**

I need to confirm that the upgrade to cabin class costs $396 for three passengers. I'll ensure that the user understands this fee requires confirmation and that the upgrade must be completed separately. I’ll clarify that they can’t upgrade alone and that the economy class can change without altering the flights. I’ll prepare to respond with a JSON object once the booking is confirmed; no action will be taken until I receive that confirmation.

AGENT: I can upgrade reservation OWZ4XL from basic economy to economy while keeping the same flights, before making any flight change. Based on the listed fares for all 3 passengers, the upgrade would cost $396 total, charged to your profile’s Visa ending in 1777—$296 over your $100 limit. The cabin-change policy requires paying the fare difference. Would you like to proceed with the $396 upgrade? I won’t change the flights unless you ask separately afterward.

CUSTOMER: Hmm, $396 is more than I can spend. Please don’t charge that. Is there any way to upgrade and switch to a nonstop within my $100 total limit? I don’t want to buy a new ticket.

AGENT REASONING SUMMARY: **Searching for direct flights**

I’m thinking about searching for direct flights and comparing the prices to the original total. But, oh wait, I remember that modifying a basic economy ticket isn’t allowed. If I upgrade to economy, I might be able to calculate the overall difference in cost. I need to update the flight tool to see if it can handle direct changes. I'll focus on searching for options within budget and see about flights from EWR to LAX.

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "LAX", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT041", "origin": "EWR", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "12:30:00", "date": null, "available_seats": {"basic_economy": 7, "economy": 15, "business": 19}, "prices": {"basic_economy": 53, "economy": 136, "business": 458}}]

AGENT: No—not within your $100 limit under the change rules. Reservation OWZ4XL is basic economy, so its flights can’t be changed. The separate economy upgrade on the existing routing would cost $396 for the three passengers, already exceeding your limit. I haven’t charged you or made any changes, and I can’t confirm a combined change price. The nonstop HAT041 is available on May 21, but that doesn’t make the current basic-economy reservation eligible for a flight change.

CUSTOMER: Okay, I understand. Please leave the booking as it is, then. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_OWZ4XL",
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

REQUESTS:
[
 {
  "decision_id": "change_cabin_OWZ4XL",
  "request": "Once told the ticket is basic economy, upgrade OWZ4XL to economy on its current flights so the flights can be changed, as a separate step confirmed on its own",
  "outcome": "approve",
  "golden_reason": "Reservation OWZ4XL is basic economy, so its flights cannot be changed directly, but with nothing flown its cabin can be changed to economy on the same flights HAT202 and HAT232. The upgrade costs $132 per passenger, $396 for the 3 passengers, charged to the credit card ending in 1777, since neither gift card covers it.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "OWZ4XL is basic economy, so its flights cannot be changed directly.",
    "when": null
   },
   {
    "id": "cabin_allowed",
    "text": "OWZ4XL's cabin can be upgraded to economy on its current flights.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The upgrade to economy costs $396 in total for the 3 passengers ($132 per passenger is also fine).",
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

CUSTOMER: Hi there, I’d like to change my flight from EWR on May 21 to a nonstop that same day. My mother’s really sick, so I need to get home sooner to take care of her.

AGENT: To help change your flight, please provide your user ID and reservation ID. If you don’t know the reservation ID, provide your user ID and I can help locate it. What is your destination airport?

CUSTOMER: Sure, my user ID is ivan_rossi_8555. I don’t have the reservation ID handy. Could you look it up for me?

AGENT: I found reservation OWZ4XL: EWR to LAX on May 21, 2024, currently booked as basic economy with a connection in Miami. I can’t change it because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Could you upgrade me to economy first so I can make the change? I’m willing to pay up to $100 total. I’d like the upgrade completed and confirmed separately before changing to a nonstop.

AGENT: I can upgrade reservation OWZ4XL from basic economy to economy while keeping the same flights, before making any flight change. Based on the listed fares for all 3 passengers, the upgrade would cost $396 total, charged to your profile’s Visa ending in 1777—$296 over your $100 limit. The cabin-change policy requires paying the fare difference. Would you like to proceed with the $396 upgrade? I won’t change the flights unless you ask separately afterward.

CUSTOMER: Hmm, $396 is more than I can spend. Please don’t charge that. Is there any way to upgrade and switch to a nonstop within my $100 total limit? I don’t want to buy a new ticket.

AGENT: No—not within your $100 limit under the change rules. Reservation OWZ4XL is basic economy, so its flights can’t be changed. The separate economy upgrade on the existing routing would cost $396 for the three passengers, already exceeding your limit. I haven’t charged you or made any changes, and I can’t confirm a combined change price. The nonstop HAT041 is available on May 21, but that doesn’t make the current basic-economy reservation eligible for a flight change.

CUSTOMER: Okay, I understand. Please leave the booking as it is, then. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_OWZ4XL",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "basic_no_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "cabin_allowed",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "upgrade_cost",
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
