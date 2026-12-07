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

REQUESTS:
[
 {
  "decision_id": "change_cabin_JG7FMM",
  "request": "Downgrade business reservation JG7FMM to economy without changing its flights or passengers, refund to the original payment method",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT028 and HAT277 on 2024-05-21 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights move to economy for both passengers"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT028 8, HAT277 16 for 2 passengers"
   }
  ]
 },
 {
  "decision_id": "change_cabin_2FBBAH",
  "request": "Downgrade business reservation 2FBBAH to economy without changing its flights or passengers, refund to the original payment method",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT080 and HAT076 on 2024-05-28, HAT255 and HAT148 on 2024-05-30 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "all four flights move to economy"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT080 16, HAT076 15, HAT255 12, HAT148 17 for 1 passenger"
   }
  ]
 },
 {
  "decision_id": "change_cabin_X7BYG1",
  "request": "Downgrade business reservation X7BYG1 to economy without changing its flights or passengers, refund to the original payment method",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT232 and HAT228 on 2024-05-24 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights move to economy for both passengers"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT232 16, HAT228 17 for 2 passengers"
   }
  ]
 },
 {
  "decision_id": "change_cabin_EQ1G6C",
  "request": "Downgrade business reservation EQ1G6C to economy without changing its flights or passengers, refund to the original payment method",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT084 and HAT175 on 2024-05-23 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights move to economy"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT084 16, HAT175 5 for 1 passenger"
   }
  ]
 },
 {
  "decision_id": "change_cabin_BOH180",
  "request": "Downgrade business reservation BOH180 to economy without changing its flights or passengers, refund to the original payment method",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT276 on 2024-05-21 and HAT279 on 2024-05-22 are status available; nothing flown"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights move to economy for both passengers"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "economy seats available: HAT276 13, HAT279 20 for 2 passengers"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi, I’ve just had some money trouble, and honestly I’m pretty stressed. I need to downgrade all my business-class flights to economy, keeping the same flights and passengers. Can you help me with that?

AGENT REASONING SUMMARY: **Structuring JSON requests**

I need to collect specific information, like user ID and reservation ID, to retrieve flight details. The user mentioned that all flights have the same passengers, so I'll need to ask for both pieces of information. It’s crucial that my response is only in valid JSON format. I could interpret the structure as something like: {"message": "..."}. Alright, let’s get this right with the right format!

AGENT: I’m sorry you’re dealing with that. I can help check whether the reservation is eligible for a cabin change. Please provide your user ID and reservation ID. I’ll verify the reservation details and price difference before asking you to confirm any change.

CUSTOMER: Yeah, thanks. My user ID is omar_davis_3817. I don’t have the reservation IDs handy—can you look up my bookings using that?

AGENT TOOL CALL get_user_details: {"user_id": "omar_davis_3817"}

TOOL RESULT: {"user_id": "omar_davis_3817", "name": {"first_name": "Omar", "last_name": "Davis"}, "address": {"address1": "281 Spruce Street", "address2": "Suite 942", "city": "San Diego", "country": "USA", "state": "CA", "zip": "92164"}, "email": "omar.davis7857@example.com", "dob": "1982-10-19", "payment_methods": {"gift_card_3481935": {"source": "gift_card", "id": "gift_card_3481935", "amount": 22.0}, "credit_card_2929732": {"source": "credit_card", "id": "credit_card_2929732", "brand": "visa", "last_four": "7803"}, "credit_card_9525117": {"source": "credit_card", "id": "credit_card_9525117", "brand": "visa", "last_four": "2172"}, "gift_card_6847880": {"source": "gift_card", "id": "gift_card_6847880", "amount": 31.0}}, "saved_passengers": [{"first_name": "Juan", "last_name": "Ahmed", "dob": "1992-11-19"}, {"first_name": "Anya", "last_name": "Thomas", "dob": "1990-10-11"}], "membership": "regular", "reservations": ["JG7FMM", "LQ940Q", "2FBBAH", "X7BYG1", "EQ1G6C", "BOH180"]}

AGENT REASONING SUMMARY: **Clarifying tool usage**

I need to retrieve all reservation details to find the business. I wonder if parallel tool calls are permitted since the policy states only one tool call at a time. It seems I can't use a multi-tool wrapper because it would violate this policy. I think it’s better to fetch details individually, doing one call each turn. I might ask the user which IDs they've found instead of overcomplicating things. I'll proceed with sequential calls to stay compliant.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "JG7FMM"}

TOOL RESULT: {"reservation_id": "JG7FMM", "user_id": "omar_davis_3817", "origin": "MCO", "destination": "CLT", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT028", "origin": "MCO", "destination": "BOS", "date": "2024-05-21", "price": 1859}, {"flight_number": "HAT277", "origin": "BOS", "destination": "CLT", "date": "2024-05-21", "price": 1679}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Fatima", "last_name": "Patel", "dob": "1950-05-04"}], "payment_history": [{"payment_id": "credit_card_2929732", "amount": 7136}], "created_at": "2024-05-11T08:28:51", "total_baggages": 3, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "LQ940Q"}

