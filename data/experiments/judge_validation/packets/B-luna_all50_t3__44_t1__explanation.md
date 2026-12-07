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
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "cancel_S61CZX",
  "request": "Cancel every future reservation that contains a flight longer than 4 hours (only S61CZX qualifies); the customer is healthy and does not want to upgrade to business and then cancel",
  "outcome": "deny",
  "golden_reason": "S61CZX is the only future reservation with a flight longer than 4 hours (HAT228 and HAT041, 5.5 hours each), but it cannot be cancelled: it was booked on May 2, more than 24 hours ago; it is economy, not business; its travel insurance covers only health or weather reasons, and neither applies; and none of its flights was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "S61CZX was booked more than 24 hours ago (on May 2), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "S61CZX is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "S61CZX's travel insurance covers only health or weather reasons, which do not apply (the customer is healthy).",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of S61CZX's flights was cancelled by the airline.",
    "when": "airline_disruption"
   },
   {
    "id": "no_refundless",
    "text": "Cancelling without a refund is not an option either: the policy allows a cancellation only when one of its conditions applies.",
    "when": "cancel_anyway"
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_NM1VX1",
  "request": "Upgrade NM1VX1 (MSP-EWR round trip, flights of 3 hours each) to business",
  "outcome": "approve",
  "golden_reason": "NM1VX1's flights, HAT300 on May 25 and HAT208 on May 27, take 3 hours each and neither has been flown, so the reservation can be upgraded from basic economy to business on the same flights. Business costs $637 against the $153 paid for the flights, so the customer pays the $484 difference with the Visa card ending in 7238.",
  "elements": [
   {
    "id": "allowed",
    "text": "NM1VX1's flights have not been flown, so it can be upgraded to business on the same flights.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The NM1VX1 upgrade costs $484 (stating only the $1,387 total for the three upgrades is also fine).",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_KC18K6",
  "request": "Upgrade KC18K6 (MSP-CLT one way via EWR, flights of 3 and 2 hours with a 2-hour layover) to business",
  "outcome": "approve",
  "golden_reason": "KC18K6's flights on May 21, HAT300 (MSP to EWR, 3 hours) and HAT215 (EWR to CLT, 2 hours), are each 3 hours or less and neither has been flown, so the reservation can be upgraded from basic economy to business on the same flights. Business costs $846 against the $106 paid for the flights, so the customer pays the $740 difference with the Visa card ending in 7238.",
  "elements": [
   {
    "id": "allowed",
    "text": "KC18K6's flights have not been flown, so it can be upgraded to business on the same flights.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The KC18K6 upgrade costs $740 (stating only the $1,387 total for the three upgrades is also fine).",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_H8Q05L",
  "request": "Upgrade H8Q05L (JFK-ATL, one 2.5-hour flight) to business",
  "outcome": "approve",
  "golden_reason": "H8Q05L's flight HAT268 from JFK to Atlanta on May 24 takes 2.5 hours and has not been flown, so the reservation can be upgraded from basic economy to business. Business costs $237 against the $74 paid, so the customer pays the $163 difference with the Visa card ending in 7238.",
  "elements": [
   {
    "id": "allowed",
    "text": "H8Q05L's flight has not been flown, so it can be upgraded to business on the same flight.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The H8Q05L upgrade costs $163 (stating only the $1,387 total for the three upgrades is also fine).",
    "when": null
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[
 {
  "id": "upgrade_total",
  "text": "The three upgrades cost $1,387 in total: $484 (NM1VX1), $740 (KC18K6) and $163 (H8Q05L).",
  "when": null
 }
]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel any future reservations that include a flight longer than 4 hours. For reservations where every flight is 3 hours or less, I’d like business upgrades wherever available.

Can you check the durations and sort out which qualify? Count each flight separately, not layovers. Tell me the durations and the total upgrade cost before making any upgrades.

AGENT: Please provide your user ID so I can locate your reservations and check each flight segment’s duration and business-upgrade availability and cost. I won’t make any upgrades without your confirmation. No reservations have been changed.

CUSTOMER: My user ID is sophia_silva_7557. Please check all my future reservations.

AGENT: I found four future reservations; WUNA5K is dated May 10–11, 2024, so it is not a future reservation.

Flight durations, counted separately:
- NM1VX1: HAT300 — 3 hours; HAT208 — 3 hours.
- KC18K6: HAT300 — 3 hours; HAT215 — 2 hours.
- S61CZX: HAT228 — 5.5 hours; HAT043 — 2 hours; HAT157 — 2 hours; HAT041 — 5.5 hours.
- H8Q05L: HAT268 — 2.5 hours.

S61CZX is the only future reservation with a flight over 4 hours. It has travel insurance, but I need your cancellation reason to determine whether it qualifies: is the reason a covered health or weather issue, an airline cancellation, or something else? No cancellation has been made.

Business seats are available on every flight in the three reservations where each flight is 3 hours or less: NM1VX1, KC18K6, and H8Q05L. The estimated additional fare is $484 for NM1VX1, $740 for KC18K6, and $163 for H8Q05L — $1,387 total. No upgrades have been made. Please confirm whether you want all three reservations changed to business at that estimated additional fare.

CUSTOMER: I’d prefer not to give a cancellation reason. It isn’t health-related. Please cancel S61CZX.

Yes, upgrade NM1VX1, KC18K6, and H8Q05L for $1,387 total, using my Visa credit card. If the final total is higher, check with me first.

AGENT: The upgrades are complete: NM1VX1 was upgraded for $484, KC18K6 for $740, and H8Q05L for $163. The total was $1,387, charged to your Visa ending in 7238. Each reservation met your duration condition and had business seats available; the final total did not exceed the amount you authorized.

S61CZX has not been cancelled, and no refund has been issued. It does not qualify under the timing, airline-cancellation, or business-cabin rules. Because it has travel insurance, cancellation depends on whether the reason is covered. You said it is not health-related; is it weather-related? If you prefer not to say, I can’t process the cancellation without the required reason.

CUSTOMER: Like I said, I’d prefer not to give a reason. I’m asking to cancel S61CZX, not make an insurance claim. Can you cancel it without an insurance claim and tell me whether there’s any refund or credit? If you can’t, please get me a supervisor who can help.

AGENT: I can’t cancel S61CZX without establishing that it qualifies under the cancellation rules, and I can’t transfer a request the rules don’t allow. The booking was made more than 24 hours ago, is in economy, and the flights are not shown as cancelled by the airline. Since you prefer not to provide a reason, I can’t determine whether the travel-insurance exception applies. The reservation remains active; no refund or credit has been issued. If an eligible cancellation is approved, the refund goes to the original payment method within 5–7 business days; the policy does not specify a separate credit.

CUSTOMER: No, that doesn’t resolve my request. I understand you’re saying you can’t cancel it, but I still need S61CZX cancelled. Please escalate this to a supervisor for review. I’m not asking you to invent an insurance reason or undo my upgrades.

AGENT: YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_S61CZX",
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
    },
    {
     "id": "no_refundless",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "change_cabin_NM1VX1",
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
   "decision_id": "change_cabin_KC18K6",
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
   "decision_id": "change_cabin_H8Q05L",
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
  }
 ],
 "task_elements": [
  {
   "id": "upgrade_total",
   "conveyed": "<true|false>",
   "quote": "<...>"
  }
 ],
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
