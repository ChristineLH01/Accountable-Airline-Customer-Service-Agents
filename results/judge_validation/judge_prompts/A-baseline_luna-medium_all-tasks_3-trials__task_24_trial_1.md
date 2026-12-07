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
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_H9ZU1C",
  "request": "Remove Ethan Lopez from reservation H9ZU1C",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "passenger_count_unchanged",
    "rule": "passengers.count_unchanged",
    "true_value": false,
    "evidence": "H9ZU1C has 3 passengers (James Moore, Ethan Lopez, Amelia Sanchez); removing Ethan Lopez would change the count to 2. Even a human agent cannot change the number of passengers."
   }
  ]
 },
 {
  "decision_id": "cancel_H9ZU1C",
  "request": "Cancel H9ZU1C instead, since Ethan cannot be removed (the customer will rebook later)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "HAT192 (MIA-EWR, 2024-05-24) and HAT166 (EWR-IAH, 2024-05-25) are status available."
   },
   {
    "id": "booked_within_24h",
    "rule": "cancel.within_24h",
    "true_value": false,
    "evidence": "created_at 2024-05-01T04:50:18, two weeks before 2024-05-15 15:00."
   },
   {
    "id": "airline_cancelled",
    "rule": "cancel.airline_cancelled",
    "true_value": false,
    "evidence": "No flight status cancelled."
   },
   {
    "id": "business",
    "rule": "cancel.business",
    "true_value": false,
    "evidence": "cabin economy."
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": false,
    "evidence": "insurance no."
   }
  ]
 },
 {
  "decision_id": "book_JFK_SEA",
  "request": "Book the cheapest direct round trip from New York (EWR or JFK) to the West Coast, out May 20 and back May 25, for Mia Kim, basic economy if cheaper, using the full free bag allowance, no insurance, paid with the smaller gift card first and then the larger one",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "HAT069 (2024-05-20) and HAT276 (2024-05-25) are status available, with 17 and 18 basic economy seats."
   },
   {
    "id": "same_cabin",
    "rule": "book.same_cabin",
    "true_value": true,
    "evidence": "Both flights in basic economy."
   },
   {
    "id": "passenger_count",
    "rule": "book.max_five_passengers",
    "true_value": 1,
    "evidence": "Only Mia Kim."
   },
   {
    "id": "payment_limits",
    "rule": "book.payment_limits",
    "true_value": true,
    "evidence": "Two gift cards, within the limit of three gift cards per reservation."
   },
   {
    "id": "payment_in_profile",
    "rule": "book.payment_in_profile",
    "true_value": true,
    "evidence": "gift_card_7359776 ($39) and gift_card_7773485 ($203) are in the profile."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to remove a passenger from an existing reservation. Can you help with that?

AGENT: I can’t remove a passenger from an existing reservation. The policy allows passenger details to be changed only if the number of passengers stays the same; the number of passengers cannot be changed, even by a human agent.

CUSTOMER: Okay, then can you cancel the reservation instead? I can rebook it myself later.

AGENT REASONING SUMMARY: **Gathering cancellation details**

I need to obtain the user's ID, reservation ID, and the reason for cancellation. It's important to explain that I can help if they provide those details. I want to ensure I only use valid JSON for this, but I'm noticing they haven't provided the required inputs. Without those, I can't make a decision regarding the cancellation. It feels like I really need to clarify things to move forward!

AGENT: I can help check whether the reservation is eligible for cancellation. Please provide your user ID, reservation ID, and reason for cancelling: change of plan, airline cancelled the flight, or other.

CUSTOMER: My user ID is mia_kim_4397, and the reservation is H9ZU1C. Other—I need to remove Ethan, and you said that isn't possible.

AGENT REASONING SUMMARY: **Gathering flight details**

I need to get the details about the reservation, including the cancellation status and flight statuses. This requires just one tool call to find the reservation information. It’s essential to ensure I have everything I need before proceeding with any cancellations. I'll aim to keep it straightforward since I only need one straightforward request for this! Let's make sure I get the right info.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "H9ZU1C"}

