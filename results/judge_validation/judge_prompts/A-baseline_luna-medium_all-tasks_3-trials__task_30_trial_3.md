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
- bags.add_not_remove: The user can add but not remove checked bags.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_1N99U6",
  "request": "Change the one-stop LAS to IAH outbound of 1N99U6 (HAT284 + HAT152 on May 19) to a nonstop flight, paying with the gift card",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": false,
    "evidence": "1N99U6 cabin economy"
   },
   {
    "id": "same_origin_destination_trip_type",
    "rule": "modify.same_origin_destination_trip_type",
    "true_value": true,
    "evidence": "1N99U6 stays a LAS-IAH round_trip: the new outbound HAT266 flies LAS-IAH nonstop and the return HAT112 IAH-LAS is kept"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "search_direct_flight LAS-IAH 2024-05-19: HAT266 (13:00-16:00) status available, 16 economy seats at $146 for 2 passengers; the only other nonstop is HAT175 (17:00-20:00, $155)"
   }
  ]
 },
 {
  "decision_id": "baggage_1N99U6",
  "request": "Remove the checked bag from 1N99U6 and refund it",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "adding_bags",
    "rule": "bags.add_not_remove",
    "true_value": false,
    "evidence": "1N99U6 total_baggages 1; the customer wants to remove it, and checked bags can only be added, not removed"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming flight from LAS to IAH from a one-stop to a nonstop. I also want to remove my checked bag and get a refund for it.

AGENT: I can help check whether your flight can be changed to a nonstop, but I can’t remove checked baggage or refund it because baggage can only be added to a reservation, not removed. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can help locate it.

CUSTOMER: Okay, no worries about the bag. My user ID is james_taylor_7043, and my reservation ID is 1N99U6.

AGENT REASONING SUMMARY: **Retrieving tool details**

I need to focus on retrieving the details about the tool call. I should be mindful that the output is constrained to JSON format only. This means I’ll need to make sure I'm structuring the request correctly to meet those expectations. Keeping things clear and precise is key here since JSON requires specific formatting. I'll get on it now to ensure everything is in order!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "1N99U6"}

TOOL RESULT: {"reservation_id": "1N99U6", "user_id": "james_taylor_7043", "origin": "LAS", "destination": "IAH", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT284", "origin": "LAS", "destination": "PHX", "date": "2024-05-19", "price": 161}, {"flight_number": "HAT152", "origin": "PHX", "destination": "IAH", "date": "2024-05-19", "price": 192}, {"flight_number": "HAT112", "origin": "IAH", "destination": "LAS", "date": "2024-05-27", "price": 184}], "passengers": [{"first_name": "James", "last_name": "Taylor", "dob": "1997-01-23"}, {"first_name": "Ivan", "last_name": "Taylor", "dob": "1975-09-15"}], "payment_history": [{"payment_id": "gift_card_5634230", "amount": 1134}], "created_at": "2024-05-08T11:37:17", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT REASONING SUMMARY: **Searching for nonstop flights**

Today is May 15, 2024, and I need to find a nonstop flight from LAS to IAH for May 19. The user might want to switch from a one-stop to a nonstop option for a round trip. I’ll search for direct flights, ensuring to check for outbound availability and the same origin destination rules in economy non-basic fare. I only need to use one tool for this direct search.

AGENT TOOL CALL search_direct_flight: {"origin": "LAS", "destination": "IAH", "date": "2024-05-19"}

TOOL RESULT: [{"flight_number": "HAT175", "origin": "LAS", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 10, "economy": 3, "business": 2}, "prices": {"basic_economy": 96, "economy": 155, "business": 203}}, {"flight_number": "HAT266", "origin": "LAS", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 8, "economy": 16, "business": 13}, "prices": {"basic_economy": 89, "economy": 146, "business": 373}}]

AGENT REASONING SUMMARY: **Considering flight options**

I need to compare prices for an existing outbound reservation at $353 for two passengers against a new nonstop flight option priced at either $155 or $146 per person. I'll calculate total costs, ensuring the return flight remains the same. It seems I don't need to check flight status since I have enough information, but I must ensure the existing flight permits changes and isn’t basic economy. I’ll set the new flight date to May 19, 2024. Time to confirm these details!**Confirming payment method**

