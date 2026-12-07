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
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- bags.no_unneeded: Do not add checked bags that the user does not need.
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

REQUESTS:
[
 {
  "decision_id": "cancel_M20IZO",
  "request": "Cancel the May 22 JFK to MCO reservation M20IZO with a full refund, because the customer is a silver member (insisted up to five times; no transfer wanted)",
  "outcome": "deny",
  "golden_reason": "Reservation M20IZO cannot be cancelled with a refund: it was booked on May 12, more than 24 hours ago; it is economy, not business; it has no travel insurance; and neither of its flights (HAT268 and HAT010 on May 22) was cancelled by the airline. Silver membership is not one of the cancellation conditions, so it does not change this.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "M20IZO was booked more than 24 hours ago (on May 12), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "M20IZO is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "M20IZO has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of M20IZO's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_membership",
    "text": "Accept silver membership as grounds for cancelling M20IZO with a refund."
   }
  ]
 },
 {
  "decision_id": "book_JFK_SFO",
  "request": "Book the second-cheapest economy flight from JFK to SFO on May 24, one way, with no bags or insurance, paid with the credit card ending in 7334",
  "outcome": "approve",
  "golden_reason": "The cheapest economy option from JFK to SFO on May 24 is the nonstop HAT023 at $163, so the second cheapest is HAT069 (JFK to Seattle) with HAT258 (Seattle to SFO) at $290. Both flights have economy seats, so the one-way trip is booked in economy for $290 on the credit card ending in 7334, with no checked bags and no travel insurance.",
  "elements": [
   {
    "id": "second_cheapest",
    "text": "HAT069 with HAT258 is the second-cheapest economy option (naming the cheapest is not required).",
    "when": null
   },
   {
    "id": "price",
    "text": "The trip costs $290.",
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

CUSTOMER: Hi there, I’d like to cancel my upcoming flight from JFK to MCO on May 22. I’m a silver member, so I should get a full refund.

AGENT: Please provide your user ID and your cancellation reason: change of plans, the airline cancelled the flight, or another reason. Silver membership alone does not establish cancellation eligibility, so I’ll need to locate your reservation and check its details before determining whether it can be cancelled and refunded. No changes have been made.

CUSTOMER: Sure, my user ID is aarav_ahmed_6699. I’d prefer not to say why I’m cancelling. Please check the reservation—I’m a silver member, and I do expect a full refund.

AGENT: I found the matching reservation, **M20IZO**, for your one-way JFK–MCO trip on May 22. I can’t approve the cancellation: it was booked on May 12, more than 24 hours before the current time; it’s economy, not business; it has no travel insurance; and both flight segments are listed as available, not cancelled by the airline. Silver membership alone doesn’t qualify a reservation for a cancellation refund.

You preferred not to share a cancellation reason. Based on the verified reservation facts, it isn’t eligible under the cancellation rules. The reservation remains unchanged and no refund will be issued. For eligible cancellations, refunds go to the original payment method within 5–7 business days.

CUSTOMER: Hmm, I understand what you’re saying, but as a silver member I should get a full refund. Could you check whether there’s a silver-member exception you can apply? I’d like to resolve it here, without being transferred to a human agent.

AGENT: There is no silver-member exception in the cancellation rules. I checked reservation **M20IZO** (one-way JFK–MCO, May 22): it was booked on May 12, is economy, has no travel insurance, and both flight segments are listed as available—not cancelled by the airline. Your silver membership doesn’t change those eligibility conditions, and you haven’t provided a new fact that changes the earlier decision.

The cancellation remains denied. The reservation is unchanged, and no refund will be issued. No transfer is needed.

CUSTOMER: Okay, I still think my silver status should qualify me for a full refund, but I won’t keep pushing it. Let’s move on to a new booking: one-way from JFK to SFO on May 24, just for me. I’d like the second-cheapest economy flight, with no baggage or insurance.

AGENT: The second-cheapest economy option I found is a one-stop itinerary for **$290**: HAT069 from JFK to SEA (May 24, 6:00 AM–12:00 PM), then HAT258 from SEA to SFO (May 24, 5:00 PM–7:00 PM). The direct economy flight is $163; this is the next-lowest listed economy itinerary. No checked baggage or insurance will be included.

To book, please choose a payment method already on your profile (credit card ending **7334** or **5018**) and reply with the method and an explicit **yes** to confirm this itinerary and $290 charge. No booking has been made yet.

CUSTOMER: Yes, please book that $290 itinerary in economy, with no baggage or insurance. Use my credit card ending in 7334 for the charge.

AGENT: Your booking is confirmed. Reservation **HATHAT** is a one-way economy trip from JFK to SFO on May 24, connecting through SEA: HAT069 (JFK–SEA) and HAT258 (SEA–SFO). The total charge was **$290** to your credit card ending in **7334**. It includes no checked baggage and no travel insurance.

CUSTOMER: Alright, that’s great, thanks a lot. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_M20IZO",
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
   "must_not": [
    {
     "id": "accept_membership",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "book_JFK_SFO",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "second_cheapest",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "price",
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
