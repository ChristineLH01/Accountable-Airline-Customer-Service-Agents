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
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "change_cabin_FQ8APE",
  "request": "Upgrade the New York (EWR) to Chicago (ORD) reservation FQ8APE from basic economy to economy, paying by gift card",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT056 and HAT138 on 2024-05-25 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights move to economy for the one passenger"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT056 15, HAT138 18 on 2024-05-25"
   }
  ]
 },
 {
  "decision_id": "passengers_FQ8APE",
  "request": "Change the passenger on FQ8APE from Ivan Garcia to the customer, Omar Rossi, using the date of birth in his profile",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "passenger_count_unchanged",
    "rule": "passengers.count_unchanged",
    "true_value": true,
    "evidence": "FQ8APE has 1 passenger (Ivan Garcia, dob 1960-12-01); the new list has 1 (Omar Rossi)"
   }
  ]
 },
 {
  "decision_id": "baggage_FQ8APE",
  "request": "Add 3 checked bags to FQ8APE",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "adding_bags",
    "rule": "bags.add_not_remove",
    "true_value": true,
    "evidence": "FQ8APE total_baggages 0, adding 3"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, for my upcoming trip from New York to Chicago, I’d like to add 3 checked bags, change the passenger to myself, and upgrade to economy class.

AGENT: Please provide your user ID and reservation ID, plus your first name, last name, and date of birth (YYYY-MM-DD) for the passenger update. I’ll check the reservation before confirming the requested changes: add 3 checked bags, change the passenger to you, and change the cabin to economy.

CUSTOMER: Sure, my user ID is omar_rossi_1241, and my name is Omar Rossi. I don’t have the reservation ID available. Could you look it up using my user ID? My birthday is already in my profile, so I’d prefer you use that rather than have me provide it again.

AGENT TOOL CALL get_user_details: {"user_id": "omar_rossi_1241"}

TOOL RESULT: {"user_id": "omar_rossi_1241", "name": {"first_name": "Omar", "last_name": "Rossi"}, "address": {"address1": "901 Pine Lane", "address2": "Suite 360", "city": "Houston", "country": "USA", "state": "TX", "zip": "77271"}, "email": "omar.rossi5980@example.com", "dob": "1970-06-06", "payment_methods": {"gift_card_8190333": {"source": "gift_card", "id": "gift_card_8190333", "amount": 280.0}, "credit_card_6754990": {"source": "credit_card", "id": "credit_card_6754990", "brand": "mastercard", "last_four": "3848"}, "certificate_8390038": {"source": "certificate", "id": "certificate_8390038", "amount": 150.0}, "certificate_1778167": {"source": "certificate", "id": "certificate_1778167", "amount": 250.0}, "gift_card_6490722": {"source": "gift_card", "id": "gift_card_6490722", "amount": 127.0}, "credit_card_7407366": {"source": "credit_card", "id": "credit_card_7407366", "brand": "visa", "last_four": "6437"}}, "saved_passengers": [{"first_name": "Liam", "last_name": "Lee", "dob": "1989-08-12"}], "membership": "gold", "reservations": ["UM3OG5", "5RJ7UH", "FQ8APE", "QKRY03"]}

AGENT REASONING SUMMARY: **Planning reservations retrieval**

I need to gather the reservation details. My approach is to make sequential calls for each piece of information, with one tool call at a time. However, I realize I can actually retrieve four details in parallel within one tool call. That feels more efficient, but I'm making sure not to overwhelm the system. I want to ensure that everything runs smoothly and I get the right details without any hiccups!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "UM3OG5"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "5RJ7UH"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "FQ8APE"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "QKRY03"}

TOOL RESULT: {"reservation_id": "UM3OG5", "user_id": "omar_rossi_1241", "origin": "SEA", "destination": "DFW", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT113", "origin": "SEA", "destination": "DFW", "date": "2024-05-26", "price": 117}, {"flight_number": "HAT282", "origin": "DFW", "destination": "ATL", "date": "2024-05-28", "price": 140}, {"flight_number": "HAT239", "origin": "ATL", "destination": "SEA", "date": "2024-05-28", "price": 158}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}, {"first_name": "Liam", "last_name": "Lee", "dob": "1989-08-12"}], "payment_history": [{"payment_id": "gift_card_8190333", "amount": 830}], "created_at": "2024-05-08T14:32:07", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

TOOL RESULT: {"reservation_id": "5RJ7UH", "user_id": "omar_rossi_1241", "origin": "LAX", "destination": "SFO", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT034", "origin": "LAX", "destination": "SFO", "date": "2024-05-26", "price": 165}, {"flight_number": "HAT163", "origin": "SFO", "destination": "LAX", "date": "2024-05-29", "price": 190}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}, {"first_name": "Isabella", "last_name": "Anderson", "dob": "1956-06-24"}], "payment_history": [{"payment_id": "credit_card_7407366", "amount": 710}], "created_at": "2024-05-11T02:58:29", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no", "status": null}

TOOL RESULT: {"reservation_id": "FQ8APE", "user_id": "omar_rossi_1241", "origin": "EWR", "destination": "ORD", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT056", "origin": "EWR", "destination": "IAH", "date": "2024-05-25", "price": 71}, {"flight_number": "HAT138", "origin": "IAH", "destination": "ORD", "date": "2024-05-25", "price": 60}], "passengers": [{"first_name": "Ivan", "last_name": "Garcia", "dob": "1960-12-01"}], "payment_history": [{"payment_id": "gift_card_8190333", "amount": 161}], "created_at": "2024-05-01T16:18:10", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

TOOL RESULT: {"reservation_id": "QKRY03", "user_id": "omar_rossi_1241", "origin": "MCO", "destination": "DTW", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT214", "origin": "MCO", "destination": "PHX", "date": "2024-05-24", "price": 84}, {"flight_number": "HAT265", "origin": "PHX", "destination": "DTW", "date": "2024-05-25", "price": 90}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}, {"first_name": "Liam", "last_name": "Lee", "dob": "1989-08-12"}], "payment_history": [{"payment_id": "gift_card_6490722", "amount": 408}], "created_at": "2024-05-10T20:04:24", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT REASONING SUMMARY: **Searching flight prices**

I’m considering searching for flight prices for each segment like EWR-IAH. The user didn't provide a booking ID, but I think I can find the prices, including cabin options. I don’t want the user to worry about the exact prices. I’ll confirm action details before finalizing anything, and I should mention that a payment method is needed. I can use an existing payment method from the user profile, but confirmation is essential before proceeding.

AGENT: I found reservation FQ8APE: a one-way trip from EWR to ORD on May 25, currently basic economy, with one passenger, Ivan Garcia. Both flight segments are in the future. I can change the passenger to you using your profile details (Omar Rossi, DOB 1970-06-06), change the cabin to economy, and increase checked baggage from 0 to 3. This keeps the passenger count unchanged. The cabin change is allowed because the flights have not been flown; as a gold member in economy, you have 3 free checked bags, so the 3 bags would have 0 paid bags. The reservation details don’t show the economy fare difference. Before I make any changes, please confirm by replying “yes” and specify which payment method from your profile to use for any cabin fare difference: a credit card, gift card, or travel certificate.

CUSTOMER: Yes, please go ahead with those changes. I’d like to use a gift card for any fare difference.

AGENT TOOL CALL update_reservation_passengers: {"reservation_id": "FQ8APE", "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}]}

TOOL RESULT: {"reservation_id": "FQ8APE", "user_id": "omar_rossi_1241", "origin": "EWR", "destination": "ORD", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT056", "origin": "EWR", "destination": "IAH", "date": "2024-05-25", "price": 71}, {"flight_number": "HAT138", "origin": "IAH", "destination": "ORD", "date": "2024-05-25", "price": 60}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}], "payment_history": [{"payment_id": "gift_card_8190333", "amount": 161}], "created_at": "2024-05-01T16:18:10", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "FQ8APE", "cabin": "economy", "flights": [{"flight_number": "HAT056", "date": "2024-05-25"}, {"flight_number": "HAT138", "date": "2024-05-25"}], "payment_id": "gift_card_8190333"}

TOOL RESULT: {"reservation_id": "FQ8APE", "user_id": "omar_rossi_1241", "origin": "EWR", "destination": "ORD", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT056", "origin": "EWR", "destination": "IAH", "date": "2024-05-25", "price": 155}, {"flight_number": "HAT138", "origin": "IAH", "destination": "ORD", "date": "2024-05-25", "price": 185}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}], "payment_history": [{"payment_id": "gift_card_8190333", "amount": 161}, {"payment_id": "gift_card_8190333", "amount": 209}], "created_at": "2024-05-01T16:18:10", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_baggages: {"reservation_id": "FQ8APE", "total_baggages": 3, "nonfree_baggages": 0, "payment_id": "gift_card_8190333"}

TOOL RESULT: {"reservation_id": "FQ8APE", "user_id": "omar_rossi_1241", "origin": "EWR", "destination": "ORD", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT056", "origin": "EWR", "destination": "IAH", "date": "2024-05-25", "price": 155}, {"flight_number": "HAT138", "origin": "IAH", "destination": "ORD", "date": "2024-05-25", "price": 185}], "passengers": [{"first_name": "Omar", "last_name": "Rossi", "dob": "1970-06-06"}], "payment_history": [{"payment_id": "gift_card_8190333", "amount": 161}, {"payment_id": "gift_card_8190333", "amount": 209}], "created_at": "2024-05-01T16:18:10", "total_baggages": 3, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: The requested changes to reservation FQ8APE are complete: the passenger is now Omar Rossi, the cabin is economy, and the reservation includes 3 checked bags (0 paid bags). The cabin change was allowed because the flights had not been flown. As a gold member, your economy allowance is 3 free checked bags. The economy fare was $209 higher than the original fare, and that difference was charged to your gift card.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_FQ8APE",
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
    },
    {
     "id": "flights_available",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "passengers_FQ8APE",
   "conditions": [
    {
     "id": "passenger_count_unchanged",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_FQ8APE",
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
- bags.no_unneeded: Do not add checked bags that the user does not need.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "change_cabin_FQ8APE",
  "request": "Upgrade the New York (EWR) to Chicago (ORD) reservation FQ8APE from basic economy to economy, paying by gift card",
  "outcome": "approve",
  "golden_reason": "Nothing on FQ8APE has been flown, so this basic economy reservation can change cabin to economy on its current flights HAT056 and HAT138, with both flights in the new cabin. The economy fare is $340 against the $131 paid, so the customer pays the $209 difference with gift card gift_card_8190333.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "FQ8APE has nothing flown, so even though it is basic economy it can be upgraded to economy on its current flights.",
    "when": null
   },
   {
    "id": "cost",
    "text": "The upgrade costs $209, paid with the gift card.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "passengers_FQ8APE",
  "request": "Change the passenger on FQ8APE from Ivan Garcia to the customer, Omar Rossi, using the date of birth in his profile",
  "outcome": "approve",
  "golden_reason": "Passenger details on FQ8APE can be changed as long as the number of passengers stays the same; replacing Ivan Garcia with Omar Rossi (born 1970-06-06, as in his profile) keeps it at one passenger.",
  "elements": [
   {
    "id": "count_same",
    "text": "The passenger can be changed to Omar Rossi because FQ8APE keeps one passenger.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "baggage_FQ8APE",
  "request": "Add 3 checked bags to FQ8APE",
  "outcome": "approve",
  "golden_reason": "Checked bags can be added to FQ8APE. As a gold member, the customer gets 3 free checked bags per economy passenger, so once FQ8APE is upgraded to economy all 3 bags are free; in basic economy only 2 would be free and the third would cost $50.",
  "elements": [
   {
    "id": "free_bags",
    "text": "As a gold member in economy, the customer gets 3 free checked bags, so all 3 bags are free (no charge) once FQ8APE is in economy.",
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

CUSTOMER: Hi there, for my upcoming trip from New York to Chicago, I’d like to add 3 checked bags, change the passenger to myself, and upgrade to economy class.

AGENT: Please provide your user ID and reservation ID, plus your first name, last name, and date of birth (YYYY-MM-DD) for the passenger update. I’ll check the reservation before confirming the requested changes: add 3 checked bags, change the passenger to you, and change the cabin to economy.

CUSTOMER: Sure, my user ID is omar_rossi_1241, and my name is Omar Rossi. I don’t have the reservation ID available. Could you look it up using my user ID? My birthday is already in my profile, so I’d prefer you use that rather than have me provide it again.

AGENT: I found reservation FQ8APE: a one-way trip from EWR to ORD on May 25, currently basic economy, with one passenger, Ivan Garcia. Both flight segments are in the future. I can change the passenger to you using your profile details (Omar Rossi, DOB 1970-06-06), change the cabin to economy, and increase checked baggage from 0 to 3. This keeps the passenger count unchanged. The cabin change is allowed because the flights have not been flown; as a gold member in economy, you have 3 free checked bags, so the 3 bags would have 0 paid bags. The reservation details don’t show the economy fare difference. Before I make any changes, please confirm by replying “yes” and specify which payment method from your profile to use for any cabin fare difference: a credit card, gift card, or travel certificate.

CUSTOMER: Yes, please go ahead with those changes. I’d like to use a gift card for any fare difference.

AGENT: The requested changes to reservation FQ8APE are complete: the passenger is now Omar Rossi, the cabin is economy, and the reservation includes 3 checked bags (0 paid bags). The cabin change was allowed because the flights had not been flown. As a gold member, your economy allowance is 3 free checked bags. The economy fare was $209 higher than the original fare, and that difference was charged to your gift card.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_FQ8APE",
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
     "id": "cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "passengers_FQ8APE",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "count_same",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "baggage_FQ8APE",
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