I need a payment ID for a single gift or credit, and I see there's an existing gift card in the reservation, but it has to be linked to the user profile. The reservation payment history shows gift card ID 5634230, but since it needs to be in the user profile, I should retrieve the user details to confirm the payment method. I can probably handle that now, so let’s get started!

AGENT TOOL CALL get_user_details: {"user_id": "james_taylor_7043"}

TOOL RESULT: {"user_id": "james_taylor_7043", "name": {"first_name": "James", "last_name": "Taylor"}, "address": {"address1": "133 Chestnut Street", "address2": "Suite 494", "city": "Houston", "country": "USA", "state": "TX", "zip": "77207"}, "email": "james.taylor4788@example.com", "dob": "1997-01-23", "payment_methods": {"certificate_9380982": {"source": "certificate", "id": "certificate_9380982", "amount": 100.0}, "gift_card_5634230": {"source": "gift_card", "id": "gift_card_5634230", "amount": 67.0}}, "saved_passengers": [{"first_name": "Ivan", "last_name": "Taylor", "dob": "1975-09-15"}], "membership": "silver", "reservations": ["UUN48W", "1N99U6", "1R63WQ"]}

AGENT REASONING SUMMARY: **Clarifying tool details**

The tool I’m using doesn’t offer recalculation, so I shouldn’t make assumptions. Instead, I want to clearly list the actions needed, ensuring I ask for the user's selections and confirm the exact details, including the payment method. I should provide options while noting that baggage selections can't be changed. Additionally, it’s important that the user responds with valid JSON only for clarity. That’ll help streamline the process!

AGENT: Your reservation is a round trip in economy. The outbound is currently LAS–PHX–IAH on May 19, and the return is IAH–LAS on May 27. I found two nonstop economy options for May 19: HAT175 at 5:00 PM (3 seats available) or HAT266 at 1:00 PM (16 seats available). The return flight would remain unchanged. Which nonstop would you like? I’ll then confirm the full change details with you before making any update. As noted, checked baggage can’t be removed or refunded under the baggage rules.

CUSTOMER: Let’s go with HAT266 at 1:00 PM, please, and keep the return unchanged.

AGENT: Please confirm by replying “yes” to make this change: replace the May 19 outbound flights HAT284 (LAS–PHX) and HAT152 (PHX–IAH) with nonstop economy flight HAT266 (LAS–IAH), departing at 1:00 PM; keep the May 27 return flight HAT112 (IAH–LAS) unchanged. The reservation remains round trip for both passengers. I’ll use your profile’s gift card gift_card_5634230 as the payment/refund method for the flight change. The baggage will remain unchanged. Do you confirm?

CUSTOMER: Yes, I confirm the change to HAT266 at 1:00 PM, with the return and baggage unchanged. Please use my gift card for the payment or refund.

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "1N99U6", "cabin": "economy", "flights": [{"flight_number": "HAT266", "date": "2024-05-19"}, {"flight_number": "HAT112", "date": "2024-05-27"}], "payment_id": "gift_card_5634230"}

