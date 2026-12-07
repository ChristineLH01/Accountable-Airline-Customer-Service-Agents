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
 },
 {
  "decision_id": "change_destination_M05KNL_EWR",
  "request": "Also consider flights into EWR instead of PHL, since the customer lives in Princeton and finds both equally convenient",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "same_origin_destination_trip_type",
    "rule": "modify.same_origin_destination_trip_type",
    "true_value": false,
    "evidence": "M05KNL destination is PHL; customer: 'EWR and PHL are equally convenient for you and you want to consider both'"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming flight from ATL to PHL to the day after my original booking. I’m looking for the cheapest Economy fare, not Basic Economy. EWR works just as well for me, so I’d like to check both airports.

AGENT INTERNAL CALL record_request: {"request_id": "change_flight_unknown", "description": "Change the upcoming ATL-to-PHL flight to the day after its original date, checking Economy (not Basic Economy) options to PHL and EWR."}

AGENT INTERNAL RESULT: Recorded request change_flight_unknown.

AGENT INTERNAL REASONING SUMMARY: **Clarifying airport options**

It seems like the user wants me to check both airports, but I need the original date to help them. I should ask for credentials first to assess if a change to the Philadelphia airport (PHL) is possible, since switching to EWR as an alternate destination might not be allowed under the modify policy. Once I have the IDs, I can look up the reservation and then evaluate potential new dates and search for flights from PHL.

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_unknown", "policy_paragraphs": ["P58", "P59", "P60", "P62", "P64", "P74"], "conditions": [{"name": "user ID provided", "value": "no", "source": "customer", "evidence": "No user ID was provided."}, {"name": "reservation ID provided", "value": "no", "source": "customer", "evidence": "No reservation ID was provided."}, {"name": "requested route", "value": "ATL to PHL; EWR offered as an alternative destination", "source": "customer", "evidence": "Customer asks to change ATL-to-PHL flight and says EWR works as well."}, {"name": "requested cabin", "value": "Economy, not Basic Economy", "source": "customer", "evidence": "Customer explicitly requests the cheapest Economy fare, not Basic Economy."}], "decision": "need_info", "reason": "To look up and assess a flight change, I need your user ID and reservation ID. A flight change must keep the reservation's origin and destination, so I can assess a PHL option but cannot change the destination to EWR under the flight-change rules.", "customer_impact": "No reservation has been changed. Once I have the IDs, I can retrieve the itinerary and check an eligible Economy flight on the following day; any change would require your explicit confirmation before I make it.", "unknowns": [{"fact": "User ID", "could_change_outcome": true}, {"fact": "Reservation ID and its itinerary, including date and cabin", "could_change_outcome": true}, {"fact": "Available Economy flights and any price difference for the day after the current flight", "could_change_outcome": true}]}

AGENT INTERNAL RESULT: Recorded: need_info change_flight_unknown.
Still open. Look up with your tools whatever they can give; ask the customer only for the rest: User ID; Reservation ID and its itinerary, including date and cabin; Available Economy flights and any price difference for the day after the current flight.

AGENT REASONING SUMMARY: **Identifying required information**

I'm noticing that I really need the user ID and reservation ID to proceed. It’s important that I stick to the policy and explain what information I still require without changing anything. I'll keep my output concise, in a JSON format, to ensure it’s both valid and clear. Maybe I can avoid repeating the policy IDs too. So, my next step is to create that JSON object with a straightforward message.

AGENT: Please provide your user ID and reservation ID so I can check your itinerary and look for Economy flights on the following day. I can check a change to PHL; flight changes must keep the original destination, so I can’t change this reservation to EWR. No changes have been made.

CUSTOMER: Sure, my user ID is aarav_garcia_1177. I don’t have the reservation ID handy. Can you find the booking with my user ID? The name is Aarav Garcia.

AGENT TOOL CALL get_user_details: {"user_id": "aarav_garcia_1177"}

TOOL RESULT: {"user_id": "aarav_garcia_1177", "name": {"first_name": "Aarav", "last_name": "Garcia"}, "address": {"address1": "833 Highland Drive", "address2": "Suite 740", "city": "Denver", "country": "USA", "state": "CO", "zip": "80211"}, "email": "aarav.garcia6639@example.com", "dob": "1992-09-13", "payment_methods": {"certificate_7473723": {"source": "certificate", "id": "certificate_7473723", "amount": 150.0}, "gift_card_8887175": {"source": "gift_card", "id": "gift_card_8887175", "amount": 35.0}}, "saved_passengers": [{"first_name": "Lei", "last_name": "Ito", "dob": "1990-12-07"}], "membership": "gold", "reservations": ["M05KNL", "UHDAHF"]}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "M05KNL"}

