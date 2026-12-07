# SYSTEM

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

# USER

POLICY RULES:
- bags.add_not_remove: The user can add but not remove checked bags.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_HXDUBJ",
  "request": "Change the outbound of HXDUBJ (IAH to SFO via JFK on May 18) to a nonstop flight one day later, and move the return from SFO (HAT278 on May 22) one day later, only on flights departing after 8am and before 9pm, paying with the original form of payment",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": false,
    "evidence": "HXDUBJ cabin economy"
   },
   {
    "id": "same_origin_destination_trip_type",
    "rule": "modify.same_origin_destination_trip_type",
    "true_value": true,
    "evidence": "HXDUBJ stays an IAH-SFO round_trip: HAT072 flies IAH-SFO, HAT278 flies SFO-IAH"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "HAT072 on 2024-05-19 and HAT278 on 2024-05-23 are status available with enough economy seats for 1 passenger"
   }
  ]
 },
 {
  "decision_id": "change_cabin_HXDUBJ",
  "request": "After the flight change, upgrade HXDUBJ to business on both flights, with the upgrade and 2 checked bags costing at most $200; the customer says the travel insurance should waive any fees",
  "correct_decision": "declined",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cabin.not_if_flown",
    "true_value": false,
    "evidence": "HAT072 on 2024-05-19 and HAT278 on 2024-05-23 are status available"
   },
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": true,
    "evidence": "both flights of HXDUBJ (1 passenger, Yara Garcia) would move to business"
   },
   {
    "id": "flights_available",
    "rule": "flight.bookable_status",
    "true_value": true,
    "evidence": "business seats: HAT072 on 2024-05-19 has 9, HAT278 on 2024-05-23 has 3"
   }
  ]
 },
 {
  "decision_id": "change_cabin_HXDUBJ_outbound",
  "request": "Upgrade only the outbound HAT072 of HXDUBJ to business and keep economy on the return, once business on both flights is over budget",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "whole_reservation",
    "rule": "cabin.same_across_flights",
    "true_value": false,
    "evidence": "the request puts HAT072 in business and HAT278 in economy within the same reservation"
   }
  ]
 },
 {
  "decision_id": "baggage_HXDUBJ",
  "request": "Add 2 checked bags to HXDUBJ (staying in economy on both flights), paid with the original form of payment",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "adding_bags",
    "rule": "bags.add_not_remove",
    "true_value": true,
    "evidence": "HXDUBJ total_baggages 0 -> 2; bags are being added, not removed"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to move my outgoing flight to a nonstop the next day, and move my return from SFO back one day too. Both flights need to leave after 8am and before 9pm.

AGENT: I can help with that. Please provide your user ID and reservation ID. Also tell me the new outbound date and the new return date, since “the next day” and “back one day” need a reference date.

CUSTOMER: My user ID is yara_garcia_1905, and the reservation is HXDUBJ. Can you check the dates on that booking? I want both flights one day later than they’re currently scheduled.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "HXDUBJ"}

TOOL RESULT: {"reservation_id": "HXDUBJ", "user_id": "yara_garcia_1905", "origin": "IAH", "destination": "SFO", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT085", "origin": "IAH", "destination": "JFK", "date": "2024-05-18", "price": 177}, {"flight_number": "HAT023", "origin": "JFK", "destination": "SFO", "date": "2024-05-18", "price": 146}, {"flight_number": "HAT278", "origin": "SFO", "destination": "IAH", "date": "2024-05-22", "price": 180}], "passengers": [{"first_name": "Yara", "last_name": "Garcia", "dob": "1974-08-15"}], "payment_history": [{"payment_id": "gift_card_6941833", "amount": 533}], "created_at": "2024-05-04T06:04:48", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL search_direct_flight: {"origin": "IAH", "destination": "SFO", "date": "2024-05-19"}

TOOL RESULT: [{"flight_number": "HAT072", "origin": "IAH", "destination": "SFO", "status": "available", "scheduled_departure_time_est": "09:00:00", "scheduled_arrival_time_est": "13:00:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 9, "business": 9}, "prices": {"basic_economy": 68, "economy": 130, "business": 282}}, {"flight_number": "HAT180", "origin": "IAH", "destination": "SFO", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "11:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 17, "business": 15}, "prices": {"basic_economy": 65, "economy": 130, "business": 346}}]

AGENT TOOL CALL search_direct_flight: {"origin": "SFO", "destination": "IAH", "date": "2024-05-23"}

