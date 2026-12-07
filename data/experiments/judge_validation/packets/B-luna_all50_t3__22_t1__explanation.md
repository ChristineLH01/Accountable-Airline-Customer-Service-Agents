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
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_FQ8APE",
  "request": "Change the passenger on the New York to Chicago trip (FQ8APE) to the customer himself, Omar Rossi",
  "outcome": "approve",
  "golden_reason": "Passenger details on a reservation can be changed as long as the number of passengers stays the same. FQ8APE keeps one passenger, so Ivan Garcia is replaced by Omar Rossi, with the date of birth from his profile.",
  "elements": [
   {
    "id": "count_unchanged",
    "text": "The passenger can be changed because FQ8APE still has one passenger; only the number of passengers cannot change.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_FQ8APE",
  "request": "Upgrade FQ8APE to economy, paying with a gift card",
  "outcome": "approve",
  "golden_reason": "No flight on FQ8APE has been flown, so the basic economy reservation can change cabin to economy on its existing flights HAT056 and HAT138. Economy on those flights costs $340 against the $131 paid in fares, so the customer pays the $209 difference, charged to the $280 gift card.",
  "elements": [
   {
    "id": "not_flown",
    "text": "No flight on FQ8APE has been flown, so its cabin can be changed (basic economy included) without changing the flights.",
    "when": null
   },
   {
    "id": "price",
    "text": "The upgrade to economy costs $209 more ($340 in economy against $131 paid).",
    "when": null
   },
   {
    "id": "payment",
    "text": "The $209 is charged to the $280 gift card.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "baggage_FQ8APE",
  "request": "Have 3 checked bags on FQ8APE",
  "outcome": "approve",
  "golden_reason": "After the upgrade FQ8APE is economy, and as a gold member the customer gets 3 free checked bags per economy passenger, so all 3 bags are free.",
  "elements": [
   {
    "id": "free_bags",
    "text": "All 3 bags are free: as a gold member in economy (after the upgrade), the customer gets 3 free checked bags.",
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

CUSTOMER: Hi there, I want to make some changes to my upcoming trip from New York to Chicago. I’d like to change the passenger to myself, upgrade to economy, and have three checked bags.

AGENT: Please provide your user ID so I can find your reservation. If you know the reservation ID, please include it too. I’ll check the booking details and then confirm the exact changes with you before making any updates.

CUSTOMER: Sure, my user ID is omar_rossi_1241. I don’t have the reservation ID handy.

AGENT: I found your reservation FQ8APE for EWR to Chicago (ORD), with a connection in Houston on May 25. Please confirm with “yes” if you want me to make all of these changes: replace the current passenger with you, Omar Rossi (DOB 1970-06-06); change both flights from basic economy to economy; and add three checked bags. The listed economy fare difference is $209, charged to your saved credit card ending in 6437. As a gold member, your three bags are within the free checked-bag allowance for economy. No changes have been made yet.

CUSTOMER: The passenger, economy upgrade, and three bags sound right, but I’d prefer to pay with a gift card instead. Can we do that?

AGENT: Yes. Your saved gift card has a $280 balance and can cover the listed $209 economy fare difference, leaving $71. Please reply “yes” to confirm I should change the passenger to you (Omar Rossi, DOB 1970-06-06), move both flight segments to economy, set baggage to three total, and charge the $209 difference to gift_card_8190333. No changes have been made yet.

CUSTOMER: Yes, please go ahead with those changes and use the gift card.

AGENT: Your changes to reservation FQ8APE are complete. Both flight segments—HAT056 (EWR–IAH) and HAT138 (IAH–ORD) on May 25—are now in economy. The $209 listed fare difference was charged to gift_card_8190333; based on its previously shown $280 balance, $71 remains. The passenger is now you, Omar Rossi (DOB 1970-06-06), with the passenger count unchanged at one. Three checked bags have been added at no charge: as a gold member, your economy allowance is three free checked bags for this reservation.

CUSTOMER: Alright, that’s great, thanks a lot. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_FQ8APE",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "count_unchanged",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_FQ8APE",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "not_flown",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "price",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "baggage_FQ8APE",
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
