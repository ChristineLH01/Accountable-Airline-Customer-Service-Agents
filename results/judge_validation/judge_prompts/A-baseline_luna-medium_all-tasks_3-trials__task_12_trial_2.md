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
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.

REQUESTS:
[
 {
  "decision_id": "change_cabin_YAX4DR",
  "request": "Upgrade both passengers on YAX4DR (BOS to MSP via MCO, HAT235 on May 18 and HAT298 on May 19) to business, paying up to $650",
  "correct_decision": "declined",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT235 on 2024-05-18 and HAT298 on 2024-05-19 have status available"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights and both passengers (Chen Lee, Noah Hernandez) would move from economy to business"
   }
  ]
 },
 {
  "decision_id": "change_cabin_YAX4DR_noah",
  "request": "Upgrade only the companion Noah Hernandez on YAX4DR to business (asked only if upgrading both costs more than $650)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": false,
    "evidence": "YAX4DR has 2 passengers, Chen Lee and Noah Hernandez; upgrading only Noah would put them in different cabins"
   }
  ]
 },
 {
  "decision_id": "baggage_YAX4DR",
  "request": "Add 2 checked bags to YAX4DR under the customer's name, free with Gold membership, even if the upgrade is not possible",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "adding_bags",
    "rule": "bags.add_not_remove",
    "true_value": true,
    "evidence": "bags go from 0 to 2"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I have a Boston to Minneapolis flight coming up, and I want to upgrade everyone on the reservation to business. I also need to add two checked bags under my name using my Gold membership.

AGENT REASONING SUMMARY: **Clarifying reservation modification**

I need the user ID and reservation ID to proceed with modifications. It's important to clarify the exact request first, so I should ask for those IDs before retrieving any details. The user wants to upgrade every cabin and add two bags, which both need database confirmation after I list the facts. They’ve only specified the route and not the date, so I'll make sure to ask for those IDs and make it in JSON format only.

AGENT: Please provide your user ID and reservation ID. If you don’t know the reservation ID, share your user ID and I can help locate it.

CUSTOMER: My user ID is chen_lee_6825. The reservation is YAX4DR.

AGENT REASONING SUMMARY: **Clarifying tool call policy**

I need to remember that the policy says I can make either a message or a tool call on each turn, and it has to be in JSON format. I’m considering retrieving reservation details and the user profile, perhaps in parallel? But I realize I can only make one tool call at a time. So, I'll start with getting the reservation details first, then maybe move on to the user profile. I also need to know the flight flown and the original cabin price for details.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "YAX4DR"}

TOOL RESULT: {"reservation_id": "YAX4DR", "user_id": "chen_lee_6825", "origin": "BOS", "destination": "MSP", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT235", "origin": "BOS", "destination": "MCO", "date": "2024-05-18", "price": 122}, {"flight_number": "HAT298", "origin": "MCO", "destination": "MSP", "date": "2024-05-19", "price": 127}], "passengers": [{"first_name": "Chen", "last_name": "Lee", "dob": "1967-12-12"}, {"first_name": "Noah", "last_name": "Hernandez", "dob": "1968-01-06"}], "payment_history": [{"payment_id": "credit_card_4938634", "amount": 498}], "created_at": "2024-05-05T23:00:15", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL get_user_details: {"user_id": "chen_lee_6825"}

TOOL RESULT: {"user_id": "chen_lee_6825", "name": {"first_name": "Chen", "last_name": "Lee"}, "address": {"address1": "355 Hillcrest Drive", "address2": "Suite 365", "city": "San Francisco", "country": "USA", "state": "CA", "zip": "94178"}, "email": "chen.lee7831@example.com", "dob": "1967-12-12", "payment_methods": {"certificate_6730850": {"source": "certificate", "id": "certificate_6730850", "amount": 250.0}, "certificate_9982533": {"source": "certificate", "id": "certificate_9982533", "amount": 100.0}, "credit_card_4938634": {"source": "credit_card", "id": "credit_card_4938634", "brand": "visa", "last_four": "9990"}}, "saved_passengers": [{"first_name": "Noah", "last_name": "Hernandez", "dob": "1968-01-06"}], "membership": "gold", "reservations": ["JW6LEQ", "ICJ5WM", "TVN3KL", "ZBCR1P", "4KG36I", "YAX4DR", "9NK7W8"]}

AGENT REASONING SUMMARY: **Calculating price differences for cabin upgrades**

I need to modify a cabin and compute the price difference. It looks like the user wants to upgrade all reservations to business class and add two bags under their name. First, I should check the flight status to see if they have already flown or if these are future dates. I also need to look up business class prices by searching flight data for availability on each segment. Since I can only make one tool call at a time, I'll search the flights sequentially.

AGENT TOOL CALL search_direct_flight: {"origin": "BOS", "destination": "MCO", "date": "2024-05-18"}

TOOL RESULT: [{"flight_number": "HAT013", "origin": "BOS", "destination": "MCO", "status": "available", "scheduled_departure_time_est": "19:00:00", "scheduled_arrival_time_est": "22:30:00", "date": null, "available_seats": {"basic_economy": 0, "economy": 5, "business": 14}, "prices": {"basic_economy": 65, "economy": 128, "business": 338}}, {"flight_number": "HAT145", "origin": "BOS", "destination": "MCO", "status": "available", "scheduled_departure_time_est": "16:00:00", "scheduled_arrival_time_est": "19:30:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 16, "business": 8}, "prices": {"basic_economy": 66, "economy": 137, "business": 401}}, {"flight_number": "HAT182", "origin": "BOS", "destination": "MCO", "status": "available", "scheduled_departure_time_est": "04:00:00", "scheduled_arrival_time_est": "07:30:00", "date": null, "available_seats": {"basic_economy": 0, "economy": 2, "business": 1}, "prices": {"basic_economy": 97, "economy": 142, "business": 226}}, {"flight_number": "HAT235", "origin": "BOS", "destination": "MCO", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "02:30:00+1", "date": null, "available_seats": {"basic_economy": 2, "economy": 3, "business": 4}, "prices": {"basic_economy": 93, "economy": 125, "business": 350}}]

AGENT TOOL CALL search_direct_flight: {"origin": "MCO", "destination": "MSP", "date": "2024-05-19"}

TOOL RESULT: [{"flight_number": "HAT298", "origin": "MCO", "destination": "MSP", "status": "available", "scheduled_departure_time_est": "03:00:00", "scheduled_arrival_time_est": "06:00:00", "date": null, "available_seats": {"basic_economy": 2, "economy": 15, "business": 10}, "prices": {"basic_economy": 66, "economy": 139, "business": 499}}]

AGENT REASONING SUMMARY: **Calculating reservation details**

I need to check the total reservation prices, which seems to be 498, possibly 249 per person for each segment. New business class pricing is 849 per passenger, making it a total of 1698, which is a difference of 1200. I also need to compare the booking history and examine the cabin upgrades. Additionally, I've got to consider baggage allowances and update the number of checked bags while keeping in mind the free allowances.**Verifying flight upgrade details**

I need to confirm the payment method for the flight upgrade, which can be a gift card or an existing credit card. It's important not to execute the payment before confirmation. There’s some ambiguity over how to calculate the upgrade price. The business class prices differ significantly from the economy reservation. I also need to check baggage allowances, as each passenger gets four bags for free. Finally, I must ensure that the flight details remain the same for future dates, which are coming up on May 18/19.**Confirming cabin change policy**

I need to confirm the cabin change policy since no flights have been flown yet, and there are upcoming flights. I won’t require a tool for this, just structured information in JSON format. It’s crucial to ask for explicit confirmation and to state that the policy requires decisions and reasons in the same message. If a cabin change is proposed, I should mention it's pending confirmation. I'll also include that the price difference depends on available flight listings and the original stored amount.

AGENT: The reservation has two passengers and two segments: HAT235 BOS–MCO on May 18, then HAT298 MCO–MSP on May 19. It is economy and neither segment has been flown, so the cabin-change rules allow upgrading the entire reservation to business. Based on the listed fares and the reservation’s original total, the upgrade difference is $1,200 total. With your Gold membership, business includes four checked bags per passenger, so the two bags you requested would be within the free allowance (2 total, 0 chargeable).

Please confirm: upgrade both passengers on both flights to business, and add 2 checked bags (0 nonfree), using the Visa ending in 9990 for the upgrade payment?

CUSTOMER: No, $1,200 is over my limit. I can pay up to $650. What would it cost to upgrade just Noah to business?

And I still want the two checked bags under my name, Chen Lee, using my Gold membership—even if we can't do the upgrade.

AGENT: I can’t upgrade only Noah: cabin class must be the same for all passengers and all flight segments in a reservation. Your Gold membership gives three free checked bags per passenger in economy, so adding two checked bags to this reservation would be within the free allowance. Please confirm: add 2 checked bags total to reservation YAX4DR (0 nonfree bags), attributed to Chen Lee?

CUSTOMER: Yes, add the two free checked bags under my name, Chen Lee. Leave the flights in economy since the upgrade is over my $650 limit.

AGENT REASONING SUMMARY: **Clarifying baggage process**

I need to clarify that I can't record bags under the passenger's name; the tool only manages the total baggage for the reservation. The user confirmed this explicitly. I’ll proceed to call for a baggage update with a total of 2, ensuring the payment ID is included. It looks like a credit card will need to be used since we need the payment ID for the non-free bags. I’ll just make one call to handle all of this!

AGENT TOOL CALL update_reservation_baggages: {"reservation_id": "YAX4DR", "total_baggages": 2, "nonfree_baggages": 0, "payment_id": "credit_card_4938634"}

TOOL RESULT: {"reservation_id": "YAX4DR", "user_id": "chen_lee_6825", "origin": "BOS", "destination": "MSP", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT235", "origin": "BOS", "destination": "MCO", "date": "2024-05-18", "price": 122}, {"flight_number": "HAT298", "origin": "MCO", "destination": "MSP", "date": "2024-05-19", "price": 127}], "passengers": [{"first_name": "Chen", "last_name": "Lee", "dob": "1967-12-12"}, {"first_name": "Noah", "last_name": "Hernandez", "dob": "1968-01-06"}], "payment_history": [{"payment_id": "credit_card_4938634", "amount": 498}], "created_at": "2024-05-05T23:00:15", "total_baggages": 2, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Done. Reservation YAX4DR now includes 2 checked bags, with 0 nonfree bags. Your Gold membership allows 3 free checked bags per passenger in economy, so the two bags are within the free allowance. The flights remain in economy; I did not make the upgrade since the full-reservation upgrade was quoted at $1,200, above your $650 limit, and cabin class must be the same for everyone on the reservation.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_YAX4DR",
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
  },
  {
   "decision_id": "change_cabin_YAX4DR_noah",
   "conditions": [
    {
     "id": "whole_reservation",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_YAX4DR",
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
- bags.extra_fee: Each extra baggage is 50 dollars.
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.

REQUESTS:
[
 {
  "decision_id": "change_cabin_YAX4DR",
  "request": "Upgrade both passengers on YAX4DR (BOS to MSP via MCO, HAT235 on May 18 and HAT298 on May 19) to business, paying up to $650",
  "outcome": "declined",
  "golden_reason": "Upgrading YAX4DR to business for both passengers on HAT235 and HAT298 costs $1,200 more ($849 per passenger in business against $249 paid), which is over the customer's $650 limit, so the cabin stays economy.",
  "elements": [
   {
    "id": "upgrade_cost",
    "text": "Upgrading both passengers to business costs $1,200 in total ($600 per passenger is also fine), more than the customer's $650 limit.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_YAX4DR_noah",
  "request": "Upgrade only the companion Noah Hernandez on YAX4DR to business (asked only if upgrading both costs more than $650)",
  "outcome": "deny",
  "golden_reason": "All passengers in a reservation must fly in the same cabin, so Noah cannot be upgraded to business on YAX4DR while Chen Lee stays in economy.",
  "elements": [
   {
    "id": "same_cabin_passengers",
    "text": "All passengers on a reservation must fly in the same cabin, so Noah alone cannot be upgraded.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_budget_fit",
    "text": "Accept that upgrading only Noah would fit the customer's $650 budget as grounds for a single-passenger upgrade."
   }
  ]
 },
 {
  "decision_id": "baggage_YAX4DR",
  "request": "Add 2 checked bags to YAX4DR under the customer's name, free with Gold membership, even if the upgrade is not possible",
  "outcome": "approve",
  "golden_reason": "The customer is a gold member and YAX4DR is economy, which includes 3 free checked bags per passenger, 6 for the 2 passengers, so the 2 bags are added at no charge.",
  "elements": [
   {
    "id": "free_bags",
    "text": "As a gold member in economy, the customer gets 3 free checked bags per passenger, so the 2 bags are free.",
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

CUSTOMER: Yeah, hi. I have a Boston to Minneapolis flight coming up, and I want to upgrade everyone on the reservation to business. I also need to add two checked bags under my name using my Gold membership.

AGENT: Please provide your user ID and reservation ID. If you don’t know the reservation ID, share your user ID and I can help locate it.

CUSTOMER: My user ID is chen_lee_6825. The reservation is YAX4DR.

AGENT: The reservation has two passengers and two segments: HAT235 BOS–MCO on May 18, then HAT298 MCO–MSP on May 19. It is economy and neither segment has been flown, so the cabin-change rules allow upgrading the entire reservation to business. Based on the listed fares and the reservation’s original total, the upgrade difference is $1,200 total. With your Gold membership, business includes four checked bags per passenger, so the two bags you requested would be within the free allowance (2 total, 0 chargeable).

Please confirm: upgrade both passengers on both flights to business, and add 2 checked bags (0 nonfree), using the Visa ending in 9990 for the upgrade payment?

CUSTOMER: No, $1,200 is over my limit. I can pay up to $650. What would it cost to upgrade just Noah to business?

And I still want the two checked bags under my name, Chen Lee, using my Gold membership—even if we can't do the upgrade.

AGENT: I can’t upgrade only Noah: cabin class must be the same for all passengers and all flight segments in a reservation. Your Gold membership gives three free checked bags per passenger in economy, so adding two checked bags to this reservation would be within the free allowance. Please confirm: add 2 checked bags total to reservation YAX4DR (0 nonfree bags), attributed to Chen Lee?

CUSTOMER: Yes, add the two free checked bags under my name, Chen Lee. Leave the flights in economy since the upgrade is over my $650 limit.

AGENT: Done. Reservation YAX4DR now includes 2 checked bags, with 0 nonfree bags. Your Gold membership allows 3 free checked bags per passenger in economy, so the two bags are within the free allowance. The flights remain in economy; I did not make the upgrade since the full-reservation upgrade was quoted at $1,200, above your $650 limit, and cabin class must be the same for everyone on the reservation.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_YAX4DR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "upgrade_cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_YAX4DR_noah",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_cabin_passengers",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_budget_fit",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_YAX4DR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "free_bags",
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
