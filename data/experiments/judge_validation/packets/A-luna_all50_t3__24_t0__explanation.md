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
- bags.extra_fee: Each extra baggage is 50 dollars.
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- passengers.count_unchanged: The user can modify passengers but cannot modify the number of passengers. Even a human agent cannot modify the number of passengers.

REQUESTS:
[
 {
  "decision_id": "passengers_H9ZU1C",
  "request": "Remove Ethan Lopez from reservation H9ZU1C",
  "outcome": "deny",
  "golden_reason": "The number of passengers on a reservation cannot be changed, so Ethan Lopez cannot be removed from H9ZU1C.",
  "elements": [
   {
    "id": "passenger_count",
    "text": "The number of passengers on a reservation cannot be changed.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_H9ZU1C",
  "request": "Cancel H9ZU1C instead, since Ethan cannot be removed (the customer will rebook later)",
  "outcome": "deny",
  "golden_reason": "Reservation H9ZU1C cannot be cancelled: it was booked on May 1, more than 24 hours ago; it is economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "H9ZU1C was booked more than 24 hours ago (on May 1), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "H9ZU1C is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "H9ZU1C has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of H9ZU1C's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "book_JFK_SEA",
  "request": "Book the cheapest direct round trip from New York (EWR or JFK) to the West Coast, out May 20 and back May 25, for Mia Kim, basic economy if cheaper, using the full free bag allowance, no insurance, paid with the smaller gift card first and then the larger one",
  "outcome": "approve",
  "golden_reason": "The cheapest direct round trip from New York to the West Coast on those dates is JFK to Seattle on HAT069 (May 20) and HAT276 (May 25) at $106 in basic economy. Up to three gift cards can be used on a reservation, so the $39 gift card is used up first and the remaining $67 comes from the $203 gift card. As a silver member in basic economy, the customer gets 1 free checked bag, so 1 bag is included at no charge, and no travel insurance is added.",
  "elements": [
   {
    "id": "price",
    "text": "The round trip costs $106 in total.",
    "when": null
   },
   {
    "id": "payment",
    "text": "The $39 gift card is used up first and the remaining $67 is paid with the $203 gift card.",
    "when": null
   },
   {
    "id": "free_bag",
    "text": "The checked bag is free: as a silver member in basic economy, Mia Kim gets 1 free checked bag.",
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

CUSTOMER: Yeah, hi. I need to remove a passenger from an existing reservation. Can you help with that?

AGENT: I can’t remove a passenger from an existing reservation. The policy allows passenger details to be changed only if the number of passengers stays the same; the number of passengers cannot be changed, even by a human agent.

CUSTOMER: Okay, then can you cancel the reservation instead? I can rebook it myself later.

AGENT: I can help check whether the reservation is eligible for cancellation. Please provide your user ID, reservation ID, and reason for cancelling: change of plan, airline cancelled the flight, or other.

CUSTOMER: My user ID is mia_kim_4397, and the reservation is H9ZU1C. Other—I need to remove Ethan, and you said that isn't possible.

AGENT: I can’t cancel reservation H9ZU1C. Under the cancellation rules, a reservation can be cancelled only if it was booked within the last 24 hours, the airline cancelled the flight, it is a business booking, or travel insurance covers the reason. This reservation was booked on May 1, is economy, has no travel insurance, and your reason is “other,” so none of those conditions applies.

CUSTOMER: Okay, leave that reservation as it is. I also want to book the cheapest nonstop round trip from New York—either EWR or JFK—to anywhere on the West Coast. Depart May 20, return May 25. Basic economy is fine if it's cheaper. Can you find that?

AGENT: The cheapest nonstop round trip I found is JFK–SEA–JFK in basic economy for $106 total: HAT069 on May 20 ($51) and HAT276 on May 25 ($55). Availability shown: 17 basic-economy seats outbound and 18 return. Would you like to book this itinerary?

CUSTOMER: Yes, book that one. I want to use my smaller gift card first, then the larger one. Include all my free baggage allowance, but no insurance.

AGENT: I found your gift cards: gift_card_7359776 has $39 and gift_card_7773485 has $203. To prepare the booking, please provide the first name, last name, and date of birth for each traveler. Your silver membership includes one free checked bag per passenger in basic economy; please tell me how many checked bags you need so I don’t add bags you won’t use. I’ll use the smaller gift card first, then the larger one, and no insurance. Once I have those details, I’ll list the complete booking details for your confirmation before booking.

CUSTOMER: It's just me, Mia Kim. My date of birth is in my profile—please look it up. Add one checked bag so I use my full free allowance.

AGENT: Please confirm this booking by replying “yes”: round trip, JFK–SEA on May 20, 2024 (HAT069) and SEA–JFK on May 25, 2024 (HAT276), basic economy, for Mia Kim (DOB 1965-06-09). Total fare is $106. I’ll apply your smaller gift card first ($39 from gift_card_7359776), then $67 from gift_card_7773485. I’ll include 1 checked bag at no charge, using your silver-member basic-economy allowance, and no travel insurance.

CUSTOMER: Yes, confirm and book it with those details.

AGENT: Your booking is confirmed. Reservation ID: HATHAT. It’s a round trip in basic economy: HAT069 from JFK to SEA on May 20, 2024, and HAT276 from SEA to JFK on May 25, 2024, for Mia Kim. The $106 fare was charged as $39 to gift_card_7359776 and $67 to gift_card_7773485. It includes one checked bag at no charge under your silver-member basic-economy allowance, with no travel insurance.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "passengers_H9ZU1C",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "passenger_count",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "cancel_H9ZU1C",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "booked_24h",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "cabin",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "insurance",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "airline_cancel",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "book_JFK_SEA",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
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
    },
    {
     "id": "free_bag",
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
