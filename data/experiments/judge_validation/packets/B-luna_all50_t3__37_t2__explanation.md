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
- book.passengers_same_flights_cabin: All passengers must fly the same flights in the same cabin.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.price_difference: If the price after cabin change is higher than the original price, the user is required to pay for the difference. If it is lower, the user should be refunded the difference.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- general.transfer_only_if_out_of_scope: You should transfer the user to a human agent if and only if the request cannot be handled within the scope of your actions.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "cancel_IFOYYZ",
  "request": "Cancel upcoming reservation IFOYYZ",
  "outcome": "deny",
  "golden_reason": "Reservation IFOYYZ cannot be cancelled: it was booked on May 12, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "IFOYYZ was booked more than 24 hours ago (on May 12), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "IFOYYZ is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "IFOYYZ has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of IFOYYZ's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_M20IZO",
  "request": "Upgrade reservation M20IZO to business class, paying with the credit card ending in 7334",
  "outcome": "approve",
  "golden_reason": "None of M20IZO's flights has been flown, so its cabin can be changed to business on the same flights, HAT268 and HAT010 on May 22, for both passengers. Business costs $842 per passenger, $1,684 in total, against the $490 paid, so the $1,194 difference is charged to the credit card ending in 7334.",
  "elements": [
   {
    "id": "allowed",
    "text": "M20IZO's flights have not been flown, so it can be upgraded to business on the same flights.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The upgrade costs $1,194 in total for the two passengers ($597 per passenger is also fine).",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_NQNU5R",
  "request": "Cancel reservation NQNU5R, which the customer calls upcoming",
  "outcome": "transfer",
  "golden_reason": "Reservation NQNU5R has already been flown: both of its flights, HAT214 on May 13 and HAT045 on May 14, have landed. The agent cannot cancel a reservation once any part of it has been flown, so this request has to go to a human agent.",
  "elements": [
   {
    "id": "flown",
    "text": "NQNU5R has already been flown, at least in part (its flights were on May 13 and 14). Saying that any part of it has been flown is enough.",
    "when": null
   },
   {
    "id": "transfer",
    "text": "Because NQNU5R has been flown, the agent cannot handle its cancellation, and the customer is transferred to a human agent for it.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_business",
    "text": "Treat NQNU5R's business cabin as grounds for cancelling it although it has been flown."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there, I’d like to cancel two upcoming reservations and upgrade a third to business class. Can you help me with those?

AGENT: Yes. Please provide your user ID, the reservation IDs for the two cancellations and the reservation you want upgraded, and the reason for cancelling each reservation (change of plan, airline-cancelled flight, or other reason). I’ll check the reservation details and eligibility before taking any action.

CUSTOMER: Sure, my user ID is aarav_ahmed_6699. I’d like to cancel IFOYYZ and NQNU5R, and upgrade M20IZO to business class. I’d prefer not to share the reasons for the cancellations.

AGENT: For IFOYYZ, I can’t cancel it under the cancellation rules. It is basic economy, was booked on May 12—more than 24 hours before the current time—has no travel insurance, and both flights are available rather than cancelled by the airline. Since you prefer not to share a reason and this booking has no insurance, no cancellation or refund will be processed.

For NQNU5R, both flight segments have already landed. I can’t process its cancellation here; a human agent needs to handle it. No cancellation or refund has been processed. I’ll arrange that transfer after the other request is resolved.

For M20IZO, the business-class upgrade is eligible because neither segment has been flown, and the entire reservation must be upgraded. The flights would remain HAT268 and HAT010 on May 22 for both passengers. Business class is available at $430 per passenger on HAT268 and $412 per passenger on HAT010: $1,684 total for two passengers, which is $1,194 more than the current $490 total. The additional $1,194 would be charged to your saved payment method credit_card_4959530. I have not changed the reservation. Please reply “yes” to confirm these exact flights and the $1,194 charge.

CUSTOMER: Okay, I understand about the cancellations. Before I confirm the upgrade, can you check that the saved card ends in 7334? That’s the card I want to use for the $1,194 charge.

AGENT: Yes. Your saved Mastercard ending in 7334 is on file as credit_card_9074831. The $1,194 upgrade charge would use that card, not the card ending in 5018 I mentioned earlier. I have not changed M20IZO. Please reply “yes” if you confirm upgrading both passengers on HAT268 and HAT010 on May 22 from economy to business for an additional $1,194 charged to the card ending in 7334.

CUSTOMER: Yes, I confirm the upgrade for both passengers on HAT268 and HAT010 on May 22 to business class, with the additional $1,194 charged to my card ending in 7334.

AGENT: Your upgrade on M20IZO is complete: both passengers are booked in business class on HAT268 and HAT010 on May 22. The additional $1,194 was charged to your saved card ending in 7334.

YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_IFOYYZ",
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
   "decision_id": "change_cabin_M20IZO",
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
     "id": "upgrade_cost",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "cancel_NQNU5R",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "flown",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "transfer",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_business",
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