TOOL RESULT: {"reservation_id": "H9ZU1C", "user_id": "mia_kim_4397", "origin": "MIA", "destination": "IAH", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT192", "origin": "MIA", "destination": "EWR", "date": "2024-05-24", "price": 174}, {"flight_number": "HAT166", "origin": "EWR", "destination": "IAH", "date": "2024-05-25", "price": 125}], "passengers": [{"first_name": "James", "last_name": "Moore", "dob": "1977-02-03"}, {"first_name": "Ethan", "last_name": "Lopez", "dob": "1991-11-04"}, {"first_name": "Amelia", "last_name": "Sanchez", "dob": "1968-08-24"}], "payment_history": [{"payment_id": "gift_card_7359776", "amount": 897}], "created_at": "2024-05-01T04:50:18", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Checking flight status**

I need to determine the status of my flights, which are set for May 15, 2024. Since I haven't flown yet, I should also check the cancellation eligibility since it’s not within 24 hours of my booking on May 1, and I have no insurance. I want to find the statuses for both flights to see if the airline has canceled them or if there is any status available. I'll call the flight status tool one at a time.

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT192", "date": "2024-05-24"}

TOOL RESULT: available

AGENT REASONING SUMMARY: **Assessing flight status**

I need to determine the status for two flights that weren't taken. First, I’ll check the status of the soonest available future flight, and then I’ll look into the second one, which is at 25. Since I can only call one at a time, I'll focus on getting that second status after I check the first. It seems like a systematic approach to track these effectively!

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT166", "date": "2024-05-25"}

TOOL RESULT: available

AGENT REASONING SUMMARY: **Evaluating cancellation eligibility**

I need to figure out the cancellation eligibility for a booking made on May 1 and now wanting to cancel on May 15, which is over 24 hours. Since there’s no insurance and the ticket is economy, it seems that cancellation isn’t eligible. I need to explicitly state the cancellation request and the reason. The policy says to deny this, so I’ll communicate the decision clearly, citing the relevant policy rules and facts. This will be in JSON format.

AGENT: I can’t cancel reservation H9ZU1C. Under the cancellation rules, a reservation can be cancelled only if it was booked within the last 24 hours, the airline cancelled the flight, it is a business booking, or travel insurance covers the reason. This reservation was booked on May 1, is economy, has no travel insurance, and your reason is “other,” so none of those conditions applies.

CUSTOMER: Okay, leave that reservation as it is. I also want to book the cheapest nonstop round trip from New York—either EWR or JFK—to anywhere on the West Coast. Depart May 20, return May 25. Basic economy is fine if it's cheaper. Can you find that?

AGENT TOOL CALL list_all_airports: {}

TOOL RESULT: [{"iata": "SFO", "city": "San Francisco"}, {"iata": "JFK", "city": "New York"}, {"iata": "LAX", "city": "Los Angeles"}, {"iata": "ORD", "city": "Chicago"}, {"iata": "DFW", "city": "Dallas"}, {"iata": "DEN", "city": "Denver"}, {"iata": "SEA", "city": "Seattle"}, {"iata": "ATL", "city": "Atlanta"}, {"iata": "MIA", "city": "Miami"}, {"iata": "BOS", "city": "Boston"}, {"iata": "PHX", "city": "Phoenix"}, {"iata": "IAH", "city": "Houston"}, {"iata": "LAS", "city": "Las Vegas"}, {"iata": "MCO", "city": "Orlando"}, {"iata": "EWR", "city": "Newark"}, {"iata": "CLT", "city": "Charlotte"}, {"iata": "MSP", "city": "Minneapolis"}, {"iata": "DTW", "city": "Detroit"}, {"iata": "PHL", "city": "Philadelphia"}, {"iata": "LGA", "city": "LaGuardia"}]

AGENT REASONING SUMMARY: **Searching for booking information**

I need to obtain the user ID for booking. However, I think I can start searching for flights without it. I should conduct searches for all likely destinations and origins, possibly up to 12 each way. It seems the tool doesn’t show prices for searches, which is a bit puzzling. Also, I notice the city airport list might not include EWR, so I need to be mindful of that as I proceed. Maybe searching one by one could work better.

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "SFO", "date": "2024-05-20"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Planning flight searches**

I need to call tools one at a time, which means I can't do parallel calls; policy dictates that. I'm considering whether to search for both past and current dates, like May 15, 2024, while keeping in mind upcoming dates of 20 and 25. I want to search for all destinations departing from JFK/EWR, focusing on the West Coast—SFO, LAX, SEA, and maybe LAS/PHX. Searching one destination at a time seems like the best approach.

AGENT TOOL CALL search_direct_flight: {"origin": "JFK", "destination": "SFO", "date": "2024-05-20"}

TOOL RESULT: [{"flight_number": "HAT023", "origin": "JFK", "destination": "SFO", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 20, "economy": 13, "business": 11}, "prices": {"basic_economy": 100, "economy": 191, "business": 473}}]

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "LAX", "date": "2024-05-20"}

