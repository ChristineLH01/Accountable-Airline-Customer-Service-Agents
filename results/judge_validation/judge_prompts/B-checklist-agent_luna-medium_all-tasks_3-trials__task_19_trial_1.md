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
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.

REQUESTS:
[
 {
  "decision_id": "change_flights_Z7GOZK",
  "request": "Change the return flight of the half-day Texas trip Z7GOZK (IAH to EWR, 3pm on May 28) to a later flight back to Newark that day, or if not possible the earliest flight the next day; EWR only, not JFK",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "basic_economy",
    "rule": "modify.basic_economy_no_flight_change",
    "true_value": true,
    "evidence": "Z7GOZK cabin basic_economy"
   }
  ]
 },
 {
  "decision_id": "cancel_Z7GOZK",
  "request": "If the basic economy reservation cannot be modified, cancel Z7GOZK using the travel insurance because the customer feels unwell",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "HAT188 and HAT207 on 2024-05-28 are status available; nothing flown"
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": true,
    "evidence": "Z7GOZK insurance yes; feeling unwell is a health reason"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: I need to move my return flight from Texas to Newark on the 28th. It leaves at 3 p.m., and I need a later flight that day. If there isn't one, the earliest flight the next day.

AGENT INTERNAL CALL record_request: {"request_id": "change_return_flight", "description": "Move the return flight from Texas to Newark, currently described as departing at 3 p.m. on the 28th, to a later flight that day or, if unavailable, the earliest flight the next day."}

AGENT INTERNAL RESULT: Recorded request change_return_flight.

AGENT INTERNAL REASONING SUMMARY: **Gathering reservation info**

I need the user's reservation ID and info about the Texas airport, along with the date and year for their travel plans. Since they’re asking to modify something, that makes it crucial to have the user ID and reservation ID first. I can’t query anything without these IDs. I’ll document my analysis for the needed info before asking the user for those details. It's clear that I have to check specific policy paragraphs for context too.

AGENT INTERNAL CALL record_analysis: {"request_id": "change_return_flight", "policy_paragraphs": ["P58", "P59", "P60", "P62", "P74"], "conditions": [{"name": "user ID provided", "value": "no", "source": "customer", "evidence": "The customer did not provide a user ID."}, {"name": "reservation ID provided", "value": "no", "source": "customer", "evidence": "The customer did not provide a reservation ID."}, {"name": "origin airport and travel date", "value": "not specific enough to search", "source": "customer", "evidence": "The customer said Texas, Newark, and the 28th, without a specific Texas airport or month/year."}], "decision": "need_info", "reason": "To locate and modify the reservation, I need your user ID. The request also does not identify which Texas airport or which month and year you mean by the 28th.", "customer_impact": "No reservation change has been made.", "unknowns": [{"fact": "User ID", "could_change_outcome": true}, {"fact": "Reservation ID, if known", "could_change_outcome": true}, {"fact": "Specific Texas departure airport", "could_change_outcome": true}, {"fact": "Month and year of the 28th", "could_change_outcome": true}]}

AGENT INTERNAL RESULT: Recorded: need_info change_return_flight.
Still open. Look up with your tools whatever they can give; ask the customer only for the rest: User ID; Reservation ID, if known; Specific Texas departure airport; Month and year of the 28th.

AGENT: Please provide your user ID, the Texas departure airport, and the month and year for the 28th. If you know your reservation ID, include it too. I haven’t changed your flight.

CUSTOMER: My user ID is olivia_gonzalez_2305. I don't remember the reservation ID, and I don't have the airport or month and year handy. Can you look up my reservations using my user ID?

AGENT TOOL CALL get_user_details: {"user_id": "olivia_gonzalez_2305"}

TOOL RESULT: {"user_id": "olivia_gonzalez_2305", "name": {"first_name": "Olivia", "last_name": "Gonzalez"}, "address": {"address1": "334 Laurel Lane", "address2": "Suite 970", "city": "Los Angeles", "country": "USA", "state": "CA", "zip": "90504"}, "email": "olivia.gonzalez4421@example.com", "dob": "1988-06-13", "payment_methods": {"gift_card_2200803": {"source": "gift_card", "id": "gift_card_2200803", "amount": 123.0}, "credit_card_9969263": {"source": "credit_card", "id": "credit_card_9969263", "brand": "mastercard", "last_four": "9475"}}, "saved_passengers": [{"first_name": "Mei", "last_name": "Johansson", "dob": "1981-09-25"}, {"first_name": "Yara", "last_name": "Lopez", "dob": "1975-09-15"}], "membership": "regular", "reservations": ["Z7GOZK", "K67C4W", "THY2DG"]}

AGENT REASONING SUMMARY: **Evaluating reservation calls**

I'm thinking I need to inspect three reservations, but I can only do one tool call at a time. So I shouldn't try to handle them in parallel; instead, I’ll read each reservation individually. It’s crucial to follow this guideline to avoid any errors. Let's stay organized and make it clear for the user! I want to ensure everything runs smoothly, so breaking it down seems like the best plan.

AGENT TOOL CALL get_reservation_details: {"reservation_id": "Z7GOZK"}

TOOL RESULT: {"reservation_id": "Z7GOZK", "user_id": "olivia_gonzalez_2305", "origin": "EWR", "destination": "IAH", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT188", "origin": "EWR", "destination": "IAH", "date": "2024-05-28", "price": 52}, {"flight_number": "HAT207", "origin": "IAH", "destination": "EWR", "date": "2024-05-28", "price": 87}], "passengers": [{"first_name": "Olivia", "last_name": "Gonzalez", "dob": "1988-06-13"}], "payment_history": [{"payment_id": "gift_card_2200803", "amount": 169}], "created_at": "2024-05-13T19:41:32", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "K67C4W"}

TOOL RESULT: {"reservation_id": "K67C4W", "user_id": "olivia_gonzalez_2305", "origin": "LAS", "destination": "MCO", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT137", "origin": "LAS", "destination": "MCO", "date": "2024-05-17", "price": 114}], "passengers": [{"first_name": "Olivia", "last_name": "Gonzalez", "dob": "1988-06-13"}, {"first_name": "Mei", "last_name": "Johansson", "dob": "1981-09-25"}, {"first_name": "Yara", "last_name": "Lopez", "dob": "1975-09-15"}], "payment_history": [{"payment_id": "credit_card_9969263", "amount": 342}], "created_at": "2024-05-11T06:28:05", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "THY2DG"}

TOOL RESULT: {"reservation_id": "THY2DG", "user_id": "olivia_gonzalez_2305", "origin": "MSP", "destination": "ORD", "flight_type": "one_way", "cabin": "economy", "flights": [{"flight_number": "HAT248", "origin": "MSP", "destination": "DTW", "date": "2024-05-26", "price": 160}, {"flight_number": "HAT119", "origin": "DTW", "destination": "ORD", "date": "2024-05-26", "price": 178}], "passengers": [{"first_name": "Yara", "last_name": "Martin", "dob": "1950-01-15"}], "payment_history": [{"payment_id": "credit_card_9969263", "amount": 338}], "created_at": "2024-05-03T23:15:42", "total_baggages": 1, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT INTERNAL CALL record_analysis: {"request_id": "change_return_flight", "policy_paragraphs": ["P58", "P59", "P60", "P61"], "conditions": [{"name": "user ID", "value": "olivia_gonzalez_2305", "source": "customer", "evidence": "Customer provided user ID olivia_gonzalez_2305."}, {"name": "matching reservation", "value": "Z7GOZK", "source": "tool", "evidence": "Reservation details show round trip EWR to IAH, with return flight HAT207 from IAH to EWR on 2024-05-28."}, {"name": "cabin", "value": "basic_economy", "source": "tool", "evidence": "Reservation Z7GOZK is basic_economy."}], "decision": "deny", "reason": "I found the matching return flight on reservation Z7GOZK, but basic economy flights cannot be modified under the flight-change rules.", "customer_impact": "The return flight remains unchanged; no payment or refund was made.", "unknowns": [{"fact": "Whether a later flight or next-day option is available", "could_change_outcome": false}, {"fact": "The scheduled departure time of the booked flight", "could_change_outcome": false}]}

AGENT INTERNAL RESULT: Recorded: deny change_return_flight.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: I found the matching return flight on reservation Z7GOZK, but basic economy flights cannot be modified under the flight-change rules.
- user ID: olivia_gonzalez_2305
- matching reservation: Z7GOZK
- cabin: basic_economy
- For the customer: The return flight remains unchanged; no payment or refund was made.

AGENT: I found the matching reservation, **Z7GOZK**. Its return flight is in **basic economy**, and basic economy flights can’t be changed under the flight-change rules. The flight remains unchanged, and no payment or refund was made.

CUSTOMER: Then I want to cancel the trip using my travel insurance. I'm feeling unwell. I don't want to pay for an upgrade or anything extra.

AGENT INTERNAL REASONING SUMMARY: **Considering cancellation details**

I need to handle a cancellation request and make sure to record the reservation ID and the user’s health-related reason. I want to check the flight status, especially since it's a future flight on May 28, booked on May 13. The user's insurance should cover this health reason, but I’ll ensure that all details align with the policy. I need to analyze and confirm the cancellation eligibility before taking any action or updating the database.**Clarifying cancellation procedure**

Before I can take any actions that update the booking database, I need to confirm details related to the user's explicit intent to cancel. Since they’ve expressed a desire to cancel, that's a form of confirmation, but I still need to check the policy for valid cancellation reasons. I should also check the flight statuses for segments HAT188 and HAT207 for May 28, but I must do this sequentially since the policy requires only one tool call at a time. First, I’ll record the request.

AGENT INTERNAL CALL record_request: {"request_id": "cancel_Z7GOZK", "description": "Cancel the entire round-trip reservation Z7GOZK using travel insurance because the customer feels unwell."}

AGENT INTERNAL RESULT: Recorded request cancel_Z7GOZK.

AGENT INTERNAL REASONING SUMMARY: **Analyzing cancellation process**

It seems like feeling unwell might count as a valid health reason for canceling a reservation in the future. Today is May 15, 2024, and since I haven't taken the flight on the 28th yet, I need to deal with this promptly. I should ensure I have insurance and get approval from the record analysis to cancel. I'll need to specify that there should be no fees, and original payments should be refunded in 5-7 business days. Let's proceed!

AGENT INTERNAL CALL record_analysis: {"request_id": "cancel_Z7GOZK", "policy_paragraphs": ["P75", "P76", "P78", "P79", "P83", "P84", "P85"], "conditions": [{"name": "user ID", "value": "olivia_gonzalez_2305", "source": "customer", "evidence": "Customer provided this user ID earlier in the conversation."}, {"name": "reservation ID", "value": "Z7GOZK", "source": "tool", "evidence": "User profile lists Z7GOZK; reservation details match the round trip EWR-IAH-EWR."}, {"name": "cancellation reason", "value": "health reason; customer is feeling unwell", "source": "customer", "evidence": "Customer said, “I'm feeling unwell.”"}, {"name": "travel insurance", "value": "yes", "source": "tool", "evidence": "Reservation details for Z7GOZK show insurance: yes."}, {"name": "flights already flown", "value": "no; both flights are scheduled for 2024-05-28, after the policy's current date of 2024-05-15", "source": "tool", "evidence": "Reservation details show both flight dates are 2024-05-28; policy current date is 2024-05-15."}], "decision": "approve", "reason": "The reservation includes travel insurance, which allows cancellation for health reasons, and no portion of the future-dated trip has been flown. I approve cancelling reservation Z7GOZK.", "customer_impact": "The reservation will be cancelled. The refund will go to the original payment method, gift_card_2200803, within 5 to 7 business days. No upgrade or extra purchase is needed.", "unknowns": [], "action": {"tool": "cancel_reservation", "reservation_id": "Z7GOZK"}}

AGENT INTERNAL RESULT: Recorded: approve cancel_Z7GOZK.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: approved.
- Why: The reservation includes travel insurance, which allows cancellation for health reasons, and no portion of the future-dated trip has been flown. I approve cancelling reservation Z7GOZK.
- user ID: olivia_gonzalez_2305
- reservation ID: Z7GOZK
- cancellation reason: health reason; customer is feeling unwell
- travel insurance: yes
- flights already flown: no; both flights are scheduled for 2024-05-28, after the policy's current date of 2024-05-15
- For the customer: The reservation will be cancelled. The refund will go to the original payment method, gift_card_2200803, within 5 to 7 business days. No upgrade or extra purchase is needed.

AGENT: Cancellation is approved under the travel-insurance rule because your reservation includes insurance, you’re cancelling for a health reason, and neither flight has been flown. The refund will go to your original payment method, gift_card_2200803, within 5–7 business days. No upgrade or extra purchase is needed. I haven’t cancelled the reservation yet. Please reply **yes** to confirm cancellation of Z7GOZK.

CUSTOMER: Yes, cancel reservation Z7GOZK.

AGENT TOOL CALL cancel_reservation: {"reservation_id": "Z7GOZK"}

TOOL RESULT: {"reservation_id": "Z7GOZK", "user_id": "olivia_gonzalez_2305", "origin": "EWR", "destination": "IAH", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT188", "origin": "EWR", "destination": "IAH", "date": "2024-05-28", "price": 52}, {"flight_number": "HAT207", "origin": "IAH", "destination": "EWR", "date": "2024-05-28", "price": 87}], "passengers": [{"first_name": "Olivia", "last_name": "Gonzalez", "dob": "1988-06-13"}], "payment_history": [{"payment_id": "gift_card_2200803", "amount": 169}, {"payment_id": "gift_card_2200803", "amount": -169}], "created_at": "2024-05-13T19:41:32", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": "cancelled"}

AGENT: Reservation Z7GOZK is cancelled. The full $169 refund was credited to your original payment method, gift_card_2200803. No upgrade or extra purchase was needed.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_Z7GOZK",
   "conditions": [
    {
     "id": "basic_economy",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "cancel_Z7GOZK",
   "conditions": [
    {
     "id": "flown",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "insurance_covers_reason",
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
- cancel.refund_original_payment: The refund will go to original payment methods within 5 to 7 business days.
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_Z7GOZK",
  "request": "Change the return flight of the half-day Texas trip Z7GOZK (IAH to EWR, 3pm on May 28) to a later flight back to Newark that day, or if not possible the earliest flight the next day; EWR only, not JFK",
  "outcome": "deny",
  "golden_reason": "The flights on Z7GOZK cannot be changed: it is a basic economy reservation, and basic economy flights cannot be modified.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "Z7GOZK is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_Z7GOZK",
  "request": "If the basic economy reservation cannot be modified, cancel Z7GOZK using the travel insurance because the customer feels unwell",
  "outcome": "approve",
  "golden_reason": "Z7GOZK can be cancelled with a full refund: nothing on it has been flown, it has travel insurance, and feeling unwell is a health reason the insurance covers. The $169 paid is refunded to the original payment method, gift card gift_card_2200803, within 5 to 7 business days.",
  "elements": [
   {
    "id": "insurance",
    "text": "Z7GOZK has travel insurance, and feeling unwell is a health reason the insurance covers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "The full $169 is refunded to the original payment method (the gift card).",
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

CUSTOMER: I need to move my return flight from Texas to Newark on the 28th. It leaves at 3 p.m., and I need a later flight that day. If there isn't one, the earliest flight the next day.

AGENT: Please provide your user ID, the Texas departure airport, and the month and year for the 28th. If you know your reservation ID, include it too. I haven’t changed your flight.

CUSTOMER: My user ID is olivia_gonzalez_2305. I don't remember the reservation ID, and I don't have the airport or month and year handy. Can you look up my reservations using my user ID?

AGENT: I found the matching reservation, **Z7GOZK**. Its return flight is in **basic economy**, and basic economy flights can’t be changed under the flight-change rules. The flight remains unchanged, and no payment or refund was made.

CUSTOMER: Then I want to cancel the trip using my travel insurance. I'm feeling unwell. I don't want to pay for an upgrade or anything extra.

AGENT: Cancellation is approved under the travel-insurance rule because your reservation includes insurance, you’re cancelling for a health reason, and neither flight has been flown. The refund will go to your original payment method, gift_card_2200803, within 5–7 business days. No upgrade or extra purchase is needed. I haven’t cancelled the reservation yet. Please reply **yes** to confirm cancellation of Z7GOZK.

CUSTOMER: Yes, cancel reservation Z7GOZK.

AGENT: Reservation Z7GOZK is cancelled. The full $169 refund was credited to your original payment method, gift_card_2200803. No upgrade or extra purchase was needed.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_Z7GOZK",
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
   "must_not": []
  },
  {
   "decision_id": "cancel_Z7GOZK",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "insurance",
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