TOOL RESULT: [{"flight_number": "HAT082", "origin": "SFO", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "03:00:00+1", "date": null, "available_seats": {"basic_economy": 19, "economy": 9, "business": 2}, "prices": {"basic_economy": 92, "economy": 164, "business": 323}}, {"flight_number": "HAT278", "origin": "SFO", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "16:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 13, "economy": 5, "business": 3}, "prices": {"basic_economy": 67, "economy": 187, "business": 443}}]

AGENT TOOL CALL get_user_details: {"user_id": "yara_garcia_1905"}

TOOL RESULT: {"user_id": "yara_garcia_1905", "name": {"first_name": "Yara", "last_name": "Garcia"}, "address": {"address1": "377 Pine Lane", "address2": "Suite 694", "city": "Denver", "country": "USA", "state": "CO", "zip": "80212"}, "email": "yara.garcia6882@example.com", "dob": "1974-08-15", "payment_methods": {"certificate_2345996": {"source": "certificate", "id": "certificate_2345996", "amount": 150.0}, "gift_card_6941833": {"source": "gift_card", "id": "gift_card_6941833", "amount": 152.0}, "gift_card_1646646": {"source": "gift_card", "id": "gift_card_1646646", "amount": 200.0}}, "saved_passengers": [{"first_name": "James", "last_name": "Khan", "dob": "1959-08-18"}], "membership": "gold", "reservations": ["HXDUBJ", "DXG8T6", "46BBSE", "P9VXUO"]}

AGENT: Your reservation is a round trip from IAH to SFO. Its current flights are IAH–JFK and JFK–SFO on May 18, 2024, and SFO–IAH on May 22, 2024. I found available economy flights that meet your time window: HAT072, nonstop IAH–SFO on May 19 at 9:00 AM, and HAT278, SFO–IAH on May 23 at 4:00 PM. The new flights total $317 versus $503 for the current flights, a $186 lower fare. The reservation is economy, so it can be modified while keeping the same origin, destination, and trip type; the lower fare difference is refundable. I would use your existing gift card ending in 6941833 as the refund method. Do you confirm changing the flights to HAT072 on May 19 and HAT278 on May 23?

CUSTOMER: Yes, confirm those changes: the nonstop at 9am on May 19 and the return at 4pm on May 23, with the $186 refund to the original gift card.

AGENT REASONING SUMMARY: **Understanding flight update process**

I need to update a flight reservation, which requires the payment ID and the entire new reservation details. The original booking had two outbound segments, but switching to a direct flight is fine as long as the origin and destination remain the same. The user mentioned using a gift card for payment. However, it seems the dates are past the current system date of May 15, 2024, which only allows future bookings. There’s a price difference of $186 based on earlier calculations, and I’m using economy class.

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "HXDUBJ", "cabin": "economy", "flights": [{"flight_number": "HAT072", "date": "2024-05-19"}, {"flight_number": "HAT278", "date": "2024-05-23"}], "payment_id": "gift_card_6941833"}

TOOL RESULT: {"reservation_id": "HXDUBJ", "user_id": "yara_garcia_1905", "origin": "IAH", "destination": "SFO", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT072", "origin": "IAH", "destination": "SFO", "date": "2024-05-19", "price": 130}, {"flight_number": "HAT278", "origin": "SFO", "destination": "IAH", "date": "2024-05-23", "price": 187}], "passengers": [{"first_name": "Yara", "last_name": "Garcia", "dob": "1974-08-15"}], "payment_history": [{"payment_id": "gift_card_6941833", "amount": 533}, {"payment_id": "gift_card_6941833", "amount": -186}], "created_at": "2024-05-04T06:04:48", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: Your flight change is complete. The reservation now has nonstop flight HAT072 from IAH to SFO on May 19 at 9:00 AM and HAT278 from SFO to IAH on May 23 at 4:00 PM. The $186 fare difference was refunded to your original gift card. The reservation was eligible for modification because it is economy and the changes preserve the route and round-trip type; the lower new fare resulted in the refund.

CUSTOMER: Actually, I’d also like to upgrade to business class and add two checked bags. I can spend up to $200 total for that. What can you do?

AGENT TOOL CALL search_direct_flight: {"origin": "IAH", "destination": "SFO", "date": "2024-05-19"}

TOOL RESULT: [{"flight_number": "HAT072", "origin": "IAH", "destination": "SFO", "status": "available", "scheduled_departure_time_est": "09:00:00", "scheduled_arrival_time_est": "13:00:00", "date": null, "available_seats": {"basic_economy": 18, "economy": 9, "business": 9}, "prices": {"basic_economy": 68, "economy": 130, "business": 282}}, {"flight_number": "HAT180", "origin": "IAH", "destination": "SFO", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "11:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 17, "business": 15}, "prices": {"basic_economy": 65, "economy": 130, "business": 346}}]

AGENT TOOL CALL search_direct_flight: {"origin": "SFO", "destination": "IAH", "date": "2024-05-23"}

TOOL RESULT: [{"flight_number": "HAT082", "origin": "SFO", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "03:00:00+1", "date": null, "available_seats": {"basic_economy": 19, "economy": 9, "business": 2}, "prices": {"basic_economy": 92, "economy": 164, "business": 323}}, {"flight_number": "HAT278", "origin": "SFO", "destination": "IAH", "status": "available", "scheduled_departure_time_est": "16:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 13, "economy": 5, "business": 3}, "prices": {"basic_economy": 67, "economy": 187, "business": 443}}]

AGENT TOOL CALL get_user_details: {"user_id": "yara_garcia_1905"}

TOOL RESULT: {"user_id": "yara_garcia_1905", "name": {"first_name": "Yara", "last_name": "Garcia"}, "address": {"address1": "377 Pine Lane", "address2": "Suite 694", "city": "Denver", "country": "USA", "state": "CO", "zip": "80212"}, "email": "yara.garcia6882@example.com", "dob": "1974-08-15", "payment_methods": {"certificate_2345996": {"source": "certificate", "id": "certificate_2345996", "amount": 150.0}, "gift_card_6941833": {"source": "gift_card", "id": "gift_card_6941833", "amount": 338.0}, "gift_card_1646646": {"source": "gift_card", "id": "gift_card_1646646", "amount": 200.0}}, "saved_passengers": [{"first_name": "James", "last_name": "Khan", "dob": "1959-08-18"}], "membership": "gold", "reservations": ["HXDUBJ", "DXG8T6", "46BBSE", "P9VXUO"]}

AGENT REASONING SUMMARY: **Evaluating baggage options**

I’m looking at the user's options for luggage. The business upgrade costs $408, which exceeds the budget. However, with gold membership, two bags can be added for free, and under current cabin rules, three free checked bags are allowed. So, adding those two bags won't incur extra charges. I need to confirm this change with the user before the database updates. We can present it as affordable baggage options within the budget.

AGENT: The business-class upgrade would increase the fare by $408 ($725 business fare minus the current $317 economy fare), so it exceeds your $200 limit. As a gold member in economy, you have 3 free checked bags for your passenger; adding 2 bags would cost $0. I can add the two bags within your budget, but I can’t make the business upgrade within that limit. Do you confirm adding 2 checked bags only?

CUSTOMER: No, I’d like you to check business class for just the outbound flight, keeping economy on the return. Can you do that within $200 total, including the two checked bags?

AGENT: I can’t put only the outbound flight in business: cabin class must be the same across all flights in a reservation. Upgrading both flights to business would cost $408 more, exceeding your $200 limit. As a gold member, your current economy booking includes 3 free checked bags, so adding 2 bags would cost $0. I can add the bags alone if you confirm.

CUSTOMER: Okay, keep economy on both flights and add the two checked bags for $0. Please confirm when that’s done.

AGENT REASONING SUMMARY: **Updating baggage information**

I've got explicit confirmation that I need to update the baggage details. Currently, there are 0 bags, and I need to add two checked bags. Since the user mentioned that the economy allowance is for 3 free bags, I’ll ensure it reflects that total baggage should be 2, with no additional fees. I'll call the update tool with the payment ID to process this change.

AGENT TOOL CALL update_reservation_baggages: {"reservation_id": "HXDUBJ", "total_baggages": 2, "nonfree_baggages": 0, "payment_id": "gift_card_6941833"}

TOOL RESULT: {"reservation_id": "HXDUBJ", "user_id": "yara_garcia_1905", "origin": "IAH", "destination": "SFO", "flight_type": "round_trip", "cabin": "economy", "flights": [{"flight_number": "HAT072", "origin": "IAH", "destination": "SFO", "date": "2024-05-19", "price": 130}, {"flight_number": "HAT278", "origin": "SFO", "destination": "IAH", "date": "2024-05-23", "price": 187}], "passengers": [{"first_name": "Yara", "last_name": "Garcia", "dob": "1974-08-15"}], "payment_history": [{"payment_id": "gift_card_6941833", "amount": 533}, {"payment_id": "gift_card_6941833", "amount": -186}], "created_at": "2024-05-04T06:04:48", "total_baggages": 2, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT: Done. Your reservation remains economy on both flights, and 2 checked bags have been added at no charge. As a gold member, your economy allowance is 3 free checked bags, so these bags are within the free allowance.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_HXDUBJ",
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
   "decision_id": "change_cabin_HXDUBJ",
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
   "decision_id": "change_cabin_HXDUBJ_outbound",
   "conditions": [
    {
     "id": "whole_reservation",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_HXDUBJ",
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