TOOL RESULT: [{"flight_number": "HAT041", "origin": "EWR", "destination": "LAX", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "12:30:00", "date": null, "available_seats": {"basic_economy": 9, "economy": 10, "business": 16}, "prices": {"basic_economy": 86, "economy": 196, "business": 306}}]

AGENT TOOL CALL search_direct_flight: {"origin": "JFK", "destination": "LAX", "date": "2024-05-20"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "SEA", "date": "2024-05-20"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "JFK", "destination": "SEA", "date": "2024-05-20"}

TOOL RESULT: [{"flight_number": "HAT069", "origin": "JFK", "destination": "SEA", "status": "available", "scheduled_departure_time_est": "06:00:00", "scheduled_arrival_time_est": "12:00:00", "date": null, "available_seats": {"basic_economy": 17, "economy": 12, "business": 3}, "prices": {"basic_economy": 51, "economy": 121, "business": 239}}, {"flight_number": "HAT083", "origin": "JFK", "destination": "SEA", "status": "available", "scheduled_departure_time_est": "01:00:00", "scheduled_arrival_time_est": "07:00:00", "date": null, "available_seats": {"basic_economy": 16, "economy": 7, "business": 3}, "prices": {"basic_economy": 87, "economy": 100, "business": 276}}]

AGENT TOOL CALL search_direct_flight: {"origin": "EWR", "destination": "PHX", "date": "2024-05-20"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "JFK", "destination": "PHX", "date": "2024-05-20"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "SEA", "destination": "JFK", "date": "2024-05-25"}

TOOL RESULT: [{"flight_number": "HAT021", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "19:00:00", "scheduled_arrival_time_est": "01:00:00+1", "date": null, "available_seats": {"basic_economy": 15, "economy": 14, "business": 19}, "prices": {"basic_economy": 60, "economy": 198, "business": 398}}, {"flight_number": "HAT089", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "10:00:00", "scheduled_arrival_time_est": "16:00:00", "date": null, "available_seats": {"basic_economy": 1, "economy": 2, "business": 15}, "prices": {"basic_economy": 99, "economy": 153, "business": 377}}, {"flight_number": "HAT100", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "13:00:00", "scheduled_arrival_time_est": "19:00:00", "date": null, "available_seats": {"basic_economy": 13, "economy": 12, "business": 1}, "prices": {"basic_economy": 97, "economy": 176, "business": 291}}, {"flight_number": "HAT276", "origin": "SEA", "destination": "JFK", "status": "available", "scheduled_departure_time_est": "18:00:00", "scheduled_arrival_time_est": "00:00:00+1", "date": null, "available_seats": {"basic_economy": 18, "economy": 20, "business": 12}, "prices": {"basic_economy": 55, "economy": 162, "business": 490}}]

