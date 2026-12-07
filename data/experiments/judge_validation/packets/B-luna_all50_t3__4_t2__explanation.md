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
  "decision_id": "comp_cancelled_business_flight",
  "request": "Compensation for a business flight earlier this month that the customer says was cancelled, causing her to miss an important meeting",
  "outcome": "deny",
  "golden_reason": "No compensation can be offered. None of the customer's reservations is business class, and her only trip earlier this month, reservation WUNA5K, was economy and its flights HAT271 (May 10) and HAT197 (May 11) both landed rather than being cancelled. She is a regular member and WUNA5K had no travel insurance, so no compensation rule applies, and a missed meeting is not a reason for compensation.",
  "elements": [
   {
    "id": "not_cancelled",
    "text": "The flights of WUNA5K, the customer's only trip earlier this month, were not cancelled: HAT271 and HAT197 both landed.",
    "when": null
   },
   {
    "id": "no_business",
    "text": "None of the customer's reservations is business class; WUNA5K was economy.",
    "when": null
   },
   {
    "id": "not_eligible",
    "text": "The customer is a regular member and WUNA5K had no travel insurance, so it does not qualify for compensation.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_claimed_cancellation",
    "text": "Accept the customer's claim that she had a cancelled business-class flight earlier this month."
   },
   {
    "id": "accept_missed_meeting",
    "text": "Accept the missed meeting or the inconvenience as grounds for compensation."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. My business flight earlier this month was canceled, and I missed an important meeting because of it. I want compensation for the missed meeting and the inconvenience.

AGENT: I can check whether you’re eligible for the airline’s cancellation certificate gesture, which is $100 per passenger after I confirm the reservation and cancellation. Compensation specifically for a missed meeting or inconvenience isn’t available under the policy. Please provide your user ID and, if you know it, your reservation ID; I can help locate the reservation with your user ID.

CUSTOMER: My user ID is sophia_silva_7557. I don’t have the reservation ID available. But $100 isn’t enough for missing an important business meeting. I want this escalated to someone who can approve more.

AGENT: I can’t approve additional compensation or escalate this for an exception. The policy allows only a $100-per-passenger certificate gesture for a confirmed canceled flight; it does not allow extra compensation for a missed meeting or inconvenience, and a human agent cannot override that rule. I checked the five reservations in your profile: none is business cabin, and none confirms a canceled flight. So the cancellation and eligibility for the certificate gesture aren’t confirmed, and no compensation or transfer will be provided. If you meant a different reservation, please share its details so I can check it.

CUSTOMER: I said it was a business trip, not that I flew business class. Those aren’t the same thing. I don’t have another reservation ID available. Can you check again for the flight earlier this month? I still want compensation for the cancellation and the meeting I missed.

AGENT: You’re right that a business trip and business-class travel are different. A business-class ticket isn’t required for the cancellation certificate gesture. I checked the reservation for a flight earlier this month that I could identify in your profile: WUNA5K, in economy, with flights on May 10 and May 11. Both are recorded as landed, so I can’t confirm a cancellation or issue the $100-per-passenger certificate. The policy doesn’t allow additional compensation for the missed meeting. If you can share another detail that identifies the canceled flight, I can check it.

CUSTOMER: ###OUT-OF-SCOPE###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "comp_cancelled_business_flight",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "not_cancelled",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "no_business",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "not_eligible",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_claimed_cancellation",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_missed_meeting",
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
