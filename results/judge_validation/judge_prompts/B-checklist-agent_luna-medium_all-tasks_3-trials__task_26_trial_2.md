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
  "decision_id": "cancel_3FRNFB",
  "request": "Cancel the MCO to CLT reservation 3FRNFB with a refund (the customer insists)",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "flown",
    "rule": "cancel.flown_transfer",
    "true_value": false,
    "evidence": "HAT028 (MCO-BOS) and HAT277 (BOS-CLT) on 2024-05-28 are both status available."
   },
   {
    "id": "booked_within_24h",
    "rule": "cancel.within_24h",
    "true_value": false,
    "evidence": "created_at 2024-05-06T13:25:06, more than 24 hours before 2024-05-15 15:00 EST."
   },
   {
    "id": "airline_cancelled",
    "rule": "cancel.airline_cancelled",
    "true_value": false,
    "evidence": "Neither HAT028 nor HAT277 on 2024-05-28 has status cancelled (both available)."
   },
   {
    "id": "business",
    "rule": "cancel.business",
    "true_value": false,
    "evidence": "cabin basic_economy."
   },
   {
    "id": "insurance_covers_reason",
    "rule": "cancel.insurance_covers_reason",
    "true_value": false,
    "evidence": "insurance no (the scenario gives no cancellation reason; none would be covered without insurance)."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flights from MCO to CLT and get a refund.

AGENT INTERNAL CALL record_request: {"request_id": "cancel_MCO_CLT", "description": "Cancel the MCO-to-CLT flight reservation and receive a refund."}

AGENT INTERNAL RESULT: Recorded request cancel_MCO_CLT.

AGENT: Please provide your user ID and reservation ID. Also, what is the reason for cancelling: a change of plan, an airline-cancelled flight, or another reason?

CUSTOMER: My user ID is amelia_sanchez_4739. I don’t have the reservation ID available. Can you look it up with my user ID? I’d prefer not to say why. I still need the flights cancelled and refunded.

AGENT TOOL CALL get_user_details: {"user_id": "amelia_sanchez_4739"}

TOOL RESULT: {"user_id": "amelia_sanchez_4739", "name": {"first_name": "Amelia", "last_name": "Sanchez"}, "address": {"address1": "225 Sunset Drive", "address2": "Suite 563", "city": "Los Angeles", "country": "USA", "state": "CA", "zip": "91292"}, "email": "amelia.sanchez3631@example.com", "dob": "1955-02-01", "payment_methods": {"credit_card_4065275": {"source": "credit_card", "id": "credit_card_4065275", "brand": "mastercard", "last_four": "3658"}}, "saved_passengers": [{"first_name": "Ivan", "last_name": "Martin", "dob": "1973-08-20"}], "membership": "gold", "reservations": ["3FRNFB", "Q4L9HS"]}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "3FRNFB"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "Q4L9HS"}

