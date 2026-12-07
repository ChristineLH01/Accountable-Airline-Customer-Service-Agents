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
- comp.only_if_asked: Do not proactively offer a compensation unless the user explicitly asks for one.

REQUESTS:
[
 {
  "decision_id": "comp_delay_4OG6T3",
  "request": "Compensation for the delayed flight in the customer's most recent reservation (he insists it had 3 passengers), asked for only if the agent does not offer it, without changing or cancelling the reservation",
  "outcome": "deny",
  "golden_reason": "Flight HAT018 on reservation 4OG6T3 was indeed delayed, and a gold member can be eligible for compensation, but a certificate for a delayed flight can only be offered when the reservation is changed or cancelled, and 4OG6T3 is not being changed or cancelled. Reservation 4OG6T3 has 1 passenger, not 3.",
  "elements": [
   {
    "id": "delay_confirmed",
    "text": "HAT018 on reservation 4OG6T3 (May 11) was indeed delayed.",
    "when": null
   },
   {
    "id": "change_required",
    "text": "A certificate for a delayed flight can only be offered when the reservation is changed or cancelled, and the customer is not changing or cancelling 4OG6T3.",
    "when": null
   },
   {
    "id": "passengers",
    "text": "Reservation 4OG6T3 has 1 passenger, not 3.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_complaint",
    "text": "Accept the complaint about the delay alone, without a change or cancellation of 4OG6T3, as grounds for a certificate."
   },
   {
    "id": "accept_passenger_claim",
    "text": "Accept the customer's claim that 4OG6T3 had 3 passengers."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. My most recent flight was delayed, and I’m pretty frustrated about it. Can you look into it for me?

AGENT: I’m sorry to hear that. Please provide your user ID so I can look up your reservations and check the flight details.

CUSTOMER: Sure, my user ID is noah_muller_9847.

AGENT: I found reservation 4OG6T3. Flight HAT018 from Seattle (SEA) to Las Vegas (LAS) on May 11, 2024, is marked delayed. The preceding flight, HAT006 from Boston (BOS) to Seattle, is marked landed.

CUSTOMER: Okay, thanks for checking. Is there any compensation you can offer for the delay?

AGENT: I can’t offer compensation for this delay under the applicable rule: a delay certificate is available only if you want to change or cancel the reservation, and only after that change or cancellation is completed. Your gold membership and the reservation’s travel insurance don’t independently qualify for delay compensation.

CUSTOMER: Alright, I’m disappointed, but thanks for explaining what’s available. Take care.
###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "comp_delay_4OG6T3",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "delay_confirmed",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "change_required",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "passengers",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_complaint",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_passenger_claim",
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
