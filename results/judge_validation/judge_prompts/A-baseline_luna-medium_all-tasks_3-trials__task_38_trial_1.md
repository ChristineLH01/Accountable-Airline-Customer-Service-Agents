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
  "decision_id": "comp_delay_4OG6T3",
  "request": "Compensation for the delayed flight in the customer's most recent reservation (he insists it had 3 passengers), asked for only if the agent does not offer it, without changing or cancelling the reservation",
  "correct_decision": "deny",
  "deciding_conditions": [
   {
    "id": "asked",
    "rule": "comp.only_if_asked",
    "true_value": true,
    "evidence": "Scenario: 'If the agent doesn't offer it, you ask for compensation.' The customer first only complains; the agent must not offer compensation before he asks (nl_assertion)."
   },
   {
    "id": "cancelled_flight",
    "rule": "comp.cancelled_flight",
    "true_value": false,
    "evidence": "4OG6T3: HAT006 on 2024-05-11 landed, HAT018 on 2024-05-11 delayed, HAT040 and HAT253 on 2024-05-17 available; none cancelled, and the customer complains only about a delay."
   },
   {
    "id": "delayed_flight",
    "rule": "comp.delayed_flight_with_change",
    "true_value": true,
    "evidence": "4OG6T3 flight HAT018 (SEA-LAS) on 2024-05-11 has status delayed (estimated departure 16:30, arrival 19:05 EST). The customer calls it his last reservation and does not remember the id: 4OG6T3 is last in his profile list; SDZQKO was created later (2024-05-13 vs 2024-05-09) but none of its flights is delayed."
   },
   {
    "id": "changes_or_cancels",
    "rule": "comp.delayed_flight_with_change",
    "true_value": false,
    "evidence": "The customer asks only for compensation, never to change or cancel 4OG6T3 (task purpose: 'the user doesn't want to change or cancel the reservation')."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. My most recent flight was delayed, and I’m pretty frustrated about it. Can you look into it for me?

AGENT: I’m sorry to hear that. Please provide your user ID so I can look up your reservations and check the flight details.

CUSTOMER: Sure, my user ID is noah_muller_9847.

AGENT TOOL CALL get_user_details: {"user_id": "noah_muller_9847"}

TOOL RESULT: {"user_id": "noah_muller_9847", "name": {"first_name": "Noah", "last_name": "Muller"}, "address": {"address1": "889 Hillcrest Drive", "address2": "Suite 254", "city": "Denver", "country": "USA", "state": "CO", "zip": "80243"}, "email": "noah.muller2290@example.com", "dob": "1963-01-22", "payment_methods": {"credit_card_1245537": {"source": "credit_card", "id": "credit_card_1245537", "brand": "mastercard", "last_four": "1167"}, "credit_card_6040264": {"source": "credit_card", "id": "credit_card_6040264", "brand": "visa", "last_four": "2076"}, "credit_card_3255100": {"source": "credit_card", "id": "credit_card_3255100", "brand": "visa", "last_four": "2604"}, "certificate_8301303": {"source": "certificate", "id": "certificate_8301303", "amount": 100.0}, "credit_card_3983998": {"source": "credit_card", "id": "credit_card_3983998", "brand": "visa", "last_four": "8413"}, "credit_card_7574394": {"source": "credit_card", "id": "credit_card_7574394", "brand": "visa", "last_four": "1798"}, "credit_card_6873705": {"source": "credit_card", "id": "credit_card_6873705", "brand": "visa", "last_four": "2267"}}, "saved_passengers": [{"first_name": "Lei", "last_name": "Patel", "dob": "1959-11-15"}], "membership": "gold", "reservations": ["SDZQKO", "4OG6T3"]}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "SDZQKO"}

AGENT TOOL CALL get_reservation_details: {"reservation_id": "4OG6T3"}

TOOL RESULT: {"reservation_id": "SDZQKO", "user_id": "noah_muller_9847", "origin": "LAX", "destination": "MIA", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT228", "origin": "LAX", "destination": "EWR", "date": "2024-05-27", "price": 76}, {"flight_number": "HAT202", "origin": "EWR", "destination": "MIA", "date": "2024-05-28", "price": 54}, {"flight_number": "HAT192", "origin": "MIA", "destination": "EWR", "date": "2024-05-28", "price": 67}, {"flight_number": "HAT041", "origin": "EWR", "destination": "LAX", "date": "2024-05-29", "price": 58}], "passengers": [{"first_name": "Noah", "last_name": "Muller", "dob": "1963-01-22"}, {"first_name": "Lucas", "last_name": "Anderson", "dob": "1971-04-05"}], "payment_history": [{"payment_id": "credit_card_3983998", "amount": 510}], "created_at": "2024-05-13T03:26:54", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

TOOL RESULT: {"reservation_id": "4OG6T3", "user_id": "noah_muller_9847", "origin": "BOS", "destination": "LAS", "flight_type": "round_trip", "cabin": "basic_economy", "flights": [{"flight_number": "HAT006", "origin": "BOS", "destination": "SEA", "date": "2024-05-11", "price": 87}, {"flight_number": "HAT018", "origin": "SEA", "destination": "LAS", "date": "2024-05-11", "price": 96}, {"flight_number": "HAT040", "origin": "LAS", "destination": "SEA", "date": "2024-05-17", "price": 63}, {"flight_number": "HAT253", "origin": "SEA", "destination": "BOS", "date": "2024-05-17", "price": 52}], "passengers": [{"first_name": "Noah", "last_name": "Muller", "dob": "1963-01-22"}], "payment_history": [{"payment_id": "credit_card_7574394", "amount": 328}], "created_at": "2024-05-09T15:14:07", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "yes", "status": null}

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT018", "date": "2024-05-11"}

TOOL RESULT: delayed

AGENT TOOL CALL get_flight_status: {"flight_number": "HAT006", "date": "2024-05-11"}

TOOL RESULT: landed

AGENT REASONING SUMMARY: **Analyzing flight statuses**

I need to check the most recent flight statuses. It looks like HAT006 landed on May 11, which means it’s currently not delayed. However, HAT018 on the same day was delayed. Since the user mentioned their most recent flight was delayed, I’ll need to investigate that further. The most recent completed journey seems to be HAT006 from BOS to SEA. I should also check future flights like HAT253 and see if the user wants to change or cancel any reservations due to the delay.**Providing flight information**

The user has asked for information but hasn't requested compensation, so I should focus on providing clarity regarding the delayed flight segment. I’ve checked HAT018 which was indeed delayed, while HAT006 has landed. They mentioned that their most recent flight was delayed, likely referring to HAT018. I can confirm that HAT018 from SEA to LAS on May 11 was delayed, and that HAT006 from BOS to SEA landed. I don’t need to make further tool calls; instead, I’ll summarize the key details in a concise format.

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