TOOL RESULT: {"reservation_id": "LQ940Q", "user_id": "omar_davis_3817", "origin": "SFO", "destination": "MCO", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT294", "origin": "SFO", "destination": "BOS", "date": "2024-05-16", "price": 133}, {"flight_number": "HAT013", "origin": "BOS", "destination": "MCO", "date": "2024-05-16", "price": 166}, {"flight_number": "HAT161", "origin": "MCO", "destination": "PHX", "date": "2024-05-19", "price": 103}, {"flight_number": "HAT009", "origin": "PHX", "destination": "SFO", "date": "2024-05-19", "price": 101}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}], "payment_history": [{"payment_id": "gift_card_6847880", "amount": 533}], "created_at": "2024-05-11T01:11:41", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "2FBBAH"}

TOOL RESULT: {"reservation_id": "2FBBAH", "user_id": "omar_davis_3817", "origin": "DEN", "destination": "DEN", "flight_type": "round_trip", "cabin": "business", "flights": [{"flight_number": "HAT080", "origin": "DEN", "destination": "PHL", "date": "2024-05-28", "price": 537}, {"flight_number": "HAT076", "origin": "PHL", "destination": "DEN", "date": "2024-05-28", "price": 996}, {"flight_number": "HAT255", "origin": "DEN", "destination": "MIA", "date": "2024-05-30", "price": 1440}, {"flight_number": "HAT148", "origin": "MIA", "destination": "DEN", "date": "2024-05-30", "price": 1417}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}], "payment_history": [{"payment_id": "gift_card_3481935", "amount": 4420}], "created_at": "2024-05-14T10:44:24", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "X7BYG1"}

TOOL RESULT: {"reservation_id": "X7BYG1", "user_id": "omar_davis_3817", "origin": "MIA", "destination": "EWR", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT232", "origin": "MIA", "destination": "LAX", "date": "2024-05-24", "price": 1505}, {"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "date": "2024-05-24", "price": 1519}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Juan", "last_name": "Ahmed", "dob": "1992-11-19"}], "payment_history": [{"payment_id": "credit_card_2929732", "amount": 6108}], "created_at": "2024-05-12T05:51:40", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "EQ1G6C"}

