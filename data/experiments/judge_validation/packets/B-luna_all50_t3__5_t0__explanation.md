# SYSTEM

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

# USER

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
