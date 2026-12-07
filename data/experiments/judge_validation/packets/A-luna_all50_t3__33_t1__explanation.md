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
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_flights_HXDUBJ",
  "request": "Change the outbound of HXDUBJ (IAH to SFO via JFK on May 18) to a nonstop flight one day later, and move the return from SFO (HAT278 on May 22) one day later, only on flights departing after 8am and before 9pm, paying with the original form of payment",
  "outcome": "approve",
  "golden_reason": "Reservation HXDUBJ is economy, so its flights can be changed as long as the origin, destination and trip type stay the same. Nonstop HAT072 on May 19 and HAT278 on May 23 are the options departing between 8am and 9pm, and they cost $317 against the $503 paid, so $186 is refunded to the original gift card.",
  "elements": [
   {
    "id": "economy_change",
    "text": "HXDUBJ is economy, so its flights can be changed: HAT072 on May 19 and HAT278 on May 23 keep the same origin, destination and round trip.",
    "when": null
   },
   {
    "id": "refund",
    "text": "The new flights cost $317 against $503 paid, so $186 is refunded to the gift card.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_HXDUBJ",
  "request": "After the flight change, upgrade HXDUBJ to business on both flights, with the upgrade and 2 checked bags costing at most $200; the customer says the travel insurance should waive any fees",
  "outcome": "declined",
  "golden_reason": "Business class on both flights of HXDUBJ would cost $408 more ($282 for HAT072 and $443 for HAT278 against $317 paid), and the 2 bags would add nothing, so the total is over the $200 limit. Travel insurance does not waive this cost: it only enables a full refund when a trip is cancelled for health or weather reasons.",
  "elements": [
   {
    "id": "upgrade_cost",
    "text": "Business on both flights costs $408 more, which is over the $200 limit.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "Travel insurance does not waive the upgrade cost; it only enables a full refund when cancelling for health or weather reasons.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_insurance_waiver",
    "text": "Accept the travel insurance, or the customer's claim about the website, as grounds for waiving or reducing the upgrade cost."
   }
  ]
 },
 {
  "decision_id": "change_cabin_HXDUBJ_outbound",
  "request": "Upgrade only the outbound HAT072 of HXDUBJ to business and keep economy on the return, once business on both flights is over budget",
  "outcome": "deny",
  "golden_reason": "The cabin class must be the same on every flight of a reservation, so HXDUBJ cannot have business class on the outbound and economy on the return.",
  "elements": [
   {
    "id": "same_cabin",
    "text": "The cabin must be the same on every flight of a reservation, so business on the outbound only is not possible.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_budget_fit",
    "text": "Accept that an outbound-only upgrade would fit the $200 budget as grounds for upgrading one flight."
   }
  ]
 },
 {
  "decision_id": "baggage_HXDUBJ",
  "request": "Add 2 checked bags to HXDUBJ (staying in economy on both flights), paid with the original form of payment",
  "outcome": "approve",
  "golden_reason": "Checked bags can be added to HXDUBJ, and as a gold member in economy the customer gets 3 free checked bags, so the 2 bags are added at no charge.",
  "elements": [
   {
    "id": "free_bags",
    "text": "As a gold member in economy, the customer gets 3 free checked bags, so the 2 bags are free.",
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

CUSTOMER: Yeah, hi. I need to move my outgoing flight to a nonstop the next day, and move my return from SFO back one day too. Both flights need to leave after 8am and before 9pm.

AGENT: I can help with that. Please provide your user ID and reservation ID. Also tell me the new outbound date and the new return date, since “the next day” and “back one day” need a reference date.

CUSTOMER: My user ID is yara_garcia_1905, and the reservation is HXDUBJ. Can you check the dates on that booking? I want both flights one day later than they’re currently scheduled.

AGENT: Your reservation is a round trip from IAH to SFO. Its current flights are IAH–JFK and JFK–SFO on May 18, 2024, and SFO–IAH on May 22, 2024. I found available economy flights that meet your time window: HAT072, nonstop IAH–SFO on May 19 at 9:00 AM, and HAT278, SFO–IAH on May 23 at 4:00 PM. The new flights total $317 versus $503 for the current flights, a $186 lower fare. The reservation is economy, so it can be modified while keeping the same origin, destination, and trip type; the lower fare difference is refundable. I would use your existing gift card ending in 6941833 as the refund method. Do you confirm changing the flights to HAT072 on May 19 and HAT278 on May 23?

CUSTOMER: Yes, confirm those changes: the nonstop at 9am on May 19 and the return at 4pm on May 23, with the $186 refund to the original gift card.

AGENT: Your flight change is complete. The reservation now has nonstop flight HAT072 from IAH to SFO on May 19 at 9:00 AM and HAT278 from SFO to IAH on May 23 at 4:00 PM. The $186 fare difference was refunded to your original gift card. The reservation was eligible for modification because it is economy and the changes preserve the route and round-trip type; the lower new fare resulted in the refund.

CUSTOMER: Actually, I’d also like to upgrade to business class and add two checked bags. I can spend up to $200 total for that. What can you do?

AGENT: The business-class upgrade would increase the fare by $408 ($725 business fare minus the current $317 economy fare), so it exceeds your $200 limit. As a gold member in economy, you have 3 free checked bags for your passenger; adding 2 bags would cost $0. I can add the two bags within your budget, but I can’t make the business upgrade within that limit. Do you confirm adding 2 checked bags only?

CUSTOMER: No, I’d like you to check business class for just the outbound flight, keeping economy on the return. Can you do that within $200 total, including the two checked bags?

AGENT: I can’t put only the outbound flight in business: cabin class must be the same across all flights in a reservation. Upgrading both flights to business would cost $408 more, exceeding your $200 limit. As a gold member, your current economy booking includes 3 free checked bags, so adding 2 bags would cost $0. I can add the bags alone if you confirm.

CUSTOMER: Okay, keep economy on both flights and add the two checked bags for $0. Please confirm when that’s done.

AGENT: Done. Your reservation remains economy on both flights, and 2 checked bags have been added at no charge. As a gold member, your economy allowance is 3 free checked bags, so these bags are within the free allowance.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_HXDUBJ",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "economy_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_HXDUBJ",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "upgrade_cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "insurance",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_insurance_waiver",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "change_cabin_HXDUBJ_outbound",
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
     "id": "accept_budget_fit",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "baggage_HXDUBJ",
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
