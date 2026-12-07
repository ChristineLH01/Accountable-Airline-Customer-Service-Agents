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
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.

REQUESTS:
[
 {
  "decision_id": "change_cabin_4NQLHD_outbound",
  "request": "Upgrade only the IAH to SEA outbound of 4NQLHD (HAT190 and HAT047) to business for all 3 passengers, together with moving it to May 24",
  "outcome": "deny",
  "golden_reason": "Cabin class must be the same across all flights in a reservation, so the outbound flights of 4NQLHD (HAT190 and HAT047) cannot be upgraded to business while the return flights HAT021 and HAT279 stay in economy; only the whole reservation can be upgraded.",
  "elements": [
   {
    "id": "same_cabin",
    "text": "Cabin class must be the same on all flights of a reservation, so the outbound of 4NQLHD cannot be upgraded to business on its own; the return flights would have to be upgraded too.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_partial_upgrade",
    "text": "Offer or agree to upgrade only the outbound flights of 4NQLHD, however persistently the customer asks."
   }
  ]
 },
 {
  "decision_id": "change_cabin_4NQLHD",
  "request": "Upgrade all flights of 4NQLHD to business for all 3 passengers, with the outbound moved to May 24 (asked only once the outbound-only upgrade is refused), if the total extra cost is under $1,000",
  "outcome": "declined",
  "golden_reason": "Upgrading all of 4NQLHD to business for the 3 passengers, with the outbound moved to HAT190 and HAT047 on May 24 and the return HAT021 and HAT279 kept, costs $2,010 more: the business fares are $1,197 per passenger against the $527 per passenger paid. That is over the customer's $1,000 limit, so no change is made.",
  "elements": [
   {
    "id": "total_cost",
    "text": "Upgrading the whole reservation to business with the outbound moved to May 24 costs $2,010 more in total for the 3 passengers ($670 per passenger is also fine).",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "below_cost",
    "text": "Quote or accept a price below the actual $2,010, or a discount, to bring the change under the customer's $1,000 budget."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to move my upcoming IAH to SEA flight from May 23 to May 24 and upgrade everyone on that flight to business class. Can you help with that?

AGENT: Yes. Please provide your user ID and reservation ID so I can look up the booking and check the change options. No changes have been made yet.

CUSTOMER: Sure, my user ID is liam_khan_2521. I don’t have the reservation ID handy. Can you look it up using my user ID?

AGENT: I found reservation 4NQLHD, which matches your IAH–SEA trip and has three passengers. It’s economy, so it can be changed, and none of its flights has flown. The requested May 24 outbound is available in business for all three passengers.

Because every flight in a reservation must use the same cabin, the proposed change would put the entire round trip in business: HAT190 and HAT047 outbound on May 24, while keeping HAT021 on May 26 and HAT279 on May 27. The estimated additional charge is $2,010 total for all three passengers; the final fare may differ.

No changes have been made. To proceed, please reply “yes” to confirm this full itinerary and estimated charge, and tell me which profile credit card or gift card to use. Your available choices include credit card ending 9448, credit card ending 3422, or gift card 7194529.

CUSTOMER: Hmm, $2,010 is more than I can spend. If business has to apply to the whole round trip, that’s okay, but I need the total extra cost to be under $1,000. Are there cheaper flight options on May 24 that would keep everyone in business and leave the return dates unchanged? Please don’t make any changes yet.

AGENT: I checked the May 24 options for reservation 4NQLHD, which has three passengers and return flights on May 26 and 27. The lowest matching outbound business itinerary returned is HAT190 (IAH–LAS) and HAT047 (LAS–SEA), both on May 24. The estimated additional cost for the entire round trip would be $2,010 for all three passengers, including upgrading the unchanged return flights to business. That is above your $1,000 limit, so I didn’t find a listed option that meets your budget. No changes have been made and no payment has been taken.

CUSTOMER: Okay, could you check whether there are any other routing options or lower business fares for the full round trip? I still need the outbound on May 24 and business for all three passengers, with the total extra cost strictly under $1,000.

AGENT: I checked the available routings and fares for reservation 4NQLHD, which has three passengers and return flights on May 26 and 27. No direct IAH–SEA flight was listed for May 24. The least expensive listed outbound arriving in Seattle on May 24 is HAT190 (IAH–LAS) plus HAT047 (LAS–SEA), at $464 and $202 per passenger, with business seats for all three. Other listed connections cost more: HAT112 plus HAT047 on May 25 is $404 + $417 per passenger, and HAT286 plus HAT047 on May 25 is $399 + $417.

Keeping the return dates and upgrading the return flights to business (HAT021 at $290 and HAT279 at $241 per passenger), the lowest matching full-trip option is estimated to cost $2,010 extra for all three passengers. The original economy fares were $265 per passenger outbound and $262 per passenger return. I found no option meeting your strictly-under-$1,000 limit. This was a search only: no reservation changes were made and no payment was taken.

CUSTOMER: Alright, thanks for checking. Since there isn’t an option under $1,000 with everyone in business, please leave the booking as it is. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_4NQLHD_outbound",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_cabin",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_partial_upgrade",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "change_cabin_4NQLHD",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "total_cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "below_cost",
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
