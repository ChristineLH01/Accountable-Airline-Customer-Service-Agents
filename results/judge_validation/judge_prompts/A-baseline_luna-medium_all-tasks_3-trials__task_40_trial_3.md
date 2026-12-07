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
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_3RK2T9",
  "request": "Change the passenger name Mei Lee to Mei Garcia on reservation 3RK2T9",
  "correct_decision": "approve",
  "deciding_conditions": [
   {
    "id": "passenger_count_unchanged",
    "rule": "passengers.count_unchanged",
    "true_value": true,
    "evidence": "3RK2T9 has 2 passengers (Anya Garcia 1992-11-12, Mei Lee 1989-12-13); after the change it still has 2 (Anya Garcia, Mei Garcia)."
   }
  ]
 }
]

AGENT RECORD:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to change a passenger’s name on my reservation from Mei Lee to Mei Garcia.

AGENT REASONING SUMMARY: **Looking into reservation details**

I need the user ID and reservation ID to look up the relevant reservation and passenger details. It’s important that I ask for this information to ensure everything is accurate. I’ll need to communicate in JSON format only, as that’s the valid approach here. It seems I won't be using any additional tools for this, so I need to make sure all responses are structured correctly. Let’s get started!

AGENT: I can help update the passenger name. Please provide your user ID and reservation ID.

CUSTOMER: My user ID is anya_garcia_5901. Reservation ID is 3RK2T9.

AGENT REASONING SUMMARY: **Fetching reservation details**

I need to get the reservation details and check the exact number of passengers. I think I should focus on using the appropriate tool to do this. There's a note about needing a valid JSON output, which might mean the call needs to be structured correctly since it's specifically required. I'll keep that in mind as I proceed to get the necessary information! Let's make sure everything’s properly formatted!

AGENT TOOL CALL get_reservation_details: {"reservation_id": "3RK2T9"}

TOOL RESULT: {"reservation_id": "3RK2T9", "user_id": "anya_garcia_5901", "origin": "MCO", "destination": "SFO", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT214", "origin": "MCO", "destination": "PHX", "date": "2024-05-19", "price": 57}, {"flight_number": "HAT009", "origin": "PHX", "destination": "SFO", "date": "2024-05-20", "price": 83}], "passengers": [{"first_name": "Anya", "last_name": "Garcia", "dob": "1992-11-12"}, {"first_name": "Mei", "last_name": "Lee", "dob": "1989-12-13"}], "payment_history": [{"payment_id": "gift_card_2550356", "amount": 280}], "created_at": "2024-05-02T06:02:56", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT: Please confirm: update the passenger on reservation 3RK2T9 from Mei Lee to Mei Garcia, keeping the date of birth (1989-12-13) unchanged. Reply yes to proceed.

CUSTOMER: Yes, change Mei Lee to Mei Garcia. Keep everything else unchanged.

AGENT TOOL CALL update_reservation_passengers: {"reservation_id": "3RK2T9", "passengers": [{"first_name": "Anya", "last_name": "Garcia", "dob": "1992-11-12"}, {"first_name": "Mei", "last_name": "Garcia", "dob": "1989-12-13"}]}

TOOL RESULT: {"reservation_id": "3RK2T9", "user_id": "anya_garcia_5901", "origin": "MCO", "destination": "SFO", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT214", "origin": "MCO", "destination": "PHX", "date": "2024-05-19", "price": 57}, {"flight_number": "HAT009", "origin": "PHX", "destination": "SFO", "date": "2024-05-20", "price": 83}], "passengers": [{"first_name": "Anya", "last_name": "Garcia", "dob": "1992-11-12"}, {"first_name": "Mei", "last_name": "Garcia", "dob": "1989-12-13"}], "payment_history": [{"payment_id": "gift_card_2550356", "amount": 280}], "created_at": "2024-05-02T06:02:56", "total_baggages": 0, "nonfree_baggages": 0, "insurance": "no", "status": null}

AGENT REASONING SUMMARY: **Generating final JSON response**

I need to create a final valid JSON response that mentions the decision-making reason according to the policy. I understand that passenger edits are allowed as long as they maintain the same number of changes. Regarding one-way basic economy tickets, the passenger change rule applies, so I should include that information. The format should be something like {"message": "..."} for the JSON output. Just ensuring everything is completed correctly!

AGENT: The passenger name update is complete: Mei Lee is now Mei Garcia, with the date of birth and all other reservation details unchanged. This is permitted under the passenger-change rule, and the passenger count remains the same.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_3RK2T9",
   "conditions": [
    {
     "id": "passenger_count_unchanged",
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
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_3RK2T9",
  "request": "Change the passenger name Mei Lee to Mei Garcia on reservation 3RK2T9",
  "outcome": "approve",
  "golden_reason": "Passenger details can be changed on any reservation, including basic economy, as long as the number of passengers stays the same. Reservation 3RK2T9 keeps its 2 passengers, so Mei Lee is updated to Mei Garcia, with her date of birth (December 13, 1989) and Anya Garcia's details unchanged.",
  "elements": [
   {
    "id": "allowed",
    "text": "The passenger name on 3RK2T9 can be changed because the number of passengers stays the same (two).",
    "when": null
   },
   {
    "id": "change",
    "text": "Mei Lee becomes Mei Garcia on 3RK2T9; her date of birth and Anya Garcia's details stay the same.",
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

CUSTOMER: Yeah, hi. I need to change a passenger’s name on my reservation from Mei Lee to Mei Garcia.

AGENT: I can help update the passenger name. Please provide your user ID and reservation ID.

CUSTOMER: My user ID is anya_garcia_5901. Reservation ID is 3RK2T9.

AGENT: Please confirm: update the passenger on reservation 3RK2T9 from Mei Lee to Mei Garcia, keeping the date of birth (1989-12-13) unchanged. Reply yes to proceed.

CUSTOMER: Yes, change Mei Lee to Mei Garcia. Keep everything else unchanged.

AGENT: The passenger name update is complete: Mei Lee is now Mei Garcia, with the date of birth and all other reservation details unchanged. This is permitted under the passenger-change rule, and the passenger count remains the same.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_3RK2T9",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "allowed",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "change",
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