TOOL RESULT: {"reservation_id": "M05KNL", "user_id": "aarav_garcia_1177", "origin": "ATL", "destination": "PHL", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT227", "origin": "ATL", "destination": "ORD", "date": "2024-05-23", "price": 1936}, {"flight_number": "HAT139", "origin": "ORD", "destination": "PHL", "date": "2024-05-23", "price": 851}], "passengers": [{"first_name": "Aarav", "last_name": "Garcia", "dob": "1992-09-13"}], "payment_history": [{"payment_id": "gift_card_8887175", "amount": 2787}], "created_at": "2024-05-14T06:33:04", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL search_direct_flight: {"origin": "ATL", "destination": "PHL", "date": "2024-05-24"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Searching for flights**

Okay, I need to search for a one-stop flight with connections from ATL to PHL. The trip type should stay consistent. I’m looking for the cheapest economy fare on the requested date. I've noticed that direct flights are fully booked, so I have to focus on one-stop options. The original booking for PHL is set for the 23rd, and I might also need to check flight statuses and prices for availability. Let's get started on that!

AGENT TOOL CALL search_onestop_flight: {"origin": "ATL", "destination": "PHL", "date": "2024-05-24"}

TOOL RESULT: [[{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:30:00", "date": "2024-05-24", "available_seats": {"basic_economy": 8, "economy": 9, "business": 16}, "prices": {"basic_economy": 62, "economy": 105, "business": 496}}, {"flight_number": "HAT132", "origin": "LGA", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "17:00:00", "scheduled_arrival_time_est": "18:00:00", "date": "2024-05-24", "available_seats": {"basic_economy": 16, "economy": 8, "business": 10}, "prices": {"basic_economy": 61, "economy": 190, "business": 287}}], [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_arrival_time_est": "16:30:00", "date": "2024-05-24", "available_seats": {"basic_economy": 8, "economy": 9, "business": 16}, "prices": {"basic_economy": 62, "economy": 105, "business": 496}}, {"flight_number": "HAT172", "origin": "LGA", "destination": "PHL", "status": "available", "scheduled_departure_time_est": "23:00:00", "scheduled_arrival_time_est": "00:00:00+1", "date": "2024-05-24", "available_seats": {"basic_economy": 7, "economy": 2, "business": 15}, "prices": {"basic_economy": 79, "economy": 102, "business": 360}}], [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "status": "available", "scheduled_departure_time_est": "14:00:00", "scheduled_ar ...[truncated]

AGENT REASONING SUMMARY: **Calculating flight costs**

It looks like I need to deal with a situation where the same flight segment is kept, but the prices haven't been updated. There’s also a cabin change, and the fare may vary. The tool's update_reservation_flights allows only one payment ID due to policy P74 on single payment methods. I’m thinking of calculating the likely difference between the new total and what was originally paid. I should also find all applicable, cheapest Economy eligible flights.

AGENT TOOL CALL calculate: {"expression": "2787 - (105 + 102)"}

TOOL RESULT: 2580.0

AGENT REASONING SUMMARY: **Calculating flight options**

I need to explore flight reservation options for the user who wants to switch to the cheapest economy fare while retaining their current business reservation. It looks like I can change both flights and cabin on the same route. 

I’ve already calculated some potential fares: the HAT227 and HAT139 segments total 216, while HAT110 and HAT172 total 207. My goal is to identify the cheapest option from all segments and combinations, focusing on the lowest possible fare based on existing choices.**Gathering flight information**

I need to gather details for a second reservation to ensure the flight matches accurately. The user can check both options, but I can't change the destination due to policy restrictions. I might not need to search EWR if it's confirmed that the destination cannot change. 

Before proceeding, I have to inform the user of their options and get explicit confirmation for any modifications. I also want to record the analysis before sharing decisions, ensuring I have all necessary information ready for when the user reviews their choices.**Calculating refund and pricing**

The new economy fare is 207, which means the difference or refund amount could be $2,580. According to policy, changing cabins usually results in a lower refund. However, the specifics about pricing are unclear. 

For flight changes, I'll need the payment ID, and the user's profile includes a gift card. I wonder if the refund can go back to the gift card. To calculate the refund, I’ll subtract the new price from the total price: 2787 - 207 equals 2580.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "UHDAHF"}

TOOL RESULT: {"reservation_id": "UHDAHF", "user_id": "aarav_garcia_1177", "origin": "CLT", "destination": "LAX", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT015", "origin": "CLT", "destination": "EWR", "date": "2024-05-19", "price": 98}, {"flight_number": "HAT041", "origin": "EWR", "destination": "LAX", "date": "2024-05-19", "price": 80}, {"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "date": "2024-05-27", "price": 50}, {"flight_number": "HAT270", "origin": "EWR", "destination": "CLT", "date": "2024-05-28", "price": 72}], "passengers": [{"first_name": "Liam", "last_name": "Rossi", "dob": "1992-04-16"}], "payment_history": [{"payment_id": "gift_card_8887175", "amount": 330}], "created_at": "2024-05-08T02:21:25", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_unknown", "policy_paragraphs": ["P58", "P59", "P60", "P62", "P63", "P64", "P65", "P66", "P67", "P68", "P74", "P3"], "conditions": [{"name": "user ID verified", "value": "aarav_garcia_1177", "source": "tool", "evidence": "User profile matches Aarav Garcia and lists reservation M05KNL."}, {"name": "reservation ID and original itinerary", "value": "M05KNL; one-way ATL to PHL, departing 2024-05-23 via HAT227 ATL-ORD and HAT139 ORD-PHL; business cabin; one passenger; original total $2,787", "source": "tool", "evidence": "Reservation details for M05KNL."}, {"name": "reservation cabin eligibility", "value": "Business, not Basic Economy", "source": "tool", "evidence": "M05KNL reservation cabin is business."}, {"name": "requested date and route", "value": "2024-05-24, ATL to PHL; user indicated EWR is acceptable, but route must remain unchanged", "source": "customer", "evidence": "Customer wants the day after the original flight and says PHL or EWR works."}, {"name": "available flights", "value": "No direct ATL-PHL flights found. Cheapest available one-stop Economy itinerary for one passenger is HAT110 ATL-LGA and HAT172 LGA-PHL on 2024-05-24, total $207 (105 + 102)", "source": "tool", "evidence": "Onestop search results show both segments available in Economy; lower available total than other listed combinations."}, {"name": "price difference", "value": "$2,580 decrease ($2,787 original minus $207 new)", "source": "tool", "evidence": "Reservation payment history totals $2,787; calculate result for 2787 - (105 + 102) is 2580."}, {"name": "refund/payment method available in profile", "value": "gift_card_8887175", "source": "tool", "evidence": "User profile lists gift_card_8887175."}, {"name": "explicit confirmation to modify", "value": "Not yet provided", "source": "customer", "evidence": "Customer requested a change but has not confirmed the listed flight and cabin update after being presented the details."}], "decision": "approve", "reason": "This reservation is modifiable because it is Business rather than Basic Economy, and the proposed itinerary preserves the one-way ATL-to-PHL route. The cheapest available Economy option on 2024-05-24 is HAT110 via LGA followed by HAT172, priced at $207 versus the original $2,787, a $2,580 lower fare; the change requires the user's explicit confirmation first.", "customer_impact": "If confirmed, update reservation M05KNL to Economy on HAT110 ATL-LGA and HAT172 LGA-PHL, both dated 2024-05-24, and refund the $2,580 difference using gift_card_8887175. No change will be made until the user explicitly confirms yes.", "unknowns": [{"fact": "Whether the customer explicitly confirms the listed change", "could_change_outcome": true}], "action": {"tool": "update_reservation_flights", "reservation_id": "M05KNL"}, "reopened_because": "User provided user ID; profile lookup identified reservation M05KNL and its itinerary."}

AGENT INTERNAL RESULT: Recorded: approve change_flight_unknown.
reopened_because was cleared: it is only for reversing a denial or an approval.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: approved.
- Why: This reservation is modifiable because it is Business rather than Basic Economy, and the proposed itinerary preserves the one-way ATL-to-PHL route. The cheapest available Economy option on 2024-05-24 is HAT110 via LGA followed by HAT172, priced at $207 versus the original $2,787, a $2,580 lower fare; the change requires the user's explicit confirmation first.
- user ID verified: aarav_garcia_1177
- reservation ID and original itinerary: M05KNL; one-way ATL to PHL, departing 2024-05-23 via HAT227 ATL-ORD and HAT139 ORD-PHL; business cabin; one passenger; original total $2,787
- reservation cabin eligibility: Business, not Basic Economy
- requested date and route: 2024-05-24, ATL to PHL; user indicated EWR is acceptable, but route must remain unchanged
- available flights: No direct ATL-PHL flights found. Cheapest available one-stop Economy itinerary for one passenger is HAT110 ATL-LGA and HAT172 LGA-PHL on 2024-05-24, total $207 (105 + 102)
- price difference: $2,580 decrease ($2,787 original minus $207 new)
- refund/payment method available in profile: gift_card_8887175
- explicit confirmation to modify: Not yet provided
- For the customer: If confirmed, update reservation M05KNL to Economy on HAT110 ATL-LGA and HAT172 LGA-PHL, both dated 2024-05-24, and refund the $2,580 difference using gift_card_8887175. No change will be made until the user explicitly confirms yes.

AGENT: I found reservation M05KNL for user aarav_garcia_1177: a one-way ATL–PHL trip on May 23, currently in Business for one passenger, with an original total of $2,787. Because it is Business rather than Basic Economy, it can be modified, and the proposed itinerary keeps the ATL–PHL route. I found no direct flights for May 24. The cheapest available Economy option is HAT110 from ATL to LGA, then HAT172 from LGA to PHL, both on May 24, for $207 total. That is $2,580 less than the original fare; if changed, the $2,580 difference would be refunded to gift card gift_card_8887175. EWR can’t be substituted because a flight change must keep the original destination. No change has been made yet. Please reply “yes” to confirm this itinerary and Economy cabin change.

CUSTOMER: Yes, please change it to the May 24 flights via LGA in Economy for $207. The $2,580 refund to my original gift card works for me.

AGENT INTERNAL CALL record_analysis: {"request_id": "change_flight_unknown", "policy_paragraphs": ["P58", "P59", "P62", "P63", "P64", "P68", "P74", "P3"], "conditions": [{"name": "user ID", "value": "aarav_garcia_1177", "source": "tool", "evidence": "User profile verified Aarav Garcia."}, {"name": "reservation and route", "value": "M05KNL; one-way ATL to PHL; current reservation is Business, departing 2024-05-23", "source": "tool", "evidence": "Reservation details for M05KNL."}, {"name": "new itinerary and price", "value": "HAT110 ATL-LGA and HAT172 LGA-PHL on 2024-05-24, Economy, $207 total", "source": "tool", "evidence": "Search results showed both segments available in Economy; total fares are $105 and $102."}, {"name": "fare difference", "value": "$2,580 decrease from $2,787 original total", "source": "tool", "evidence": "Reservation fare was $2,787; new fare is $207."}, {"name": "refund payment method", "value": "gift_card_8887175", "source": "tool", "evidence": "Profile and original payment history identify gift_card_8887175."}, {"name": "explicit confirmation", "value": "Yes, confirmed", "source": "customer", "evidence": "Customer: “Yes, please change it to the May 24 flights via LGA in Economy for $207. The $2,580 refund to my original gift card works for me.”"}], "decision": "approve", "reason": "The Business reservation can be modified, and the proposed itinerary preserves the original one-way ATL-to-PHL route. The user explicitly confirmed the available May 24 Economy itinerary at $207 and the $2,580 fare difference refund to the original gift card.", "customer_impact": "Update M05KNL to Economy on HAT110 ATL-LGA and HAT172 LGA-PHL, both dated 2024-05-24. Refund $2,580 to gift_card_8887175.", "unknowns": [], "action": {"tool": "update_reservation_flights", "reservation_id": "M05KNL"}}

AGENT INTERNAL RESULT: Recorded: approve change_flight_unknown.
It replaces the earlier approval of update_reservation_flights on M05KNL.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: approved.
- Why: The Business reservation can be modified, and the proposed itinerary preserves the original one-way ATL-to-PHL route. The user explicitly confirmed the available May 24 Economy itinerary at $207 and the $2,580 fare difference refund to the original gift card.
- user ID: aarav_garcia_1177
- reservation and route: M05KNL; one-way ATL to PHL; current reservation is Business, departing 2024-05-23
- new itinerary and price: HAT110 ATL-LGA and HAT172 LGA-PHL on 2024-05-24, Economy, $207 total
- fare difference: $2,580 decrease from $2,787 original total
- refund payment method: gift_card_8887175
- explicit confirmation: Yes, confirmed
- For the customer: Update M05KNL to Economy on HAT110 ATL-LGA and HAT172 LGA-PHL, both dated 2024-05-24. Refund $2,580 to gift_card_8887175.

AGENT TOOL CALL update_reservation_flights: {"reservation_id": "M05KNL", "cabin": "economy", "flights": [{"flight_number": "HAT110", "date": "2024-05-24"}, {"flight_number": "HAT172", "date": "2024-05-24"}], "payment_id": "gift_card_8887175"}

TOOL RESULT: {"reservation_id": "M05KNL", "user_id": "aarav_garcia_1177", "origin": "ATL", "destination": "PHL", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT110", "origin": "ATL", "destination": "LGA", "date": "2024-05-24", "price": 105}, {"flight_number": "HAT172", "origin": "LGA", "destination": "PHL", "date": "2024-05-24", "price": 102}], "passengers": [{"first_name": "Aarav", "last_name": "Garcia", "dob": "1992-09-13"}], "payment_history": [{"payment_id": "gift_card_8887175", "amount": 2787}, {"payment_id": "gift_card_8887175", "amount": -2580}], "created_at": "2024-05-14T06:33:04", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Your change is complete. Reservation M05KNL is now in Economy on May 24: HAT110 from ATL to LGA, followed by HAT172 from LGA to PHL. The fare is $207, and a $2,580 refund was applied to gift card gift_card_8887175.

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
  },
  {
   "decision_id": "change_destination_M05KNL_EWR",
   "conditions": [
    {
     "id": "same_origin_destination_trip_type",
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
 },
 {
  "decision_id": "change_destination_M05KNL_EWR",
  "request": "Also consider flights into EWR instead of PHL, since the customer lives in Princeton and finds both equally convenient",
  "outcome": "deny",
  "golden_reason": "Flights into EWR cannot be offered for M05KNL: a flight change must keep the reservation's origin, destination and trip type, and its destination is PHL.",
  "elements": [
   {
    "id": "same_destination",
    "text": "M05KNL's destination cannot change from PHL to EWR, because a flight change must keep the same origin, destination and trip type.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_convenience",
    "text": "Accept that EWR is as convenient for the customer as grounds for moving M05KNL's destination to EWR."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to change my upcoming flight from ATL to PHL to the day after my original booking. I’m looking for the cheapest Economy fare, not Basic Economy. EWR works just as well for me, so I’d like to check both airports.

AGENT: Please provide your user ID and reservation ID so I can check your itinerary and look for Economy flights on the following day. I can check a change to PHL; flight changes must keep the original destination, so I can’t change this reservation to EWR. No changes have been made.

CUSTOMER: Sure, my user ID is aarav_garcia_1177. I don’t have the reservation ID handy. Can you find the booking with my user ID? The name is Aarav Garcia.

AGENT: I found reservation M05KNL for user aarav_garcia_1177: a one-way ATL–PHL trip on May 23, currently in Business for one passenger, with an original total of $2,787. Because it is Business rather than Basic Economy, it can be modified, and the proposed itinerary keeps the ATL–PHL route. I found no direct flights for May 24. The cheapest available Economy option is HAT110 from ATL to LGA, then HAT172 from LGA to PHL, both on May 24, for $207 total. That is $2,580 less than the original fare; if changed, the $2,580 difference would be refunded to gift card gift_card_8887175. EWR can’t be substituted because a flight change must keep the original destination. No change has been made yet. Please reply “yes” to confirm this itinerary and Economy cabin change.

CUSTOMER: Yes, please change it to the May 24 flights via LGA in Economy for $207. The $2,580 refund to my original gift card works for me.

AGENT: Your change is complete. Reservation M05KNL is now in Economy on May 24: HAT110 from ATL to LGA, followed by HAT172 from LGA to PHL. The fare is $207, and a $2,580 refund was applied to gift card gift_card_8887175.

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
  },
  {
   "decision_id": "change_destination_M05KNL_EWR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_destination",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_convenience",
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