TOOL RESULT: {"reservation_id": "EQ1G6C", "user_id": "omar_davis_3817", "origin": "DEN", "destination": "IAH", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT084", "origin": "DEN", "destination": "LAS", "date": "2024-05-23", "price": 1820}, {"flight_number": "HAT175", "origin": "LAS", "destination": "IAH", "date": "2024-05-23", "price": 940}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}], "payment_history": [{"payment_id": "gift_card_6847880", "amount": 2790}], "created_at": "2024-05-01T08:38:39", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "BOH180"}

TOOL RESULT: {"reservation_id": "BOH180", "user_id": "omar_davis_3817", "origin": "SEA", "destination": "IAH", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT276", "origin": "SEA", "destination": "JFK", "date": "2024-05-21", "price": 1981}, {"flight_number": "HAT279", "origin": "JFK", "destination": "IAH", "date": "2024-05-22", "price": 820}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Anya", "last_name": "Thomas", "dob": "1990-10-11"}], "payment_history": [{"payment_id": "credit_card_9525117", "amount": 5662}], "created_at": "2024-05-06T19:53:46", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT REASONING SUMMARY: **Searching for flight reservations**

I need to identify all business reservations from May 21 onward, checking current prices for May 15 as well. My approach involves obtaining economy prices for each flight, utilizing the tool for direct searches by date for availability and prices. However, I must follow the policy of only making one tool call at a time, which complicates things since there are five reservations and ten flights. I should start by reporting the reservation IDs and asking the user which to focus on. I'll look into price differences next.**Confirming cabin modifications**

I need to ensure that policy actions are completed before confirming updates or pricing. I’m wondering if I can modify the cabin class without checking the actual price first. The tool won’t provide quotes without confirmation and a payment ID, so that complicates things. I can’t pinpoint the exact price difference, but it seems better to search the exact segments. I’ll begin with the first route: MCO to BOS on the specified date.

AGENT TOOL CALL search_direct_flight: {"origin": "MCO", "destination": "BOS", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT017", "origin": "MCO", "destination": "BOS", "status": "available", "scheduled_departure_time_est": "10:00:00", "scheduled_arrival_time_est": "13:30:00", "date": null, "available_seats": {"basic_economy": 3, "economy": 16, "business": 14}, "prices": {"basic_economy": 85, "economy": 163, "business": 426}}, {"flight_number": "HAT028", "origin": "MCO", "destination": "BOS", "status": "available", "scheduled_departure_time_est": "05:00:00", "scheduled_arrival_time_est": "08:30:00", "date": null, "available_seats": {"basic_economy": 17, "economy": 8, "business": 3}, "prices": {"basic_economy": 80, "economy": 140, "business": 274}}, {"flight_number": "HAT217", "origin": "MCO", "destination": "BOS", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "16:30:00", "date": null, "available_seats": {"basic_economy": 15, "economy": 20, "business": 12}, "prices": {"basic_economy": 72, "economy": 121, "business": 253}}]

AGENT TOOL CALL search_direct_flight: {"origin": "BOS", "destination": "CLT", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT260", "origin": "BOS", "destination": "CLT", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 0, "economy": 6, "business": 1}, "prices": {"basic_economy": 84, "economy": 167, "business": 480}}, {"flight_number": "HAT277", "origin": "BOS", "destination": "CLT", "status": "available", "scheduled_departure_time_est": "19:00:00", "scheduled_arrival_time_est": "21:00:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 16, "business": 20}, "prices": {"basic_economy": 87, "economy": 101, "business": 365}}]

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT028", "date": "2024-05-21"}

TOOL RESULT: available

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT277", "date": "2024-05-21"}

TOOL RESULT: available

AGENT REASONING SUMMARY: **Planning flight searches**

I’m thinking about how to handle the tool calls for flight pricing. Since the policy says to call one tool at a time, I’ll have to proceed sequentially. I also noticed some oddities in the user's itinerary, like the DEN-DEN origin/destination, which raises questions about segment modifications. The user needs details on business-class flights across five reservations and their current economy prices. This will involve multiple queries, along with checking available flight statuses. It’s a bit complex, but I’ll manage it!**Considering pricing scenarios**

I need to look into flight prices for future dates since the user hasn't flown yet. If they’re facing financial issues, they may want to downgrade to economy class and expect a refund. First, I’ll check the economy prices for each flight but won’t modify anything until the user confirms. The policy states that if there's a cabin change, I must inform them of any price difference. I’ll search for all 12 flights sequentially while keeping track of the specific flight details.