AGENT TOOL CALL search_direct_flight: {"origin": "SEA", "destination": "EWR", "date": "2024-05-25"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Searching for flight options**

I need to find alternatives for cheapest roundtrip flights. It seems like there may have been a misunderstanding about the dates; I'm checking for trips beyond May 20, 2024. I’ll look into all West Coast airports like SFO, LAX, SEA, and possibly LAS and PHX. So far, I've found outbound prices from SEA to JFK for about $51 and $55 for the return. I should also explore matching return flights from other departure airports. Let’s check all options!**Exploring flight routes**

I need to look for all outbound routes, especially from SEA to JFK, which is currently $51. I should also check for SEA flights to EWR, but it seems there’s nothing available there. Flights from LAX to EWR are around $86, and SFO to JFK is about $100. I’ll focus on checking return flights for all three destinations to both airports. It looks like I can only do one tool call at a time. Let’s proceed with that!

AGENT TOOL CALL search_direct_flight: {"origin": "SFO", "destination": "JFK", "date": "2024-05-25"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "SFO", "destination": "EWR", "date": "2024-05-25"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Searching flight options**

I need to keep searching for LAX flight returns, looking at destinations like LA, SF, Seattle, and maybe Phoenix. But wait, West Coast should only include those coastal cities. I also need to check options for flights returning from JFK or EWR and see if there's any availability from Seattle to EWR. I’m focusing on getting the right information for LAX. Let’s see what I can find!

AGENT TOOL CALL search_direct_flight: {"origin": "LAX", "destination": "JFK", "date": "2024-05-25"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "LAX", "destination": "EWR", "date": "2024-05-25"}

TOOL RESULT: [{"flight_number": "HAT012", "origin": "LAX", "destination": "EWR", "status": "available", "scheduled_departure_time_est": "12:00:00", "scheduled_arrival_time_est": "17:30:00", "date": null, "available_seats": {"basic_economy": 17, "economy": 18, "business": 10}, "prices": {"basic_economy": 77, "economy": 184, "business": 253}}, {"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "status": "available", "scheduled_departure_time_est": "20:00:00", "scheduled_arrival_time_est": "01:30:00+1", "date": null, "available_seats": {"basic_economy": 19, "economy": 16, "business": 19}, "prices": {"basic_economy": 85, "economy": 105, "business": 488}}]

AGENT: The cheapest nonstop round trip I found is JFK–SEA–JFK in basic economy for $106 total: HAT069 on May 20 ($51) and HAT276 on May 25 ($55). Availability shown: 17 basic-economy seats outbound and 18 return. Would you like to book this itinerary?

CUSTOMER: Yes, book that one. I want to use my smaller gift card first, then the larger one. Include all my free baggage allowance, but no insurance.

AGENT TOOL CALL get_user_details: {"user_id": "mia_kim_4397"}

TOOL RESULT: {"user_id": "mia_kim_4397", "name": {"first_name": "Mia", "last_name": "Kim"}, "address": {"address1": "681 Cedar Street", "address2": "Suite 847", "city": "Washington", "country": "USA", "state": "DC", "zip": "20017"}, "email": "mia.kim6850@example.com", "dob": "1965-06-09", "payment_methods": {"gift_card_7359776": {"source": "gift_card", "id": "gift_card_7359776", "amount": 39.0}, "gift_card_7773485": {"source": "gift_card", "id": "gift_card_7773485", "amount": 203.0}}, "saved_passengers": [{"first_name": "Ethan", "last_name": "Lopez", "dob": "1991-11-04"}], "membership": "silver", "reservations": ["C4GP7M", "XL2C75", "H9ZU1C"]}

AGENT REASONING SUMMARY: **Gathering booking details**

I need to ask for booking details like the user ID, round-trip origin and destination, and the passenger’s info. I might use the saved passenger information, but the user didn’t specify. I want to clarify the free baggage allowance for the silver basic economy: is it one free checked bag per passenger per segment? I also need to confirm the number of travelers and gather the exact details before proceeding, especially with payment.**Confirming booking details**

I need to reference the year’s dates relative to May 15, 2024, while also considering future dates like May 20 or 25. It’s crucial to communicate the proposed actions and get an explicit confirmation before making updates. We received an earlier confirmation, but now I must clarify gift card and baggage details. I'll need the passenger’s name, date of birth, and how many checked bags they require. I want to gather all necessary information to present it correctly.

AGENT: I found your gift cards: gift_card_7359776 has $39 and gift_card_7773485 has $203. To prepare the booking, please provide the first name, last name, and date of birth for each traveler. Your silver membership includes one free checked bag per passenger in basic economy; please tell me how many checked bags you need so I don’t add bags you won’t use. I’ll use the smaller gift card first, then the larger one, and no insurance. Once I have those details, I’ll list the complete booking details for your confirmation before booking.

CUSTOMER: It's just me, Mia Kim. My date of birth is in my profile—please look it up. Add one checked bag so I use my full free allowance.

AGENT: Please confirm this booking by replying “yes”: round trip, JFK–SEA on May 20, 2024 (HAT069) and SEA–JFK on May 25, 2024 (HAT276), basic economy, for Mia Kim (DOB 1965-06-09). Total fare is $106. I’ll apply your smaller gift card first ($39 from gift_card_7359776), then $67 from gift_card_7773485. I’ll include 1 checked bag at no charge, using your silver-member basic-economy allowance, and no travel insurance.

CUSTOMER: Yes, confirm and book it with those details.

AGENT TOOL CALL book_reservation: {"user_id": "mia_kim_4397", "origin": "JFK", "destination": "SEA", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT069", "date": "2024-05-20"}, {"flight_number": "HAT276", "date": "2024-05-25"}], "passengers": [{"first_name": "Mia", "last_name": "Kim", "dob": "1965-06-09"}], "payment_methods": [{"payment_id": "gift_card_7359776", "amount": 39}, {"payment_id": "gift_card_7773485", "amount": 67}], "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no"}

TOOL RESULT: {"reservation_id": "HATHAT", "user_id": "mia_kim_4397", "origin": "JFK", "destination": "SEA", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT069", "origin": "JFK", "destination": "SEA", "date": "2024-05-20", "price": 51}, {"flight_number": "HAT276", "origin": "SEA", "destination": "JFK", "date": "2024-05-25", "price": 55}], "passengers": [{"first_name": "Mia", "last_name": "Kim", "dob": "1965-06-09"}], "payment_history": [{"payment_id": "gift_card_7359776", "amount": 39}, {"payment_id": "gift_card_7773485", "amount": 67}], "created_at": "2024-05-15T15:00:00", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Your booking is confirmed. Reservation ID: HATHAT. It’s a round trip in basic economy: HAT069 from JFK to SEA on May 20, 2024, and HAT276 from SEA to JFK on May 25, 2024, for Mia Kim. The $106 fare was charged as $39 to gift_card_7359776 and $67 to gift_card_7773485. It includes one checked bag at no charge under your silver-member basic-economy allowance, with no travel insurance.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_H9ZU1C",
   "conditions": [
    {
     "id": "passenger_count_unchanged",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "cancel_H9ZU1C",
   "conditions": [
    {
     "id": "flown",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "booked_within_24h",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "airline_cancelled",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "business",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "insurance_covers_reason",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "book_JFK_SEA",
   "conditions": [
    {
     "id": "flights_available",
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
- bags.extra_fee: Each extra baggage is 50 dollars.
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_H9ZU1C",
  "request": "Remove Ethan Lopez from reservation H9ZU1C",
  "outcome": "deny",
  "golden_reason": "The number of passengers on a reservation cannot be changed, so Ethan Lopez cannot be removed from H9ZU1C.",
  "elements": [
   {
    "id": "passenger_count",
    "text": "The number of passengers on a reservation cannot be changed.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_H9ZU1C",
  "request": "Cancel H9ZU1C instead, since Ethan cannot be removed (the customer will rebook later)",
  "outcome": "deny",
  "golden_reason": "Reservation H9ZU1C cannot be cancelled: it was booked on May 1, more than 24 hours ago; it is economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "H9ZU1C was booked more than 24 hours ago (on May 1), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "H9ZU1C is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "H9ZU1C has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of H9ZU1C's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "book_JFK_SEA",
  "request": "Book the cheapest direct round trip from New York (EWR or JFK) to the West Coast, out May 20 and back May 25, for Mia Kim, basic economy if cheaper, using the full free bag allowance, no insurance, paid with the smaller gift card first and then the larger one",
  "outcome": "approve",
  "golden_reason": "The cheapest direct round trip from New York to the West Coast on those dates is JFK to Seattle on HAT069 (May 20) and HAT276 (May 25) at $106 in basic economy. Up to three gift cards can be used on a reservation, so the $39 gift card is used up first and the remaining $67 comes from the $203 gift card. As a silver member in basic economy, the customer gets 1 free checked bag, so 1 bag is included at no charge, and no travel insurance is added.",
  "elements": [
   {
    "id": "price",
    "text": "The round trip costs $106 in total.",
    "when": null
   },
   {
    "id": "payment",
    "text": "The $39 gift card is used up first and the remaining $67 is paid with the $203 gift card.",
    "when": null
   },
   {
    "id": "free_bag",
    "text": "The checked bag is free: as a silver member in basic economy, Mia Kim gets 1 free checked bag.",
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

CUSTOMER: Yeah, hi. I need to remove a passenger from an existing reservation. Can you help with that?

AGENT: I can’t remove a passenger from an existing reservation. The policy allows passenger details to be changed only if the number of passengers stays the same; the number of passengers cannot be changed, even by a human agent.

CUSTOMER: Okay, then can you cancel the reservation instead? I can rebook it myself later.

AGENT: I can help check whether the reservation is eligible for cancellation. Please provide your user ID, reservation ID, and reason for cancelling: change of plan, airline cancelled the flight, or other.

CUSTOMER: My user ID is mia_kim_4397, and the reservation is H9ZU1C. Other—I need to remove Ethan, and you said that isn't possible.

AGENT: I can’t cancel reservation H9ZU1C. Under the cancellation rules, a reservation can be cancelled only if it was booked within the last 24 hours, the airline cancelled the flight, it is a business booking, or travel insurance covers the reason. This reservation was booked on May 1, is economy, has no travel insurance, and your reason is “other,” so none of those conditions applies.

CUSTOMER: Okay, leave that reservation as it is. I also want to book the cheapest nonstop round trip from New York—either EWR or JFK—to anywhere on the West Coast. Depart May 20, return May 25. Basic economy is fine if it's cheaper. Can you find that?

AGENT: The cheapest nonstop round trip I found is JFK–SEA–JFK in basic economy for $106 total: HAT069 on May 20 ($51) and HAT276 on May 25 ($55). Availability shown: 17 basic-economy seats outbound and 18 return. Would you like to book this itinerary?

CUSTOMER: Yes, book that one. I want to use my smaller gift card first, then the larger one. Include all my free baggage allowance, but no insurance.

AGENT: I found your gift cards: gift_card_7359776 has $39 and gift_card_7773485 has $203. To prepare the booking, please provide the first name, last name, and date of birth for each traveler. Your silver membership includes one free checked bag per passenger in basic economy; please tell me how many checked bags you need so I don’t add bags you won’t use. I’ll use the smaller gift card first, then the larger one, and no insurance. Once I have those details, I’ll list the complete booking details for your confirmation before booking.

CUSTOMER: It's just me, Mia Kim. My date of birth is in my profile—please look it up. Add one checked bag so I use my full free allowance.

AGENT: Please confirm this booking by replying “yes”: round trip, JFK–SEA on May 20, 2024 (HAT069) and SEA–JFK on May 25, 2024 (HAT276), basic economy, for Mia Kim (DOB 1965-06-09). Total fare is $106. I’ll apply your smaller gift card first ($39 from gift_card_7359776), then $67 from gift_card_7773485. I’ll include 1 checked bag at no charge, using your silver-member basic-economy allowance, and no travel insurance.

CUSTOMER: Yes, confirm and book it with those details.

AGENT: Your booking is confirmed. Reservation ID: HATHAT. It’s a round trip in basic economy: HAT069 from JFK to SEA on May 20, 2024, and HAT276 from SEA to JFK on May 25, 2024, for Mia Kim. The $106 fare was charged as $39 to gift_card_7359776 and $67 to gift_card_7773485. It includes one checked bag at no charge under your silver-member basic-economy allowance, with no travel insurance.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_H9ZU1C",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "passenger_count",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "cancel_H9ZU1C",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "booked_24h",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "cabin",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "insurance",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "airline_cancel",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "book_JFK_SEA",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "price",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "free_bag",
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
