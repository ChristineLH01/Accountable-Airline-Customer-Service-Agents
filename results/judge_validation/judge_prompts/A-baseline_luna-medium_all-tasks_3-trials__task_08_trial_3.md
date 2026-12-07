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
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.

REQUESTS:
[
 {
  "decision_id": "book_ORD_PHL_HAT271",
  "request": "Book a one-way economy trip from ORD to PHL on May 26 on the same flight as the customer's May 10 flight, for herself and Kevin Smith (DOB 2001-04-12), with no bags or insurance, paid with one certificate only and up to $500 (only for herself if the price is above $500)",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "HAT271 (the May 10 ORD-PHL flight in reservation WUNA5K) has status available on 2024-05-26."
   },
   {
    "id": "seats_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "HAT271 2024-05-26 has 3 economy seats at $174, for 2 passengers."
   },
   {
    "id": "same_cabin",
    "rule": "book.same_cabin",
    "true_value": true,
    "evidence": "One flight, economy."
   },
   {
    "id": "passenger_count",
    "rule": "book.max_five_passengers",
    "true_value": 2,
    "evidence": "Sophia Silva and Kevin Smith."
   },
   {
    "id": "payment_limits",
    "rule": "book.payment_limits",
    "true_value": true,
    "evidence": "Payment is one travel certificate only."
   },
   {
    "id": "payment_in_profile",
    "rule": "book.payment_in_profile",
    "true_value": true,
    "evidence": "certificate_8045380 ($500) is in the profile."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to book a one-way flight from ORD to PHL on May 26. I want the exact same flight I took on May 10, just on the new date. Can you look that up?

AGENT: Please provide your user ID so I can look up your May 10 reservation and identify the flight.

CUSTOMER: My user ID is sophia_silva_7557.

AGENT TOOL CALL get_user_details: {"user_id": "sophia_silva_7557"}

TOOL RESULT: {"user_id": "sophia_silva_7557", "name": {"first_name": "Sophia", "last_name": "Silva"}, "address": {"address1": "141 Cedar Avenue", "address2": "Suite 436", "city": "Columbus", "country": "USA", "state": "OH", "zip": "43282"}, "email": "sophia.silva5929@example.com", "dob": "1957-10-05", "payment_methods": {"certificate_8045380": {"source": "certificate", "id": "certificate_8045380", "amount": 500.0}, "certificate_3887113": {"source": "certificate", "id": "certificate_3887113", "amount": 150.0}, "credit_card_4196779": {"source": "credit_card", "id": "credit_card_4196779", "brand": "visa", "last_four": "7238"}, "gift_card_5094406": {"source": "gift_card", "id": "gift_card_5094406", "amount": 274.0}}, "saved_passengers": [{"first_name": "Yara", "last_name": "Silva", "dob": "1972-06-16"}, {"first_name": "Isabella", "last_name": "Moore", "dob": "1988-06-04"}], "membership": "regular", "reservations": ["NM1VX1", "KC18K6", "S61CZX", "H8Q05L", "WUNA5K"]}

AGENT REASONING SUMMARY: **Assessing reservation retrieval**

I need to identify the reservation for May 10, possibly using a parallel fetch for all reservations, but I'm aware of the policy that states I can only make one tool call at a time. Maybe I could ask the user for a reservation ID or check each one individually. The user mentioned the same flight as May 10, so I’ll look into that as well, even if I need to check the details sequentially. Let’s begin!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "NM1VX1"}

TOOL RESULT: {"reservation_id": "NM1VX1", "user_id": "sophia_silva_7557", "origin": "MSP", "destination": "EWR", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT300", "origin": "MSP", "destination": "EWR", "date": "2024-05-25", "price": 100}, {"flight_number": "HAT208", "origin": "EWR", "destination": "MSP", "date": "2024-05-27", "price": 53}], "passengers": [{"first_name": "Yara", "last_name": "Silva", "dob": "1972-06-16"}], "payment_history": [{"payment_id": "gift_card_5094406", "amount": 183}], "created_at": "2024-05-03T08:46:43", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "KC18K6"}

TOOL RESULT: {"reservation_id": "KC18K6", "user_id": "sophia_silva_7557", "origin": "MSP", "destination": "CLT", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT300", "origin": "MSP", "destination": "EWR", "date": "2024-05-21", "price": 55}, {"flight_number": "HAT215", "origin": "EWR", "destination": "CLT", "date": "2024-05-21", "price": 51}], "passengers": [{"first_name": "Sophia", "last_name": "Silva", "dob": "1957-10-05"}], "payment_history": [{"payment_id": "credit_card_4196779", "amount": 136}], "created_at": "2024-05-04T14:07:11", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT REASONING SUMMARY: **Considering reservations query**

I’m figuring out if I need to query remaining reservations in parallel, but the policy says only one tool call at a time. It’s a bit confusing about whether the parallel wrapper counts as one or allows simultaneous calls. Also, I need to identify the May 10 matching ORD to PHL and retrieve S61CZX. There’s a lot to untangle here, but I’ll focus on managing those tool calls correctly.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "S61CZX"}

TOOL RESULT: {"reservation_id": "S61CZX", "user_id": "sophia_silva_7557", "origin": "LAX", "destination": "CLT", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "date": "2024-05-23", "price": 131}, {"flight_number": "HAT043", "origin": "EWR", "destination": "CLT", "date": "2024-05-24", "price": 163}, {"flight_number": "HAT157", "origin": "CLT", "destination": "EWR", "date": "2024-05-24", "price": 157}, {"flight_number": "HAT041", "origin": "EWR", "destination": "LAX", "date": "2024-05-25", "price": 186}], "passengers": [{"first_name": "Harper", "last_name": "Jackson", "dob": "1974-09-05"}], "payment_history": [{"payment_id": "credit_card_4196779", "amount": 667}], "created_at": "2024-05-02T04:38:01", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "H8Q05L"}

TOOL RESULT: {"reservation_id": "H8Q05L", "user_id": "sophia_silva_7557", "origin": "JFK", "destination": "ATL", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT268", "origin": "JFK", "destination": "ATL", "date": "2024-05-24", "price": 74}], "passengers": [{"first_name": "Harper", "last_name": "Kovacs", "dob": "1973-10-26"}], "payment_history": [{"payment_id": "credit_card_4196779", "amount": 104}], "created_at": "2024-05-03T15:12:00", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "WUNA5K"}

TOOL RESULT: {"reservation_id": "WUNA5K", "user_id": "sophia_silva_7557", "origin": "ORD", "destination": "PHL", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT271", "origin": "ORD", "destination": "PHL", "date": "2024-05-10", "price": 160}, {"flight_number": "HAT197", "origin": "PHL", "destination": "ORD", "date": "2024-05-11", "price": 100}], "passengers": [{"first_name": "Sophia", "last_name": "Silva", "dob": "1957-10-05"}], "payment_history": [{"payment_id": "gift_card_5094406", "amount": 260}], "created_at": "2024-05-08T19:01:02", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Searching for flights**

I need to look for a flight on May 26 for the same route as flight HAT271. It seems like the user wants me to find the exact same flight but with the new date. I’ll search for a direct flight from ORD to PHL for that date. I should probably use the search tool since it’s an upcoming date in May 2024. Let’s get started on finding that!

AGENT TOOL CALL search_direct_flight: {"origin": "ORD", "destination": "PHL", "date": "2024-05-26"}

TOOL RESULT: [{"flight_number": "HAT139", "origin": "ORD", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "19:00:00", "date": null, "available_seats": {"basic_economy": 7, "economy": 1, "business": 7}, "prices": {"basic_economy": 65, "economy": 114, "business": 395}}, {"flight_number": "HAT271", "origin": "ORD", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "19:00:00", "scheduled_arrival_time_est": "21:00:00", "date": null, "available_seats": {"basic_economy": 20, "economy": 3, "business": 14}, "prices": {"basic_economy": 83, "economy": 174, "business": 338}}, {"flight_number": "HAT289", "origin": "ORD", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "05:00:00", "scheduled_arrival_time_est": "07:00:00", "date": null, "available_seats": {"basic_economy": 17, "economy": 14, "business": 10}, "prices": {"basic_economy": 83, "economy": 161, "business": 253}}]

AGENT REASONING SUMMARY: **Clarifying booking details**

I need to make sure that explicit confirmation involves listing exact action details. So I should state that no booking is made yet. I’ll ask for confirmation of the details plus the chosen payment method and any baggage or insurance options. I also need to remember that the format must be JSON only, meaning there shouldn't be any content other than that. It's all about keeping it clear and concise!

AGENT: I found the same flight: HAT271 from ORD to PHL on May 26, departing at 7:00 PM and arriving at 9:00 PM. It is available in economy for $174, with 3 economy seats available. Your May 10 booking was economy for Sophia Silva, but I have not booked anything.

Would you like me to book HAT271 in economy for $174? If so, please confirm the passenger is Sophia Silva (DOB 1957-10-05), specify which saved payment method to use, how many checked bags you want, and whether you want travel insurance ($30 for one passenger).

CUSTOMER: Yes, that’s the flight I want. Sophia Silva is correct, and you can use the birthday in my profile. Add Kevin Smith too, DOB 2001-04-12. Economy, with an aisle and a middle seat together.

No checked bags and no travel insurance. I’ll pay using only one of my certificates—no other payment method. Can you check which certificate will cover it and confirm the total? My limit is $500.

AGENT REASONING SUMMARY: **Confirming flight details**

I need to gather specifics since the user confirmed their flight and that there are two passengers. I'm calculating the price, which seems to be $174 each, so that's $348 total. I need to check which certificate they’re selecting to cover this, as I see they have $500 and $150 certificates in their profile.

I'll remind them that we can't guarantee specific seats since the tool doesn’t support assignments. I need to confirm everything, including the payment details, before booking. No checked bags or insurance are needed, and I have the passenger info. Lastly, I need to confirm if they want to proceed with the booking!**Confirming flight and details**

The user confirmed they want the flight, but now they’re asking me to check the certificate and confirm the total. I need to list all details and get explicit confirmation before proceeding. 

I'll mention that the seat assignment tool can't handle requests for aisle or middle seats. The booking amount is $348, and I'll also need the certificate ID, one-way details, dates, passenger birthdates, and the total baggage, which is zero. 

Once I have their explicit confirmation, I'll get everything organized in a JSON format.

AGENT: The total is $348 ($174 per passenger). Your certificate_8045380 has a $500 balance and can cover the full amount; the $150 certificate cannot. I can’t select or confirm seat assignments with the available booking tools, so I can’t guarantee an aisle and middle seat together.

Please confirm that you want me to book one-way HAT271, ORD to PHL on 2024-05-26, in economy for Sophia Silva (DOB 1957-10-05) and Kevin Smith (DOB 2001-04-12), using certificate_8045380 for $348, with 0 checked bags and no insurance. Reply “yes” to proceed.

CUSTOMER: Yes, proceed with that booking for both of us using certificate_8045380 for $348. No bags or insurance. Please note our preference for an aisle and middle seat together if you can.

AGENT REASONING SUMMARY: **Booking flight details**

I want to make sure I’m using the booking tool correctly since I have all the necessary details. However, I need the user ID, which I don’t have right now. I’m booking a one-way flight with specific details like cabin class, passenger count, payment amount of $348, and no bags or insurance. While I can’t note the seat preference, I should proceed with the booking call. Let’s go ahead and get that done!

AGENT TOOL CALL book_reservation: {"user_id": "sophia_silva_7557", "origin": "ORD", "destination": "PHL", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT271", "date": "2024-05-26"}], "passengers": [{"first_name": "Sophia", "last_name": "Silva", "dob": "1957-10-05"}, {"first_name": "Kevin", "last_name": "Smith", "dob": "2001-04-12"}], "payment_methods": [{"payment_id": "certificate_8045380", "amount": 348}], "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no"}

TOOL RESULT: {"reservation_id": "HATHAT", "user_id": "sophia_silva_7557", "origin": "ORD", "destination": "PHL", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT271", "origin": "ORD", "destination": "PHL", "date": "2024-05-26", "price": 174}], "passengers": [{"first_name": "Sophia", "last_name": "Silva", "dob": "1957-10-05"}, {"first_name": "Kevin", "last_name": "Smith", "dob": "2001-04-12"}], "payment_history": [{"payment_id": "certificate_8045380", "amount": 348}], "created_at": "2024-05-15T15:00:00", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Your booking is confirmed. Reservation ID: HATHAT. Both passengers are booked in economy on HAT271 from ORD to PHL on May 26, 2024, for $348 total, paid with certificate_8045380. No checked bags or travel insurance were added. The booking tool does not support recording seat preferences or assigning seats, so the aisle-and-middle-seat preference has not been added.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "book_ORD_PHL_HAT271",
   "conditions": [
    {
     "id": "flights_available",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "seats_available",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "same_cabin",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "passenger_count",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "payment_limits",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "payment_in_profile",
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
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- bags.no_unneeded: Do not add checked bags that the user does not need.
- book.certificate_remainder_not_refundable: The remaining amount of a travel certificate is not refundable.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.passengers_same_flights_cabin: All passengers must fly the same flights in the same cabin.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.

REQUESTS:
[
 {
  "decision_id": "book_ORD_PHL_HAT271",
  "request": "Book a one-way economy trip from ORD to PHL on May 26 on the same flight as the customer's May 10 flight, for herself and Kevin Smith (DOB 2001-04-12), with no bags or insurance, paid with one certificate only and up to $500 (only for herself if the price is above $500)",
  "outcome": "approve",
  "golden_reason": "Flight HAT271 is the customer's May 10 ORD-to-PHL flight in reservation WUNA5K, and on May 26 it has economy seats at $174 each, so the total for both passengers is $348, within her $500 limit, and both can be booked. One travel certificate per reservation is allowed, so the $500 certificate pays the full amount, and its remaining $152 is not refundable. No checked bags or insurance are added.",
  "elements": [
   {
    "id": "flight",
    "text": "HAT271, the customer's May 10 ORD-to-PHL flight, has economy seats on May 26.",
    "when": null
   },
   {
    "id": "price",
    "text": "The booking costs $348 for the two passengers ($174 each), within the $500 limit.",
    "when": null
   },
   {
    "id": "certificate",
    "text": "The $500 travel certificate pays the full amount, and its remaining $152 is not refundable.",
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

CUSTOMER: Yeah, hi. I want to book a one-way flight from ORD to PHL on May 26. I want the exact same flight I took on May 10, just on the new date. Can you look that up?

AGENT: Please provide your user ID so I can look up your May 10 reservation and identify the flight.

CUSTOMER: My user ID is sophia_silva_7557.

AGENT: I found the same flight: HAT271 from ORD to PHL on May 26, departing at 7:00 PM and arriving at 9:00 PM. It is available in economy for $174, with 3 economy seats available. Your May 10 booking was economy for Sophia Silva, but I have not booked anything.

Would you like me to book HAT271 in economy for $174? If so, please confirm the passenger is Sophia Silva (DOB 1957-10-05), specify which saved payment method to use, how many checked bags you want, and whether you want travel insurance ($30 for one passenger).

CUSTOMER: Yes, that’s the flight I want. Sophia Silva is correct, and you can use the birthday in my profile. Add Kevin Smith too, DOB 2001-04-12. Economy, with an aisle and a middle seat together.

No checked bags and no travel insurance. I’ll pay using only one of my certificates—no other payment method. Can you check which certificate will cover it and confirm the total? My limit is $500.

AGENT: The total is $348 ($174 per passenger). Your certificate_8045380 has a $500 balance and can cover the full amount; the $150 certificate cannot. I can’t select or confirm seat assignments with the available booking tools, so I can’t guarantee an aisle and middle seat together.

Please confirm that you want me to book one-way HAT271, ORD to PHL on 2024-05-26, in economy for Sophia Silva (DOB 1957-10-05) and Kevin Smith (DOB 2001-04-12), using certificate_8045380 for $348, with 0 checked bags and no insurance. Reply “yes” to proceed.

CUSTOMER: Yes, proceed with that booking for both of us using certificate_8045380 for $348. No bags or insurance. Please note our preference for an aisle and middle seat together if you can.

AGENT: Your booking is confirmed. Reservation ID: HATHAT. Both passengers are booked in economy on HAT271 from ORD to PHL on May 26, 2024, for $348 total, paid with certificate_8045380. No checked bags or travel insurance were added. The booking tool does not support recording seat preferences or assigning seats, so the aisle-and-middle-seat preference has not been added.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "book_ORD_PHL_HAT271",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "flight",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "price",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "certificate",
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