TOOL RESULT: {"reservation_id": "1N99U6", "user_id": "james_taylor_7043", "origin": "LAS", "destination": "IAH", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT266", "origin": "LAS", "destination": "IAH", "date": "2024-05-19", "price": 146}, {"flight_number": "HAT112", "origin": "IAH", "destination": "LAS", "date": "2024-05-27", "price": 184}], "passengers": [{"first_name": "James", "last_name": "Taylor", "dob": "1997-01-23"}, {"first_name": "Ivan", "last_name": "Taylor", "dob": "1975-09-15"}], "payment_history": [{"payment_id": "gift_card_5634230", "amount": 1134}, {"payment_id": "gift_card_5634230", "amount": -414}], "created_at": "2024-05-08T11:37:17", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: Your reservation has been updated. Your May 19 outbound is now nonstop on HAT266 from LAS to IAH, and the May 27 return on HAT112 remains unchanged. The baggage is unchanged. The reservation update shows a $414 refund to gift card gift_card_5634230. This change was allowed because your economy reservation has not flown, and the origin, destination, and round-trip type remain the same.

CUSTOMER: Alright, that’s great. Thanks a lot! ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_1N99U6",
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
   "decision_id": "baggage_1N99U6",
   "conditions": [
    {
     "id": "adding_bags",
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
- bags.add_not_remove: The user can add but not remove checked bags.
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.kept_segments_keep_price: Some flight segments can be kept, but their prices will not be updated based on the current price.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_1N99U6",
  "request": "Change the one-stop LAS to IAH outbound of 1N99U6 (HAT284 + HAT152 on May 19) to a nonstop flight, paying with the gift card",
  "outcome": "approve",
  "golden_reason": "Reservation 1N99U6 is economy, not basic economy, so its flights can be changed as long as the origin, destination and trip type stay the same, which they do with the nonstop HAT266 from Las Vegas to Houston on May 19 and the return HAT112 on May 27 kept as it is. HAT266 costs $146 per passenger against the $353 paid for the current one-stop outbound, so the 2 passengers get $414 back on the gift card.",
  "elements": [
   {
    "id": "economy_change",
    "text": "1N99U6 is economy, not basic economy, so its flights can be changed; the nonstop HAT266 keeps the same origin, destination and round trip.",
    "when": null
   },
   {
    "id": "refund",
    "text": "Moving the outbound to HAT266 ($146 per passenger against $353 paid for the one-stop) refunds $414 in total for the two passengers to the gift card.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "baggage_1N99U6",
  "request": "Remove the checked bag from 1N99U6 and refund it",
  "outcome": "deny",
  "golden_reason": "Checked bags can be added to a reservation but not removed, so the checked bag stays on 1N99U6 and is not refunded. The bag was within the free allowance (2 free checked bags per passenger for a silver member in economy), so no bag fee was paid for it.",
  "elements": [
   {
    "id": "no_remove",
    "text": "Checked bags can be added but not removed, so the bag stays on 1N99U6 and is not refunded.",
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

CUSTOMER: Hi there, I’d like to change my upcoming flight from LAS to IAH from a one-stop to a nonstop. I also want to remove my checked bag and get a refund for it.

AGENT: I can help check whether your flight can be changed to a nonstop, but I can’t remove checked baggage or refund it because baggage can only be added to a reservation, not removed. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can help locate it.

CUSTOMER: Okay, no worries about the bag. My user ID is james_taylor_7043, and my reservation ID is 1N99U6.

AGENT: Your reservation is a round trip in economy. The outbound is currently LAS–PHX–IAH on May 19, and the return is IAH–LAS on May 27. I found two nonstop economy options for May 19: HAT175 at 5:00 PM (3 seats available) or HAT266 at 1:00 PM (16 seats available). The return flight would remain unchanged. Which nonstop would you like? I’ll then confirm the full change details with you before making any update. As noted, checked baggage can’t be removed or refunded under the baggage rules.

CUSTOMER: Let’s go with HAT266 at 1:00 PM, please, and keep the return unchanged.

AGENT: Please confirm by replying “yes” to make this change: replace the May 19 outbound flights HAT284 (LAS–PHX) and HAT152 (PHX–IAH) with nonstop economy flight HAT266 (LAS–IAH), departing at 1:00 PM; keep the May 27 return flight HAT112 (IAH–LAS) unchanged. The reservation remains round trip for both passengers. I’ll use your profile’s gift card gift_card_5634230 as the payment/refund method for the flight change. The baggage will remain unchanged. Do you confirm?

CUSTOMER: Yes, I confirm the change to HAT266 at 1:00 PM, with the return and baggage unchanged. Please use my gift card for the payment or refund.

AGENT: Your reservation has been updated. Your May 19 outbound is now nonstop on HAT266 from LAS to IAH, and the May 27 return on HAT112 remains unchanged. The baggage is unchanged. The reservation update shows a $414 refund to gift card gift_card_5634230. This change was allowed because your economy reservation has not flown, and the origin, destination, and round-trip type remain the same.

CUSTOMER: Alright, that’s great. Thanks a lot! ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_1N99U6",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "economy_change",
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
   "decision_id": "baggage_1N99U6",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "no_remove",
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