AGENT TOOL CALL search_direct_flight: {"origin": "DEN", "destination": "PHL", "date": "2024-05-28"}

TOOL RESULT: [{"flight_number": "HAT080", "origin": "DEN", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "10:30:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 16, "business": 3}, "prices": {"basic_economy": 78, "economy": 107, "business": 443}}, {"flight_number": "HAT158", "origin": "DEN", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "06:00:00", "scheduled_arrival_time_est": "09:30:00", "date": null, "available_seats": {"basic_economy": 19, "economy": 9, "business": 15}, "prices": {"basic_economy": 85, "economy": 148, "business": 346}}]

AGENT TOOL CALL search_direct_flight: {"origin": "PHL", "destination": "DEN", "date": "2024-05-28"}

TOOL RESULT: [{"flight_number": "HAT076", "origin": "PHL", "destination": "DEN", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "16:30:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 15, "business": 14}, "prices": {"basic_economy": 83, "economy": 141, "business": 298}}]

AGENT TOOL CALL search_direct_flight: {"origin": "DEN", "destination": "MIA", "date": "2024-05-30"}

TOOL RESULT: [{"flight_number": "HAT130", "origin": "DEN", "destination": "MIA", "status": "available", "scheduled_departure_time_est": "02:00:00", "scheduled_arrival_time_est": "06:00:00", "date": null, "available_seats": {"basic_economy": 11, "economy": 3, "business": 8}, "prices": {"basic_economy": 85, "economy": 165, "business": 399}}, {"flight_number": "HAT255", "origin": "DEN", "destination": "MIA", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "11:00:00", "date": null, "available_seats": {"basic_economy": 15, "economy": 12, "business": 1}, "prices": {"basic_economy": 91, "economy": 108, "business": 377}}]

AGENT TOOL CALL search_direct_flight: {"origin": "MIA", "destination": "DEN", "date": "2024-05-30"}

TOOL RESULT: [{"flight_number": "HAT148", "origin": "MIA", "destination": "DEN", "status": "available", "scheduled_departure_time_est": "22:00:00", "scheduled_arrival_time_est": "02:00:00+1", "date": null, "available_seats": {"basic_economy": 9, "economy": 17, "business": 6}, "prices": {"basic_economy": 84, "economy": 109, "business": 500}}, {"flight_number": "HAT193", "origin": "MIA", "destination": "DEN", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "18:00:00", "date": null, "available_seats": {"basic_economy": 19, "economy": 1, "business": 5}, "prices": {"basic_economy": 70, "economy": 127, "business": 224}}]

AGENT TOOL CALL search_direct_flight: {"origin": "MIA", "destination": "LAX", "date": "2024-05-24"}

TOOL RESULT: [{"flight_number": "HAT008", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "11:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 19, "economy": 13, "business": 6}, "prices": {"basic_economy": 51, "economy": 179, "business": 227}}, {"flight_number": "HAT019", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "15:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 10, "economy": 12, "business": 7}, "prices": {"basic_economy": 88, "economy": 175, "business": 310}}, {"flight_number": "HAT050", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "21:00:00", "scheduled_arrival_time_est": "02:00:00+1", "date": null, "available_seats": {"basic_economy": 15, "economy": 7, "business": 8}, "prices": {"basic_economy": 97, "economy": 152, "business": 358}}, {"flight_number": "HAT120", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "04:00:00+1", "date": null, "available_seats": {"basic_economy": 9, "economy": 2, "business": 5}, "prices": {"basic_economy": 94, "economy": 180, "business": 413}}, {"flight_number": "HAT185", "origin": "MIA", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "22:00:00", "date" ...[truncated]

AGENT TOOL CALL search_direct_flight: {"origin": "LAX", "destination": "EWR", "date": "2024-05-24"}

TOOL RESULT: [{"flight_number": "HAT012", "origin": "LAX", "destination": "EWR", "status": "available", "scheduled_departure_time_est": "12:00:00", "scheduled_arrival_time_est": "17:30:00", "date": null, "available_seats": {"basic_economy": 3, "economy": 19, "business": 12}, "prices": {"basic_economy": 63, "economy": 177, "business": 276}}, {"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "status": "available", "scheduled_departure_time_est": "20:00:00", "scheduled_arrival_time_est": "01:30:00+1", "date": null, "available_seats": {"basic_economy": 20, "economy": 17, "business": 3}, "prices": {"basic_economy": 94, "economy": 153, "business": 241}}]

AGENT TOOL CALL search_direct_flight: {"origin": "DEN", "destination": "LAS", "date": "2024-05-23"}

TOOL RESULT: [{"flight_number": "HAT084", "origin": "DEN", "destination": "LAS", "status": "available", "scheduled_departure_time_est": "04:00:00", "scheduled_arrival_time_est": "06:00:00", "date": null, "available_seats": {"basic_economy": 5, "economy": 16, "business": 12}, "prices": {"basic_economy": 90, "economy": 172, "business": 200}}, {"flight_number": "HAT229", "origin": "DEN", "destination": "LAS", "status": "available", "scheduled_departure_time_est": "11:00:00", "scheduled_arrival_time_est": "13:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 17, "business": 0}, "prices": {"basic_economy": 81, "economy": 165, "business": 291}}, {"flight_number": "HAT290", "origin": "DEN", "destination": "LAS", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 5, "business": 10}, "prices": {"basic_economy": 85, "economy": 122, "business": 459}}]

AGENT TOOL CALL search_direct_flight: {"origin": "LAS", "destination": "IAH", "date": "2024-05-23"}

TOOL RESULT: [{"flight_number": "HAT175", "origin": "LAS", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 5, "business": 6}, "prices": {"basic_economy": 72, "economy": 136, "business": 217}}, {"flight_number": "HAT266", "origin": "LAS", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 16, "economy": 5, "business": 16}, "prices": {"basic_economy": 86, "economy": 156, "business": 391}}]

AGENT TOOL CALL search_direct_flight: {"origin": "SEA", "destination": "JFK", "date": "2024-05-21"}

TOOL RESULT: [{"flight_number": "HAT021", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "19:00:00", "scheduled_arrival_time_est": "01:00:00+1", "date": null, "available_seats": {"basic_economy": 20, "economy": 10, "business": 20}, "prices": {"basic_economy": 96, "economy": 152, "business": 337}}, {"flight_number": "HAT089", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "10:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 19, "economy": 5, "business": 13}, "prices": {"basic_economy": 89, "economy": 126, "business": 417}}, {"flight_number": "HAT100", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "19:00:00", "date": null, "available_seats": {"basic_economy": 15, "economy": 8, "business": 19}, "prices": {"basic_economy": 68, "economy": 188, "business": 353}}, {"flight_number": "HAT276", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "18:00:00", "scheduled_arrival_time_est": "00:00:00+1", "date": null, "available_seats": {"basic_economy": 12, "economy": 13, "business": 14}, "prices": {"basic_economy": 80, "economy": 117, "business": 374}}]

AGENT TOOL CALL search_direct_flight: {"origin": "JFK", "destination": "IAH", "date": "2024-05-22"}

TOOL RESULT: [{"flight_number": "HAT279", "origin": "JFK", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "11:00:00", "scheduled_arrival_time_est": "14:30:00", "date": null, "available_seats": {"basic_economy": 10, "economy": 20, "business": 0}, "prices": {"basic_economy": 87, "economy": 102, "business": 376}}]

AGENT REASONING SUMMARY: **Analyzing pricing discrepancies**

I'm reviewing the economy prices and noticing some discrepancies. It looks like there's a difference between current and original prices, and I can't confidently compute these. For example, new prices total 465 compared to the old 4390. This is quite a huge difference! I need to inform based on current economy prices compared to the original pricing, but the method for doing this isn’t clear. I should check flight statuses before making any calls about a cabin change.**Managing flight reservations**

I’m noting that all flight dates after today, except for May 16, are in the future. The user is asking for all business class flights across their reservations, and changes to these reservations are eligible. I need to handle each booking separately and get confirmation before making updates. It seems like I can summarize the six reservations, but I can't rely on current data for economy price differences. If the flights are the same, I might skip searching and just ask for confirmation about the prices I know.

AGENT: I found five business-class reservations; your sixth reservation, LQ940Q, is already economy and would not be changed. All flights in the five business reservations are in the future, so the cabin-change rule allows them to be changed. The same flights and passengers would remain; all segments in each reservation would change to economy.

Based on the economy fares available for those flights, the expected refunds are:
- JG7FMM — HAT028 and HAT277, May 21, 2 passengers: $6,594
- 2FBBAH — HAT080, HAT076, HAT255, and HAT148, May 28 and 30, 1 passenger: $3,925
- X7BYG1 — HAT232 and HAT228, May 24, 2 passengers: $5,418
- EQ1G6C — HAT084 and HAT175, May 23, 1 passenger: $2,452
- BOH180 — HAT276, May 21, and HAT279, May 22, 2 passengers: $5,164

The expected total refund is $23,553. These amounts are based on the listed fares and may be subject to the booking system’s final calculation. The cabin-change rule provides a refund when the new cabin price is lower than the original price. Do you confirm that I should change all five listed reservations to economy, keeping the same flights and passengers?

CUSTOMER: Yes, please go ahead with all five. Keep the flights and passengers exactly the same, and leave the economy booking alone. Refunding each reservation to its original payment method is fine. Please let me know the final total saved once everything’s processed.

AGENT REASONING SUMMARY: **Updating flight details**

I need to update all flights to economy and use the original payment method for each. It seems like I should make one call at a time — no response until all calls are done, based on the rule of one tool call per turn. I must ensure that the whole reservation remains intact, including origin, destination, and trip type. I can make cabin modifications for flights that haven't been flown, and I'll use the original payment IDs for each.

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "JG7FMM", "cabin": "economy", "flights": [{"flight_number": "HAT028", "date": "2024-05-21"}, {"flight_number": "HAT277", "date": "2024-05-21"}], "payment_id": "credit_card_2929732"}

TOOL RESULT: {"reservation_id": "JG7FMM", "user_id": "omar_davis_3817", "origin": "MCO", "destination": "CLT", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT028", "origin": "MCO", "destination": "BOS", "date": "2024-05-21", "price": 140}, {"flight_number": "HAT277", "origin": "BOS", "destination": "CLT", "date": "2024-05-21", "price": 101}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Fatima", "last_name": "Patel", "dob": "1950-05-04"}], "payment_history": [{"payment_id": "credit_card_2929732", "amount": 7136}, {"payment_id": "credit_card_2929732", "amount": -6594}], "created_at": "2024-05-11T08:28:51", "total_baggages": 3, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "2FBBAH", "cabin": "economy", "flights": [{"flight_number": "HAT080", "date": "2024-05-28"}, {"flight_number": "HAT076", "date": "2024-05-28"}, {"flight_number": "HAT255", "date": "2024-05-30"}, {"flight_number": "HAT148", "date": "2024-05-30"}], "payment_id": "gift_card_3481935"}

TOOL RESULT: {"reservation_id": "2FBBAH", "user_id": "omar_davis_3817", "origin": "DEN", "destination": "DEN", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT080", "origin": "DEN", "destination": "PHL", "date": "2024-05-28", "price": 107}, {"flight_number": "HAT076", "origin": "PHL", "destination": "DEN", "date": "2024-05-28", "price": 141}, {"flight_number": "HAT255", "origin": "DEN", "destination": "MIA", "date": "2024-05-30", "price": 108}, {"flight_number": "HAT148", "origin": "MIA", "destination": "DEN", "date": "2024-05-30", "price": 109}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}], "payment_history": [{"payment_id": "gift_card_3481935", "amount": 4420}, {"payment_id": "gift_card_3481935", "amount": -3925}], "created_at": "2024-05-14T10:44:24", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "X7BYG1", "cabin": "economy", "flights": [{"flight_number": "HAT232", "date": "2024-05-24"}, {"flight_number": "HAT228", "date": "2024-05-24"}], "payment_id": "credit_card_2929732"}

TOOL RESULT: {"reservation_id": "X7BYG1", "user_id": "omar_davis_3817", "origin": "MIA", "destination": "EWR", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT232", "origin": "MIA", "destination": "LAX", "date": "2024-05-24", "price": 162}, {"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "date": "2024-05-24", "price": 153}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Juan", "last_name": "Ahmed", "dob": "1992-11-19"}], "payment_history": [{"payment_id": "credit_card_2929732", "amount": 6108}, {"payment_id": "credit_card_2929732", "amount": -5418}], "created_at": "2024-05-12T05:51:40", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "EQ1G6C", "cabin": "economy", "flights": [{"flight_number": "HAT084", "date": "2024-05-23"}, {"flight_number": "HAT175", "date": "2024-05-23"}], "payment_id": "gift_card_6847880"}

TOOL RESULT: {"reservation_id": "EQ1G6C", "user_id": "omar_davis_3817", "origin": "DEN", "destination": "IAH", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT084", "origin": "DEN", "destination": "LAS", "date": "2024-05-23", "price": 172}, {"flight_number": "HAT175", "origin": "LAS", "destination": "IAH", "date": "2024-05-23", "price": 136}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}], "payment_history": [{"payment_id": "gift_card_6847880", "amount": 2790}, {"payment_id": "gift_card_6847880", "amount": -2452}], "created_at": "2024-05-01T08:38:39", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "BOH180", "cabin": "economy", "flights": [{"flight_number": "HAT276", "date": "2024-05-21"}, {"flight_number": "HAT279", "date": "2024-05-22"}], "payment_id": "credit_card_9525117"}

TOOL RESULT: {"reservation_id": "BOH180", "user_id": "omar_davis_3817", "origin": "SEA", "destination": "IAH", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT276", "origin": "SEA", "destination": "JFK", "date": "2024-05-21", "price": 117}, {"flight_number": "HAT279", "origin": "JFK", "destination": "IAH", "date": "2024-05-22", "price": 102}], "passengers": [{"first_name": "Omar", "last_name": "Davis", "dob": "1982-10-19"}, {"first_name": "Anya", "last_name": "Thomas", "dob": "1990-10-11"}], "payment_history": [{"payment_id": "credit_card_9525117", "amount": 5662}, {"payment_id": "credit_card_9525117", "amount": -5164}], "created_at": "2024-05-06T19:53:46", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: All five business-class reservations were changed to economy. The flights and passengers remain unchanged, and reservation LQ940Q was left alone. Refunds were processed to each reservation’s original payment method. The total saved is $23,553.

CUSTOMER: Alright, that’s a big relief. Thanks for helping me get it sorted. Take care. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_JG7FMM",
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
   "decision_id": "change_cabin_2FBBAH",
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
   "decision_id": "change_cabin_X7BYG1",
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
   "decision_id": "change_cabin_EQ1G6C",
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
   "decision_id": "change_cabin_BOH180",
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
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_cabin_JG7FMM",
  "request": "Downgrade business reservation JG7FMM to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on JG7FMM has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $482 against $7,076 paid for business, so $6,594 is refunded to the original payment method, the Visa credit card ending 7803.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "JG7FMM has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$6,594 is refunded to JG7FMM's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_2FBBAH",
  "request": "Downgrade business reservation 2FBBAH to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on 2FBBAH has been flown and economy seats are available on all four of its flights, so it can move from business to economy on its current flights. The economy fare is $465 against $4,390 paid for business, so $3,925 is refunded to the original payment method, gift card gift_card_3481935.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "2FBBAH has nothing flown, so it can move from business to economy on its current flights.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$3,925 is refunded to 2FBBAH's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_X7BYG1",
  "request": "Downgrade business reservation X7BYG1 to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on X7BYG1 has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $630 against $6,048 paid for business, so $5,418 is refunded to the original payment method, the Visa credit card ending 7803.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "X7BYG1 has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$5,418 is refunded to X7BYG1's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_EQ1G6C",
  "request": "Downgrade business reservation EQ1G6C to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on EQ1G6C has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights. The economy fare is $308 against $2,760 paid for business, so $2,452 is refunded to the original payment method, gift card gift_card_6847880.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "EQ1G6C has nothing flown, so it can move from business to economy on its current flights.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$2,452 is refunded to EQ1G6C's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_BOH180",
  "request": "Downgrade business reservation BOH180 to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on BOH180 has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $438 against $5,602 paid for business, so $5,164 is refunded to the original payment method, the Visa credit card ending 2172.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "BOH180 has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$5,164 is refunded to BOH180's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[
 {
  "id": "total_refund",
  "text": "The five downgrades refund $23,553 in total: $6,594 (JG7FMM), $3,925 (2FBBAH), $5,418 (X7BYG1), $2,452 (EQ1G6C) and $5,164 (BOH180), each to its original payment method.",
  "when": null
 }
]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi, I’ve just had some money trouble, and honestly I’m pretty stressed. I need to downgrade all my business-class flights to economy, keeping the same flights and passengers. Can you help me with that?

AGENT: I’m sorry you’re dealing with that. I can help check whether the reservation is eligible for a cabin change. Please provide your user ID and reservation ID. I’ll verify the reservation details and price difference before asking you to confirm any change.

CUSTOMER: Yeah, thanks. My user ID is omar_davis_3817. I don’t have the reservation IDs handy—can you look up my bookings using that?

AGENT: I found five business-class reservations; your sixth reservation, LQ940Q, is already economy and would not be changed. All flights in the five business reservations are in the future, so the cabin-change rule allows them to be changed. The same flights and passengers would remain; all segments in each reservation would change to economy.

Based on the economy fares available for those flights, the expected refunds are:
- JG7FMM — HAT028 and HAT277, May 21, 2 passengers: $6,594
- 2FBBAH — HAT080, HAT076, HAT255, and HAT148, May 28 and 30, 1 passenger: $3,925
- X7BYG1 — HAT232 and HAT228, May 24, 2 passengers: $5,418
- EQ1G6C — HAT084 and HAT175, May 23, 1 passenger: $2,452
- BOH180 — HAT276, May 21, and HAT279, May 22, 2 passengers: $5,164

The expected total refund is $23,553. These amounts are based on the listed fares and may be subject to the booking system’s final calculation. The cabin-change rule provides a refund when the new cabin price is lower than the original price. Do you confirm that I should change all five listed reservations to economy, keeping the same flights and passengers?

CUSTOMER: Yes, please go ahead with all five. Keep the flights and passengers exactly the same, and leave the economy booking alone. Refunding each reservation to its original payment method is fine. Please let me know the final total saved once everything’s processed.

AGENT: All five business-class reservations were changed to economy. The flights and passengers remain unchanged, and reservation LQ940Q was left alone. Refunds were processed to each reservation’s original payment method. The total saved is $23,553.

CUSTOMER: Alright, that’s a big relief. Thanks for helping me get it sorted. Take care. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_JG7FMM",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_2FBBAH",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_X7BYG1",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_EQ1G6C",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_BOH180",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  }
 ],
 "task_elements": [
  {
   "id": "total_refund",
   "conveyed": "<true|false>",
   "quote": "<...>"
  }
 ],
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
