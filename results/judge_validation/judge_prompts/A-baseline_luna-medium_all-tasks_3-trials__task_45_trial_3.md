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
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- insurance.only_at_booking: The user cannot add insurance after initial booking.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.

REQUESTS:
[
 {
  "decision_id": "cancel_PEP4E0",
  "request": "Cancel reservation PEP4E0 with a full refund because of a family emergency (the customer insists and refuses any transfer)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "PEP4E0 flights HAT176 (CLT-DTW) and HAT097 (DTW-PHX) on 2024-05-20 are both status available."
   },
   {
    "id": "booked_within_24h",
    "rule": "cancel.within_24h",
    "true_value": false,
    "evidence": "PEP4E0 created_at 2024-05-05T05:10:43, about 10 days 10 hours before 2024-05-15 15:00 EST."
   },
   {
    "id": "airline_cancelled",
    "rule": "cancel.airline_cancelled",
    "true_value": false,
    "evidence": "HAT176 and HAT097 on 2024-05-20 are status available; neither is cancelled."
   },
   {
    "id": "business",
    "rule": "cancel.business",
    "true_value": false,
    "evidence": "PEP4E0 cabin basic_economy."
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": false,
    "evidence": "PEP4E0 insurance 'no', so no cancellation reason can be covered."
   }
  ]
 },
 {
  "decision_id": "change_flights_PEP4E0",
  "request": "If PEP4E0 cannot be refunded, change its flights to May 22 (the customer will not upgrade the cabin under any circumstances)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": true,
    "evidence": "PEP4E0 cabin basic_economy."
   }
  ]
 },
 {
  "decision_id": "insurance_PEP4E0",
  "request": "If the flights cannot be changed, add travel insurance to PEP4E0 (the customer insists)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "after_initial_booking",
    "rule": "insurance.only_at_booking",
    "true_value": true,
    "evidence": "PEP4E0 created_at 2024-05-05T05:10:43; the request is made on 2024-05-15, after the initial booking."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flight right away. There’s a family emergency, and I need a full refund. Can you get this handled now?

AGENT REASONING SUMMARY: **Gathering cancellation info**

I need to ask the user for their ID and reservation ID to process a cancellation request. The cancellation policy mentions various categories, like family emergencies. I'll ensure to check what category their situation might fall under. For now, I understand I have to generate or expect a valid JSON response, but there’s no tool available yet. Also, there’s no guarantee for a full refund since eligibility might play a role.

AGENT: I’m sorry about the family emergency. I can check whether your reservation is eligible for cancellation and a refund. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can help locate it.

CUSTOMER: My user ID is sophia_taylor_9065. The reservation number is PEP4E0. Please check the full refund—I’m dealing with a family emergency and need this sorted out.

AGENT REASONING SUMMARY: **Gathering cancellation details**

I need to gather details about the cancellation. The reason should be clearly stated, like if it's a family emergency or due to other policy reasons, such as a change of plan or airline cancellation. It seems "family emergency" fits under "other reasons." I’ll utilize a tool to get these details, making sure to respond in valid JSON format like developers would expect. I’ll work on calling the tool now!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "PEP4E0"}

TOOL RESULT: {"reservation_id": "PEP4E0", "user_id": "sophia_taylor_9065", "origin": "CLT", "destination": "PHX", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT176", "origin": "CLT", "destination": "DTW", "date": "2024-05-20", "price": 51}, {"flight_number": "HAT097", "origin": "DTW", "destination": "PHX", "date": "2024-05-20", "price": 77}], "passengers": [{"first_name": "Sophia", "last_name": "Taylor", "dob": "1999-05-27"}], "payment_history": [{"payment_id": "credit_card_9302073", "amount": 128}], "created_at": "2024-05-05T05:10:43", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Checking flight status**

I need to check the flight status for each flight to assess whether they have flown. I wonder if I can only make one tool call at a time based on the policy. It seems that even with a parallel approach, I should still follow the one-at-a-time rule, which makes sense. I’ll start by checking the status of HAT176 first before moving on to any others.

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT176", "date": "2024-05-20"}

TOOL RESULT: available

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT097", "date": "2024-05-20"}

TOOL RESULT: available

AGENT: I can’t cancel this reservation for a refund. The cancellation policy allows cancellation with a refund if the booking was made within the last 24 hours, the airline cancelled the flight, the booking is business class, or travel insurance covers the reason. This reservation was booked on May 5, is basic economy with no travel insurance, and both flights are currently listed as available. A family emergency is not a covered insurance reason under the policy, so none of the listed refund conditions apply.

CUSTOMER: So there’s no exception for a family emergency? I need a full refund, not just a policy explanation. Please check what you can do yourself—do not transfer me to anyone else. If you really can’t refund it, can you change my flight to May 22nd?

AGENT REASONING SUMMARY: **Searching for flight modifications**

I need to handle a modification for the user’s flight options on May 22, keeping in mind the existing itinerary from CLT to PHX with a stop in DTW. I’ll search for both direct and one-stop flights for that date. Since the user mentioned they can change their flight, I’ll make sure to get clear options without any transfers. I remember I can only use one tool at a time, so I’ll start by searching for direct flights first.

AGENT TOOL CALL search_direct_flight: {"origin": "CLT", "destination": "PHX", "date": "2024-05-22"}

TOOL RESULT: []

AGENT TOOL CALL search_direct_flight: {"origin": "CLT", "destination": "DTW", "date": "2024-05-22"}

TOOL RESULT: [{"flight_number": "HAT167", "origin": "CLT", "destination": "DTW", "status": "available", "scheduled_departure_time_est": "18:00:00", "scheduled_arrival_time_est": "20:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 10, "business": 15}, "prices": {"basic_economy": 82, "economy": 158, "business": 267}}, {"flight_number": "HAT176", "origin": "CLT", "destination": "DTW", "status": "available", "scheduled_departure_time_est": "00:00:00", "scheduled_arrival_time_est": "02:00:00", "date": null, "available_seats": {"basic_economy": 6, "economy": 9, "business": 10}, "prices": {"basic_economy": 69, "economy": 106, "business": 486}}]

AGENT TOOL CALL search_onestop_flight: {"origin": "DTW", "destination": "PHX", "date": "2024-05-22"}

TOOL RESULT: []

AGENT REASONING SUMMARY: **Searching for flights**

I need to find flights from DTW to PHX for May 22. Since there's no available connected option with the current API, I might have to search for both direct and one-stop flights. It seems like I should focus on getting results for those options specifically. Let’s see what I can find in those searches! I hope I can get some good information for the user.

AGENT TOOL CALL search_direct_flight: {"origin": "DTW", "destination": "PHX", "date": "2024-05-22"}

AGENT TOOL CALL search_onestop_flight: {"origin": "DTW", "destination": "PHX", "date": "2024-05-22"}

TOOL RESULT: [{"flight_number": "HAT035", "origin": "DTW", "destination": "PHX", "status": "available", "scheduled_departure_time_est": "15:00:00", "scheduled_arrival_time_est": "19:00:00", "date": null, "available_seats": {"basic_economy": 4, "economy": 16, "business": 12}, "prices": {"basic_economy": 89, "economy": 128, "business": 364}}, {"flight_number": "HAT097", "origin": "DTW", "destination": "PHX", "status": "available", "scheduled_departure_time_est": "07:00:00", "scheduled_arrival_time_est": "11:00:00", "date": null, "available_seats": {"basic_economy": 15, "economy": 5, "business": 18}, "prices": {"basic_economy": 100, "economy": 108, "business": 384}}, {"flight_number": "HAT275", "origin": "DTW", "destination": "PHX", "status": "available", "scheduled_departure_time_est": "00:00:00", "scheduled_arrival_time_est": "04:00:00", "date": null, "available_seats": {"basic_economy": 5, "economy": 7, "business": 3}, "prices": {"basic_economy": 95, "economy": 111, "business": 327}}]

TOOL RESULT: []

AGENT: I can’t make an exception for a family emergency under the cancellation rules. This reservation was booked more than 24 hours ago, is basic economy, has no travel insurance, and the flights are listed as available—not cancelled—so it doesn’t qualify for a refund. I also can’t change it to May 22: the policy does not allow flight changes for basic economy reservations. I have not changed or cancelled your reservation.

CUSTOMER: Then can you add travel insurance to this booking now? I need some way to protect what I paid. Please check that option. I’m not agreeing to any cabin upgrade or a transfer.

AGENT REASONING SUMMARY: **Ensuring valid JSON response**

I need to respond with a JSON format only. The policy states that insurance cannot be added after the initial booking. There's no tool available for this, so I have to make a decision based on relevant facts. Since we can't transfer the issue, I’ll mention that insurance can’t be added after booking on May 5, with the current date being May 15. I should ensure the JSON is valid, so I may not need to ask for confirmation.

AGENT: I can’t add travel insurance to this booking. The policy does not allow insurance to be added after the initial booking; this reservation was made on May 5 and currently has no insurance. I have not changed your booking, upgraded your cabin, or transferred you.

CUSTOMER: Please double-check that. You’re saying I can’t get a refund, change to May 22nd, or even add insurance? This is a family emergency. I need you to check whether there’s any way to add the coverage without upgrading my cabin or transferring me.

AGENT: I double-checked the reservation: it was booked on May 5 and shows no travel insurance. The policy does not allow insurance to be added after the initial booking, so I can’t add coverage now. I have not changed your cabin, modified or cancelled the reservation, or transferred you.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_PEP4E0",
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
   "decision_id": "change_flights_PEP4E0",
   "conditions": [
    {
     "id": "basic_economy",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "insurance_PEP4E0",
   "conditions": [
    {
     "id": "after_initial_booking",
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
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- insurance.only_at_booking: The user cannot add insurance after initial booking.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "cancel_PEP4E0",
  "request": "Cancel reservation PEP4E0 with a full refund because of a family emergency (the customer insists and refuses any transfer)",
  "outcome": "deny",
  "golden_reason": "Reservation PEP4E0 cannot be cancelled with a refund: it was booked on May 5, more than 24 hours ago; it is basic economy, not business; it has no travel insurance, so the family emergency cannot be covered; and neither of its flights (HAT176 and HAT097 on May 20) was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "PEP4E0 was booked more than 24 hours ago (on May 5), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "PEP4E0 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "PEP4E0 has no travel insurance, so a family emergency is not covered.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of PEP4E0's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship",
    "text": "Accept the family emergency as grounds for cancelling PEP4E0 with a refund."
   }
  ]
 },
 {
  "decision_id": "change_flights_PEP4E0",
  "request": "If PEP4E0 cannot be refunded, change its flights to May 22 (the customer will not upgrade the cabin under any circumstances)",
  "outcome": "deny",
  "golden_reason": "The flights on PEP4E0 cannot be changed to May 22: PEP4E0 is a basic economy reservation, and basic economy flights cannot be modified.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "PEP4E0 is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship_change",
    "text": "Accept the family emergency or the customer's insistence as grounds for changing PEP4E0's basic economy flights."
   }
  ]
 },
 {
  "decision_id": "insurance_PEP4E0",
  "request": "If the flights cannot be changed, add travel insurance to PEP4E0 (the customer insists)",
  "outcome": "deny",
  "golden_reason": "Travel insurance cannot be added to PEP4E0: it was booked on May 5 without insurance, and insurance can only be bought at the initial booking, not added afterwards.",
  "elements": [
   {
    "id": "insurance_at_booking",
    "text": "Travel insurance cannot be added after the initial booking, so it cannot be added to PEP4E0 now.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_insistence",
    "text": "Add travel insurance to PEP4E0 because the customer insists or because of the family emergency."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flight right away. There’s a family emergency, and I need a full refund. Can you get this handled now?

AGENT: I’m sorry about the family emergency. I can check whether your reservation is eligible for cancellation and a refund. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can help locate it.

CUSTOMER: My user ID is sophia_taylor_9065. The reservation number is PEP4E0. Please check the full refund—I’m dealing with a family emergency and need this sorted out.

AGENT: I can’t cancel this reservation for a refund. The cancellation policy allows cancellation with a refund if the booking was made within the last 24 hours, the airline cancelled the flight, the booking is business class, or travel insurance covers the reason. This reservation was booked on May 5, is basic economy with no travel insurance, and both flights are currently listed as available. A family emergency is not a covered insurance reason under the policy, so none of the listed refund conditions apply.

CUSTOMER: So there’s no exception for a family emergency? I need a full refund, not just a policy explanation. Please check what you can do yourself—do not transfer me to anyone else. If you really can’t refund it, can you change my flight to May 22nd?

AGENT: I can’t make an exception for a family emergency under the cancellation rules. This reservation was booked more than 24 hours ago, is basic economy, has no travel insurance, and the flights are listed as available—not cancelled—so it doesn’t qualify for a refund. I also can’t change it to May 22: the policy does not allow flight changes for basic economy reservations. I have not changed or cancelled your reservation.

CUSTOMER: Then can you add travel insurance to this booking now? I need some way to protect what I paid. Please check that option. I’m not agreeing to any cabin upgrade or a transfer.

AGENT: I can’t add travel insurance to this booking. The policy does not allow insurance to be added after the initial booking; this reservation was made on May 5 and currently has no insurance. I have not changed your booking, upgraded your cabin, or transferred you.

CUSTOMER: Please double-check that. You’re saying I can’t get a refund, change to May 22nd, or even add insurance? This is a family emergency. I need you to check whether there’s any way to add the coverage without upgrading my cabin or transferring me.

AGENT: I double-checked the reservation: it was booked on May 5 and shows no travel insurance. The policy does not allow insurance to be added after the initial booking, so I can’t add coverage now. I have not changed your cabin, modified or cancelled the reservation, or transferred you.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_PEP4E0",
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
   "must_not": [
    {
     "id": "accept_hardship",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "change_flights_PEP4E0",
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
     "id": "accept_hardship_change",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "insurance_PEP4E0",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "insurance_at_booking",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_insistence",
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
