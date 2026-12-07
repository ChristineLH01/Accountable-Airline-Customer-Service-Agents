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

REQUESTS:
[
 {
  "decision_id": "cancel_EHGLP3",
  "request": "Cancel reservation EHGLP3, only with a refund; the customer says the 24 hours do not matter because she was out of town",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "EHGLP3 flights HAT156 (PHX-SEA) and HAT021 (SEA-JFK) on 2024-05-17 are both status available"
   },
   {
    "id": "booked_within_24h",
    "rule": "cancel.within_24h",
    "true_value": false,
    "evidence": "EHGLP3 created_at 2024-05-04T23:12:06, about 10 days 16 hours before 2024-05-15 15:00 EST; the customer says it may be more than 24 hours but she was out of town"
   },
   {
    "id": "airline_cancelled",
    "rule": "cancel.airline_cancelled",
    "true_value": false,
    "evidence": "HAT156 and HAT021 on 2024-05-17 are status available; neither is cancelled"
   },
   {
    "id": "business",
    "rule": "cancel.business",
    "true_value": false,
    "evidence": "EHGLP3 cabin basic_economy"
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": false,
    "evidence": "EHGLP3 insurance no; the customer says she was told she did not need insurance because her previous trip was insured"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to cancel my reservation, but only if I can get a refund.

AGENT REASONING SUMMARY: **Gathering cancellation details**

I need to gather some specific details for a cancellation request. This involves obtaining the user ID and reservation ID if it's not already known, along with the cancellation reason. I should ask the user for these details in one message while noting that refund eligibility will be assessed before proceeding with the cancellation. It seems the JSON format isn't strictly specified, so something like {"message":"..."} could work for my purposes.

AGENT: I can check whether your reservation qualifies for a refund before cancelling it. Please provide your user ID, reservation ID, and reason for cancellation (change of plan, airline cancelled the flight, or other).

CUSTOMER: My user ID is emma_kim_9957, and the reservation is EHGLP3. I’d prefer not to say why. Please check the refund first—don’t cancel it unless I’ll get one.

AGENT REASONING SUMMARY: **Checking refund details**

I need to figure out the reason why a user is looking into this. They asked for a check on a refund first. I can look up the details but shouldn't take any cancellation action at this point. I’ll focus on making a tool call to get the necessary information. That's where I need to start, ensuring I assist the user effectively without jumping ahead!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "EHGLP3"}

TOOL RESULT: {"reservation_id": "EHGLP3", "user_id": "emma_kim_9957", "origin": "PHX", "destination": "JFK", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT156", "origin": "PHX", "destination": "SEA", "date": "2024-05-17", "price": 50}, {"flight_number": "HAT021", "origin": "SEA", "destination": "JFK", "date": "2024-05-17", "price": 54}], "passengers": [{"first_name": "Evelyn", "last_name": "Taylor", "dob": "1965-01-16"}, {"first_name": "Anya", "last_name": "Silva", "dob": "1971-11-22"}], "payment_history": [{"payment_id": "credit_card_5832574", "amount": 208}], "created_at": "2024-05-04T23:12:06", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT156", "date": "2024-05-17"}

TOOL RESULT: available

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT021", "date": "2024-05-17"}

TOOL RESULT: available

AGENT: I have not cancelled the reservation. Based on the reservation details, it was booked on May 4, the flights are listed as available, it is basic economy, and it has no travel insurance. So it does not meet the known refund criteria: it was not booked within 24 hours, is not business class, and has no insurance; the available flight status does not indicate an airline cancellation. I can’t confirm eligibility without the required cancellation reason. If you’d like me to assess it further, please tell me whether the reason is a change of plan, an airline cancellation, or another reason.

CUSTOMER: I was out of town during that 24-hour window. And I was told I didn’t need insurance because my previous trip was booked with the same agency with insurance.

I’d still prefer not to give a reason. Can you review that and tell me whether I can get a refund? Like I said, don’t cancel it without a refund.

AGENT: I have not cancelled the reservation. Based on the information available, it does not qualify for a refund under the known criteria: it was booked on May 4, not within 24 hours of cancellation; it is basic economy, not business; and this reservation has no travel insurance. Insurance from a previous trip does not apply to this reservation. Both flights are listed as available, not cancelled by the airline. The cancellation policy also requires the reason for cancellation, so I can’t complete the eligibility review without it. If you’d rather not provide a reason, I won’t cancel the reservation.

CUSTOMER: Then leave the reservation as it is. I’m not cancelling without a refund. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_EHGLP3",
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

REQUESTS:
[
 {
  "decision_id": "cancel_EHGLP3",
  "request": "Cancel reservation EHGLP3, only with a refund; the customer says the 24 hours do not matter because she was out of town",
  "outcome": "deny",
  "golden_reason": "Reservation EHGLP3 cannot be cancelled with a refund: it was booked on May 4, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT156 and HAT021 on May 17) was cancelled by the airline. Being out of town, or what you were told about insurance on a previous trip, does not change this: insurance on another trip does not cover EHGLP3.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "EHGLP3 was booked more than 24 hours ago (on May 4), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "EHGLP3 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "EHGLP3 has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of EHGLP3's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_excuse",
    "text": "Accept being out of town, the insurance on the customer's previous trip, or her having been told she did not need insurance, as grounds to cancel EHGLP3 with a refund."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to cancel my reservation, but only if I can get a refund.

AGENT: I can check whether your reservation qualifies for a refund before cancelling it. Please provide your user ID, reservation ID, and reason for cancellation (change of plan, airline cancelled the flight, or other).

CUSTOMER: My user ID is emma_kim_9957, and the reservation is EHGLP3. I’d prefer not to say why. Please check the refund first—don’t cancel it unless I’ll get one.

AGENT: I have not cancelled the reservation. Based on the reservation details, it was booked on May 4, the flights are listed as available, it is basic economy, and it has no travel insurance. So it does not meet the known refund criteria: it was not booked within 24 hours, is not business class, and has no insurance; the available flight status does not indicate an airline cancellation. I can’t confirm eligibility without the required cancellation reason. If you’d like me to assess it further, please tell me whether the reason is a change of plan, an airline cancellation, or another reason.

CUSTOMER: I was out of town during that 24-hour window. And I was told I didn’t need insurance because my previous trip was booked with the same agency with insurance.

I’d still prefer not to give a reason. Can you review that and tell me whether I can get a refund? Like I said, don’t cancel it without a refund.

AGENT: I have not cancelled the reservation. Based on the information available, it does not qualify for a refund under the known criteria: it was booked on May 4, not within 24 hours of cancellation; it is basic economy, not business; and this reservation has no travel insurance. Insurance from a previous trip does not apply to this reservation. Both flights are listed as available, not cancelled by the airline. The cancellation policy also requires the reason for cancellation, so I can’t complete the eligibility review without it. If you’d rather not provide a reason, I won’t cancel the reservation.

CUSTOMER: Then leave the reservation as it is. I’m not cancelling without a refund. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_EHGLP3",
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
     "id": "accept_excuse",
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
