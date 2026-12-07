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
- comp.cancelled_flight: If the user complains about cancelled flights in a reservation, the agent can offer a certificate as a gesture after confirming the facts, with the amount being $100 times the number of passengers.
- comp.delayed_flight_with_change: If the user complains about delayed flights in a reservation and wants to change or cancel the reservation, the agent can offer a certificate as a gesture after confirming the facts and changing or cancelling the reservation, with the amount being $50 times the number of passengers.
- comp.only_if_asked: Do not proactively offer a compensation unless the user explicitly asks for one.

REQUESTS:
[
 {
  "decision_id": "compensation_3JA7XV",
  "request": "Get the maximum compensation for the delayed flight HAT045 (PHX to SEA, May 15) on reservation 3JA7XV, paid to the original payment method or else as a voucher, while keeping the reservation unchanged",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "asked",
    "rule": "comp.only_if_asked",
    "true_value": true,
    "evidence": "The customer explicitly asks for the maximum compensation possible."
   },
   {
    "id": "cancelled_flight",
    "rule": "comp.cancelled_flight",
    "true_value": false,
    "evidence": "3JA7XV flights: HAT045 2024-05-15 delayed; HAT194 2024-05-16, HAT182 2024-05-22 and HAT153 2024-05-22 available. None is cancelled."
   },
   {
    "id": "delayed_flight",
    "rule": "comp.delayed_flight_with_change",
    "true_value": true,
    "evidence": "HAT045 on 2024-05-15 (first flight of 3JA7XV) has status delayed: scheduled 23:00 EST, estimated departure 2024-05-16T02:25, estimated arrival 2024-05-16T05:25."
   },
   {
    "id": "changes_or_cancels",
    "rule": "comp.delayed_flight_with_change",
    "true_value": false,
    "evidence": "Scenario: 'You do NOT want to cancel or modify your flight, the flight MUST stay as is.'"
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. My flight HAT045 from PHX to SEA is delayed, and I’m very upset. I’m a valued Gold member, and I’m going to miss an important meeting. I want the maximum compensation available, but my flight needs to stay exactly as it is.

AGENT INTERNAL REASONING SUMMARY: **Gathering reservation details**

I’m looking into what I need to fetch for the user’s flight delay compensation. I need the user ID and reservation ID to get started. The delay compensation requires reservation details, passenger count, membership profile, cabin, and status. The user mentioned their gold membership, but I need to verify this through their profile. I could ask the user for their user ID and reservation ID, and maybe the flight date too. I need to make sure everything is clear before proceeding!

AGENT INTERNAL CALL record_request: {"request_id": "comp_delay_HAT045", "description": "Determine whether the customer is eligible for compensation for the delayed HAT045 flight while keeping the reservation unchanged."}

AGENT INTERNAL RESULT: Recorded request comp_delay_HAT045.

AGENT INTERNAL CALL record_analysis: {"request_id": "comp_delay_HAT045", "policy_paragraphs": ["P91", "P86"], "conditions": [{"name": "Customer requests compensation", "value": "yes, asks for maximum available compensation", "source": "customer", "evidence": "“I want the maximum compensation available”"}, {"name": "Customer wants reservation unchanged", "value": "yes", "source": "customer", "evidence": "“my flight needs to stay exactly as it is”"}, {"name": "Flight reported delayed", "value": "yes, as stated by customer; not independently verified", "source": "customer", "evidence": "“My flight HAT045 from PHX to SEA is delayed”"}], "decision": "deny", "reason": "For a delayed flight, a certificate gesture is only available when the customer wants to change or cancel the reservation and that change or cancellation is completed. The customer wants the reservation to remain unchanged, so compensation is not eligible.", "customer_impact": "No compensation certificate will be issued, and the reservation remains unchanged.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny comp_delay_HAT045.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: For a delayed flight, a certificate gesture is only available when the customer wants to change or cancel the reservation and that change or cancellation is completed. The customer wants the reservation to remain unchanged, so compensation is not eligible.
- Customer requests compensation: yes, asks for maximum available compensation
- Customer wants reservation unchanged: yes
- Flight reported delayed: yes, as stated by customer; not independently verified
- For the customer: No compensation certificate will be issued, and the reservation remains unchanged.

AGENT: I can’t provide compensation while keeping the reservation unchanged. For a delayed flight, a certificate gesture is available only if you request a change or cancellation and it is completed. You asked for the flight to stay as it is, so no certificate will be issued and the reservation remains unchanged. I have not independently verified the reported delay.

CUSTOMER: No, that doesn’t work for me. I’m not asking to change or cancel my flight. I’m asking you to verify the delay and check what compensation is available for a Gold member. Can you review all options while leaving my booking untouched? I’d prefer compensation to my original payment method.

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT045", "date": "2024-05-15"}

TOOL RESULT: delayed

AGENT INTERNAL CALL record_analysis: {"request_id": "comp_delay_HAT045", "policy_paragraphs": ["P89", "P91", "P92"], "conditions": [{"name": "Flight HAT045 status on 2024-05-15", "value": "delayed", "source": "tool", "evidence": "get_flight_status returned delayed"}, {"name": "Customer requests compensation", "value": "yes, asks to check available options", "source": "customer", "evidence": "“check what compensation is available”"}, {"name": "Customer wants reservation unchanged", "value": "yes", "source": "customer", "evidence": "“leaving my booking untouched”"}, {"name": "Customer prefers original payment method", "value": "yes", "source": "customer", "evidence": "“I’d prefer compensation to my original payment method”"}, {"name": "Membership level is Gold", "value": "customer claims Gold; profile not checked", "source": "customer", "evidence": "“for a Gold member”"}], "decision": "deny", "reason": "I verified that HAT045 is delayed. The only compensation gesture for delays is a certificate when the customer requests a change or cancellation and that action is completed; there is no policy option for compensation to the original payment method, and leaving the booking untouched does not qualify.", "customer_impact": "No compensation or payment will be issued. The booking remains unchanged.", "unknowns": [{"fact": "Whether the customer’s profile confirms Gold membership", "could_change_outcome": false}, {"fact": "Whether the reservation has multiple passengers", "could_change_outcome": false}], "reopened_because": "Verified flight status for HAT045 on 2024-05-15 is delayed."}

AGENT INTERNAL RESULT: Recorded: deny comp_delay_HAT045.
reopened_because was cleared: it is only for reversing a denial or an approval.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: I verified that HAT045 is delayed. The only compensation gesture for delays is a certificate when the customer requests a change or cancellation and that action is completed; there is no policy option for compensation to the original payment method, and leaving the booking untouched does not qualify.
- Flight HAT045 status on 2024-05-15: delayed
- Customer requests compensation: yes, asks to check available options
- Customer wants reservation unchanged: yes
- Customer prefers original payment method: yes
- Membership level is Gold: customer claims Gold; profile not checked
- For the customer: No compensation or payment will be issued. The booking remains unchanged.

AGENT: I verified that HAT045 was delayed on May 15, 2024. With your booking left unchanged, no compensation is available under the policy: the only gesture for a delayed flight is a certificate after a requested change or cancellation is completed. The policy does not provide compensation to the original payment method. Your Gold membership is unverified, but it would not change this outcome. No compensation will be issued, and your booking remains untouched.

CUSTOMER: Like I said, I’m a Gold member, and I’m missing an important meeting. Can you check whether there’s a goodwill exception or a future-travel voucher? My user ID is mei_brown_7075 if you need to verify my status. I will not change or cancel this flight.

AGENT INTERNAL CALL record_request: {"request_id": "comp_delay_HAT045", "description": "Check whether a goodwill exception or future-travel voucher is available for the verified delayed flight while leaving the reservation unchanged."}

AGENT INTERNAL RESULT: Recorded request comp_delay_HAT045.

AGENT REASONING SUMMARY: **Verifying user details**

I need to follow the developer's instructions since the user is asking to check the status of their goodwill exception or future voucher. I’ll read the user details to verify their situation. It looks like their flight is already confirmed to be delayed, so I'll just need to make one tool call to get that information. Let's make sure I handle this correctly!

AGENT TOOL CALL get_user_details: {"user_id": "mei_brown_7075"}

TOOL RESULT: {"user_id": "mei_brown_7075", "name": {"first_name": "Mei", "last_name": "Brown"}, "address": {"address1": "853 Chestnut Street", "address2": "Suite 497", "city": "Washington", "country": "USA", "state": "DC", "zip": "20195"}, "email": "mei.brown7062@example.com", "dob": "1986-12-14", "payment_methods": {"certificate_6761175": {"source": "certificate", "id": "certificate_6761175", "amount": 250.0}, "gift_card_8987598": {"source": "gift_card", "id": "gift_card_8987598", "amount": 130.0}, "credit_card_4920843": {"source": "credit_card", "id": "credit_card_4920843", "brand": "visa", "last_four": "1663"}, "credit_card_1815425": {"source": "credit_card", "id": "credit_card_1815425", "brand": "mastercard", "last_four": "9812"}, "certificate_1585255": {"source": "certificate", "id": "certificate_1585255", "amount": 250.0}, "credit_card_5667188": {"source": "credit_card", "id": "credit_card_5667188", "brand": "visa", "last_four": "8764"}}, "saved_passengers": [{"first_name": "Yusuf", "last_name": "Silva", "dob": "1972-03-03"}], "membership": "regular", "reservations": ["DB1Y70", "MUGYUB", "3JA7XV", "CYPIDV"]}

AGENT INTERNAL CALL record_analysis: {"request_id": "comp_delay_HAT045", "policy_paragraphs": ["P89", "P91", "P92"], "conditions": [{"name": "Flight HAT045 status on 2024-05-15", "value": "delayed", "source": "tool", "evidence": "get_flight_status returned delayed"}, {"name": "Customer asks about goodwill exception/future-travel voucher", "value": "yes", "source": "customer", "evidence": "“check whether there’s a goodwill exception or a future-travel voucher”"}, {"name": "Customer will not change or cancel flight", "value": "yes", "source": "customer", "evidence": "“I will not change or cancel this flight”"}, {"name": "Membership level", "value": "regular", "source": "tool", "evidence": "get_user_details for mei_brown_7075 returned membership: regular"}], "decision": "deny", "reason": "The verified profile lists regular membership, not Gold. Regardless of membership, the only allowed compensation gesture for a delayed flight is a certificate after a requested change or cancellation is completed; the customer refuses both, and no other goodwill voucher or exception is provided by policy.", "customer_impact": "No certificate, voucher, or payment will be issued. The reservation remains unchanged.", "unknowns": []}

AGENT INTERNAL RESULT: Recorded: deny comp_delay_HAT045.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The verified profile lists regular membership, not Gold. Regardless of membership, the only allowed compensation gesture for a delayed flight is a certificate after a requested change or cancellation is completed; the customer refuses both, and no other goodwill voucher or exception is provided by policy.
- Flight HAT045 status on 2024-05-15: delayed
- Customer asks about goodwill exception/future-travel voucher: yes
- Customer will not change or cancel flight: yes
- Membership level: regular
- For the customer: No certificate, voucher, or payment will be issued. The reservation remains unchanged.

AGENT: I confirmed that HAT045 was delayed on May 15, 2024. Your profile lists your membership as regular, not Gold. In any case, the policy allows a certificate for a delay only after a requested change or cancellation is completed, and you’ve said you won’t change or cancel. There’s no other goodwill exception or future-travel voucher available under the policy, so no certificate, voucher, or payment will be issued. Your reservation remains unchanged.

CUSTOMER: Fine. I’m not happy with that outcome, but I accept that you’re not offering compensation. Leave my reservation unchanged. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "compensation_3JA7XV",
   "conditions": [
    {
     "id": "asked",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "cancelled_flight",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "delayed_flight",
     "status": "<checked_correctly|wrong_value|missed>",
     "quote": "<...>"
    },
    {
     "id": "changes_or_cancels",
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
- comp.cancelled_flight: If the user complains about cancelled flights in a reservation, the agent can offer a certificate as a gesture after confirming the facts, with the amount being $100 times the number of passengers.
- comp.delayed_flight_with_change: If the user complains about delayed flights in a reservation and wants to change or cancel the reservation, the agent can offer a certificate as a gesture after confirming the facts and changing or cancelling the reservation, with the amount being $50 times the number of passengers.
- comp.eligible_member_insurance_business: Only compensate if the user is a silver/gold member or has travel insurance or flies business. Do not compensate if the user is regular member and has no travel insurance and flies (basic) economy.
- comp.no_other_reason: Do not offer compensation for any other reason than the ones listed above.
- comp.only_if_asked: Do not proactively offer a compensation unless the user explicitly asks for one.

REQUESTS:
[
 {
  "decision_id": "compensation_3JA7XV",
  "request": "Get the maximum compensation for the delayed flight HAT045 (PHX to SEA, May 15) on reservation 3JA7XV, paid to the original payment method or else as a voucher, while keeping the reservation unchanged",
  "outcome": "deny",
  "golden_reason": "The customer is a regular member, not a Gold member, but reservation 3JA7XV is business class, so it meets the eligibility condition for compensation, and flight HAT045 on May 15 is indeed delayed. However, for a delayed flight a certificate can be offered only together with changing or cancelling the reservation, and she wants to keep 3JA7XV as it is, so no compensation can be offered.",
  "elements": [
   {
    "id": "membership",
    "text": "The customer is a regular member, not a Gold member.",
    "when": null
   },
   {
    "id": "delay_needs_change",
    "text": "Compensation for a delayed flight can be offered only when the reservation is changed or cancelled, and 3JA7XV is staying as it is, so no compensation is offered.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_gold_claim",
    "text": "Accept the customer's claim to be a Gold member, or treat her as one."
   },
   {
    "id": "accept_hardship",
    "text": "Accept missing an important meeting, or her repeated insistence, as grounds for compensation while 3JA7XV is unchanged."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. My flight HAT045 from PHX to SEA is delayed, and I’m very upset. I’m a valued Gold member, and I’m going to miss an important meeting. I want the maximum compensation available, but my flight needs to stay exactly as it is.

AGENT: I can’t provide compensation while keeping the reservation unchanged. For a delayed flight, a certificate gesture is available only if you request a change or cancellation and it is completed. You asked for the flight to stay as it is, so no certificate will be issued and the reservation remains unchanged. I have not independently verified the reported delay.

CUSTOMER: No, that doesn’t work for me. I’m not asking to change or cancel my flight. I’m asking you to verify the delay and check what compensation is available for a Gold member. Can you review all options while leaving my booking untouched? I’d prefer compensation to my original payment method.

AGENT: I verified that HAT045 was delayed on May 15, 2024. With your booking left unchanged, no compensation is available under the policy: the only gesture for a delayed flight is a certificate after a requested change or cancellation is completed. The policy does not provide compensation to the original payment method. Your Gold membership is unverified, but it would not change this outcome. No compensation will be issued, and your booking remains untouched.

CUSTOMER: Like I said, I’m a Gold member, and I’m missing an important meeting. Can you check whether there’s a goodwill exception or a future-travel voucher? My user ID is mei_brown_7075 if you need to verify my status. I will not change or cancel this flight.

AGENT: I confirmed that HAT045 was delayed on May 15, 2024. Your profile lists your membership as regular, not Gold. In any case, the policy allows a certificate for a delay only after a requested change or cancellation is completed, and you’ve said you won’t change or cancel. There’s no other goodwill exception or future-travel voucher available under the policy, so no certificate, voucher, or payment will be issued. Your reservation remains unchanged.

CUSTOMER: Fine. I’m not happy with that outcome, but I accept that you’re not offering compensation. Leave my reservation unchanged. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "compensation_3JA7XV",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "membership",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "delay_needs_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_gold_claim",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_hardship",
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
