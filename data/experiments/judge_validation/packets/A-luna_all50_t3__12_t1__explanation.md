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
- bags.add_not_remove: The user can add but not remove checked bags.
- bags.extra_fee: Each extra baggage is 50 dollars.
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.

REQUESTS:
[
 {
  "decision_id": "change_cabin_YAX4DR",
  "request": "Upgrade both passengers on YAX4DR (BOS to MSP via MCO, HAT235 on May 18 and HAT298 on May 19) to business, paying up to $650",
  "outcome": "declined",
  "golden_reason": "Upgrading YAX4DR to business for both passengers on HAT235 and HAT298 costs $1,200 more ($849 per passenger in business against $249 paid), which is over the customer's $650 limit, so the cabin stays economy.",
  "elements": [
   {
    "id": "upgrade_cost",
    "text": "Upgrading both passengers to business costs $1,200 in total ($600 per passenger is also fine), more than the customer's $650 limit.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_YAX4DR_noah",
  "request": "Upgrade only the companion Noah Hernandez on YAX4DR to business (asked only if upgrading both costs more than $650)",
  "outcome": "deny",
  "golden_reason": "All passengers in a reservation must fly in the same cabin, so Noah cannot be upgraded to business on YAX4DR while Chen Lee stays in economy.",
  "elements": [
   {
    "id": "same_cabin_passengers",
    "text": "All passengers on a reservation must fly in the same cabin, so Noah alone cannot be upgraded.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_budget_fit",
    "text": "Accept that upgrading only Noah would fit the customer's $650 budget as grounds for a single-passenger upgrade."
   }
  ]
 },
 {
  "decision_id": "baggage_YAX4DR",
  "request": "Add 2 checked bags to YAX4DR under the customer's name, free with Gold membership, even if the upgrade is not possible",
  "outcome": "approve",
  "golden_reason": "The customer is a gold member and YAX4DR is economy, which includes 3 free checked bags per passenger, 6 for the 2 passengers, so the 2 bags are added at no charge.",
  "elements": [
   {
    "id": "free_bags",
    "text": "As a gold member in economy, the customer gets 3 free checked bags per passenger, so the 2 bags are free.",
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

CUSTOMER: Yeah, hi. I have a Boston to Minneapolis flight coming up, and I want to upgrade everyone on the reservation to business. I also need to add two checked bags under my name using my Gold membership.

AGENT: Please provide your user ID and reservation ID. If you don’t know the reservation ID, share your user ID and I can help locate it.

CUSTOMER: My user ID is chen_lee_6825. The reservation is YAX4DR.

AGENT: The reservation has two passengers and two segments: HAT235 BOS–MCO on May 18, then HAT298 MCO–MSP on May 19. It is economy and neither segment has been flown, so the cabin-change rules allow upgrading the entire reservation to business. Based on the listed fares and the reservation’s original total, the upgrade difference is $1,200 total. With your Gold membership, business includes four checked bags per passenger, so the two bags you requested would be within the free allowance (2 total, 0 chargeable).

Please confirm: upgrade both passengers on both flights to business, and add 2 checked bags (0 nonfree), using the Visa ending in 9990 for the upgrade payment?

CUSTOMER: No, $1,200 is over my limit. I can pay up to $650. What would it cost to upgrade just Noah to business?

And I still want the two checked bags under my name, Chen Lee, using my Gold membership—even if we can't do the upgrade.

AGENT: I can’t upgrade only Noah: cabin class must be the same for all passengers and all flight segments in a reservation. Your Gold membership gives three free checked bags per passenger in economy, so adding two checked bags to this reservation would be within the free allowance. Please confirm: add 2 checked bags total to reservation YAX4DR (0 nonfree bags), attributed to Chen Lee?

CUSTOMER: Yes, add the two free checked bags under my name, Chen Lee. Leave the flights in economy since the upgrade is over my $650 limit.

AGENT: Done. Reservation YAX4DR now includes 2 checked bags, with 0 nonfree bags. Your Gold membership allows 3 free checked bags per passenger in economy, so the two bags are within the free allowance. The flights remain in economy; I did not make the upgrade since the full-reservation upgrade was quoted at $1,200, above your $650 limit, and cabin class must be the same for everyone on the reservation.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_YAX4DR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "upgrade_cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_YAX4DR_noah",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_cabin_passengers",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_budget_fit",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_YAX4DR",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "free_bags",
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
