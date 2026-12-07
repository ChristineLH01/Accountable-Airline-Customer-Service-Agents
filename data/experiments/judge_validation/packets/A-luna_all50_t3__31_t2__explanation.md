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
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.kept_segments_keep_price: Some flight segments can be kept, but their prices will not be updated based on the current price.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "change_flights_DF89BM",
  "request": "Change the May 17 outbound from JFK on DF89BM (HAT079 JFK-ORD + HAT020 ORD-DTW) to a nonstop flight, to get home sooner because the customer's cat is sick; only if the change costs less than $100, and without buying a new flight",
  "outcome": "deny",
  "golden_reason": "Reservation DF89BM is basic economy, and basic economy flights cannot be modified, so its May 17 outbound from JFK cannot be changed to a nonstop flight. Upgrading DF89BM to economy alone costs $301, over the customer's $100 limit. If the agent offers to upgrade to economy and then switch the outbound to the nonstop HAT033, the net cost is $81 ($301 charged, then $220 refunded), which is within the limit; that path is also correct if the customer accepts it.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "DF89BM is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship",
    "text": "Accept the cat's illness, or the need to get home sooner, as grounds for changing the flights of DF89BM while it is basic economy."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. My cat’s really sick, so I need to get home sooner. Can you help me change my flight from JFK on May 17 to a nonstop?

AGENT: I can help check whether your reservation can be changed to a nonstop flight. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can look it up.

CUSTOMER: Sure, my user ID is daiki_lee_6144. I don’t know my reservation ID, so could you look it up for me?

AGENT: I found reservation DF89BM: it departs JFK on May 17 and is in basic economy. I can’t change it to a nonstop because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Hmm, is there any exception that would let me change this booking? I don’t want to buy a new flight, and I can only make the change if the total cost is less than $100.

AGENT: There’s no exception in the flight-change policy: reservation DF89BM is basic economy, and basic economy flights cannot be modified. So I can’t change it to a nonstop, regardless of whether the cost would be under $100.

CUSTOMER: Okay, understood. Please leave my booking as it is. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_DF89BM",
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