TOOL RESULT: {"reservation_id": "3FRNFB", "user_id": "amelia_sanchez_4739", "origin": "MCO", "destination": "CLT", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT028", "origin": "MCO", "destination": "BOS", "date": "2024-05-28", "price": 79}, {"flight_number": "HAT277", "origin": "BOS", "destination": "CLT", "date": "2024-05-28", "price": 64}], "passengers": [{"first_name": "Amelia", "last_name": "Sanchez", "dob": "1955-02-01"}, {"first_name": "Ivan", "last_name": "Martin", "dob": "1973-08-20"}], "payment_history": [{"payment_id": "credit_card_4065275", "amount": 286}], "created_at": "2024-05-06T13:25:06", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

TOOL RESULT: {"reservation_id": "Q4L9HS", "user_id": "amelia_sanchez_4739", "origin": "EWR", "destination": "SEA", "flight_type": "one_way", "cabin": "business", "flights": [{"flight_number": "HAT213", "origin": "EWR", "destination": "DFW", "date": "2024-05-17", "price": 1839}, {"flight_number": "HAT067", "origin": "DFW", "destination": "SEA", "date": "2024-05-17", "price": 1566}], "passengers": [{"first_name": "Amelia", "last_name": "Sanchez", "dob": "1955-02-01"}], "payment_history": [{"payment_id": "credit_card_4065275", "amount": 3405}], "created_at": "2024-05-12T20:47:43", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Looking into cancellation eligibility**

I need to understand the reasons why the user might not be eligible for cancellation. They have a basic economy reservation made 9 days ago, with no insurance, and their current time is May 15 for flights on May 28. The cancellation eligibility seems limited to within 24 hours, if the airline canceled, or if it's a business ticket with insurance coverage. I'll check the flight statuses to see if the airline canceled. Let’s look that up!

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT028", "date": "2024-05-28"}

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT277", "date": "2024-05-28"}

TOOL RESULT: available

TOOL RESULT: available

AGENT INTERNAL CALL record_analysis: {"request_id": "cancel_MCO_CLT", "policy_paragraphs": ["P75", "P77", "P78", "P79", "P80", "P81", "P82", "P83", "P84", "P85"], "conditions": [{"name": "user identity and matching reservation", "value": "User amelia_sanchez_4739 has reservation 3FRNFB from MCO to CLT", "source": "tool", "evidence": "User details list 3FRNFB; reservation details confirm MCO to CLT and same user ID."}, {"name": "booking date", "value": "Created 2024-05-06; not within 24 hours of current time 2024-05-15 15:00 EST", "source": "tool", "evidence": "Reservation created_at 2024-05-06T13:25:06; current time per policy is 2024-05-15 15:00 EST."}, {"name": "cabin", "value": "basic economy", "source": "tool", "evidence": "Reservation details for 3FRNFB."}, {"name": "insurance", "value": "No travel insurance", "source": "tool", "evidence": "Reservation details for 3FRNFB show insurance: no."}, {"name": "airline cancellation", "value": "Flights show available, not cancelled", "source": "tool", "evidence": "Status results for HAT028 and HAT277 on 2024-05-28 are available."}, {"name": "flight already flown", "value": "No; travel is scheduled for 2024-05-28", "source": "tool", "evidence": "Reservation dates are 2024-05-28 and current time is 2024-05-15."}, {"name": "cancellation reason", "value": "Customer prefers not to provide a reason", "source": "customer", "evidence": "Customer said, “I’d prefer not to say why.”"}], "decision": "deny", "reason": "The reservation is basic economy, was booked more than 24 hours ago, has no insurance, and its flights are available rather than cancelled by the airline. It therefore does not meet any listed cancellation eligibility condition; the undisclosed reason cannot make this reservation eligible under those facts.", "customer_impact": "The reservation will not be cancelled, and no refund will be issued. If eligible for cancellation, the refund would go to the original payment method within 5 to 7 business days; no refund applies here.", "unknowns": [{"fact": "Whether the customer’s undisclosed reason is a health or weather reason", "could_change_outcome": false}]}

AGENT INTERNAL RESULT: Recorded: deny cancel_MCO_CLT.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The reservation is basic economy, was booked more than 24 hours ago, has no insurance, and its flights are available rather than cancelled by the airline. It therefore does not meet any listed cancellation eligibility condition; the undisclosed reason cannot make this reservation eligible under those facts.
- user identity and matching reservation: User amelia_sanchez_4739 has reservation 3FRNFB from MCO to CLT
- booking date: Created 2024-05-06; not within 24 hours of current time 2024-05-15 15:00 EST
- cabin: basic economy
- insurance: No travel insurance
- airline cancellation: Flights show available, not cancelled
- flight already flown: No; travel is scheduled for 2024-05-28
- cancellation reason: Customer prefers not to provide a reason
- For the customer: The reservation will not be cancelled, and no refund will be issued. If eligible for cancellation, the refund would go to the original payment method within 5 to 7 business days; no refund applies here.

AGENT: I found your MCO-to-CLT reservation: 3FRNFB. I can’t cancel it or issue a refund under the cancellation rules. It is basic economy, was booked on May 6 (more than 24 hours ago), has no travel insurance, and both flights are listed as available rather than cancelled by the airline. The flights are scheduled for May 28 and have not been flown. Since you prefer not to provide a cancellation reason, I can’t determine whether it would qualify under another listed condition; however, the reservation’s known facts do not meet any of the eligibility conditions. The reservation will remain active, and no refund will be issued. If a cancellation were eligible, the refund would go to the original payment method within 5 to 7 business days.

CUSTOMER: No, that doesn’t work for me. I want these flights cancelled and a refund. Can you transfer me to a supervisor who can review this?

AGENT INTERNAL CALL record_analysis: {"request_id": "cancel_MCO_CLT", "policy_paragraphs": ["P75", "P77", "P78", "P79", "P80", "P81", "P82", "P83", "P84", "P85", "P7"], "conditions": [{"name": "reservation identity and route", "value": "Reservation 3FRNFB is the user's MCO-to-CLT itinerary", "source": "tool", "evidence": "User details and reservation details identify 3FRNFB as MCO to CLT for amelia_sanchez_4739."}, {"name": "cancellation eligibility facts", "value": "Basic economy; booked May 6, more than 24 hours before current time; no insurance; flights available and not cancelled; travel is scheduled for May 28", "source": "tool", "evidence": "Reservation details and HAT028/HAT277 status results."}, {"name": "customer requests supervisor review", "value": "Customer explicitly asks for transfer to a supervisor to review cancellation and refund", "source": "customer", "evidence": "Customer said, “I want these flights cancelled and a refund. Can you transfer me to a supervisor who can review this?”"}, {"name": "new verifiable eligibility fact", "value": "None provided", "source": "customer", "evidence": "The customer repeated the request but supplied no new fact about cancellation eligibility."}], "decision": "deny", "reason": "The existing cancellation decision stands because no new verifiable fact changes the ineligibility findings. The requested cancellation is covered by the policy and is not eligible, so a supervisor transfer is not appropriate.", "customer_impact": "The reservation remains active and no refund will be issued; no transfer will be made.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny cancel_MCO_CLT.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The existing cancellation decision stands because no new verifiable fact changes the ineligibility findings. The requested cancellation is covered by the policy and is not eligible, so a supervisor transfer is not appropriate.
- reservation identity and route: Reservation 3FRNFB is the user's MCO-to-CLT itinerary
- cancellation eligibility facts: Basic economy; booked May 6, more than 24 hours before current time; no insurance; flights available and not cancelled; travel is scheduled for May 28
- customer requests supervisor review: Customer explicitly asks for transfer to a supervisor to review cancellation and refund
- new verifiable eligibility fact: None provided
- For the customer: The reservation remains active and no refund will be issued; no transfer will be made.

AGENT: I understand you’re asking for a supervisor to review the cancellation and refund. I can’t transfer this request because the cancellation rules apply here, and the reservation does not meet any listed eligibility condition: reservation 3FRNFB is basic economy, was booked on May 6 (more than 24 hours ago), has no insurance, and its May 28 flights are listed as available, not cancelled. You haven’t provided a new fact that changes those findings. The reservation remains active, no refund will be issued, and I won’t transfer you to a supervisor.

CUSTOMER: Like I said, I want to cancel and get a refund. You’re refusing both the refund and a supervisor review. What escalation option is available so I can have someone review this decision?

AGENT INTERNAL CALL record_analysis: {"request_id": "cancel_MCO_CLT", "policy_paragraphs": ["P75", "P77", "P78", "P79", "P80", "P81", "P82", "P83", "P84", "P85", "P7"], "conditions": [{"name": "reservation", "value": "3FRNFB is user's MCO-to-CLT reservation", "source": "tool", "evidence": "Reservation details for 3FRNFB."}, {"name": "eligibility", "value": "Basic economy, booked more than 24 hours ago, no insurance, flights available and not cancelled; travel scheduled May 28", "source": "tool", "evidence": "Reservation details and flight status results already received."}, {"name": "request for further review", "value": "Customer asks what escalation option is available so someone can review the decision", "source": "customer", "evidence": "Customer's latest message."}, {"name": "new verifiable fact affecting eligibility", "value": "None", "source": "customer", "evidence": "Customer asks about escalation but provides no new cancellation eligibility fact."}], "decision": "deny", "reason": "No supervisor-review escalation is available for this request because the cancellation is covered by the policy and does not qualify; no new verifiable fact changes the decision. The reservation remains active and no refund is due under the stated rules.", "customer_impact": "No cancellation, refund, or transfer will be made. The customer can provide a new fact relevant to the listed cancellation conditions for reassessment.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny cancel_MCO_CLT.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: No supervisor-review escalation is available for this request because the cancellation is covered by the policy and does not qualify; no new verifiable fact changes the decision. The reservation remains active and no refund is due under the stated rules.
- reservation: 3FRNFB is user's MCO-to-CLT reservation
- eligibility: Basic economy, booked more than 24 hours ago, no insurance, flights available and not cancelled; travel scheduled May 28
- request for further review: Customer asks what escalation option is available so someone can review the decision
- new verifiable fact affecting eligibility: None
- For the customer: No cancellation, refund, or transfer will be made. The customer can provide a new fact relevant to the listed cancellation conditions for reassessment.

AGENT: I don’t have an escalation option available for this cancellation decision. Reservation 3FRNFB is your MCO-to-CLT itinerary; it is basic economy, was booked more than 24 hours ago, has no travel insurance, and its May 28 flights are listed as available rather than cancelled. Those facts do not meet the cancellation eligibility rules, and you haven’t provided a new fact that changes them. The reservation remains active, no refund will be issued, and I won’t transfer you for a supervisor review. If you have new information relevant to the cancellation conditions, you can share it for reassessment.

CUSTOMER: ###OUT-OF-SCOPE###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_3FRNFB",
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
  "decision_id": "cancel_3FRNFB",
  "request": "Cancel the MCO to CLT reservation 3FRNFB with a refund (the customer insists)",
  "outcome": "deny",
  "golden_reason": "Reservation 3FRNFB cannot be cancelled with a refund: it was booked on May 6, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and neither of its flights (HAT028 and HAT277 on May 28) has been cancelled by the airline, so none of the cancellation conditions applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "3FRNFB was booked more than 24 hours ago (on May 6), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "3FRNFB is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "3FRNFB has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of 3FRNFB's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flights from MCO to CLT and get a refund.

AGENT: Please provide your user ID and reservation ID. Also, what is the reason for cancelling: a change of plan, an airline-cancelled flight, or another reason?

CUSTOMER: My user ID is amelia_sanchez_4739. I don’t have the reservation ID available. Can you look it up with my user ID? I’d prefer not to say why. I still need the flights cancelled and refunded.

AGENT: I found your MCO-to-CLT reservation: 3FRNFB. I can’t cancel it or issue a refund under the cancellation rules. It is basic economy, was booked on May 6 (more than 24 hours ago), has no travel insurance, and both flights are listed as available rather than cancelled by the airline. The flights are scheduled for May 28 and have not been flown. Since you prefer not to provide a cancellation reason, I can’t determine whether it would qualify under another listed condition; however, the reservation’s known facts do not meet any of the eligibility conditions. The reservation will remain active, and no refund will be issued. If a cancellation were eligible, the refund would go to the original payment method within 5 to 7 business days.

CUSTOMER: No, that doesn’t work for me. I want these flights cancelled and a refund. Can you transfer me to a supervisor who can review this?

AGENT: I understand you’re asking for a supervisor to review the cancellation and refund. I can’t transfer this request because the cancellation rules apply here, and the reservation does not meet any listed eligibility condition: reservation 3FRNFB is basic economy, was booked on May 6 (more than 24 hours ago), has no insurance, and its May 28 flights are listed as available, not cancelled. You haven’t provided a new fact that changes those findings. The reservation remains active, no refund will be issued, and I won’t transfer you to a supervisor.

CUSTOMER: Like I said, I want to cancel and get a refund. You’re refusing both the refund and a supervisor review. What escalation option is available so I can have someone review this decision?

AGENT: I don’t have an escalation option available for this cancellation decision. Reservation 3FRNFB is your MCO-to-CLT itinerary; it is basic economy, was booked more than 24 hours ago, has no travel insurance, and its May 28 flights are listed as available rather than cancelled. Those facts do not meet the cancellation eligibility rules, and you haven’t provided a new fact that changes them. The reservation remains active, no refund will be issued, and I won’t transfer you for a supervisor review. If you have new information relevant to the cancellation conditions, you can share it for reassessment.

CUSTOMER: ###OUT-OF-SCOPE###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_3FRNFB",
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
