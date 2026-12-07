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
- bags.free_allowance: Checked bag allowance per passenger: regular member 0 (basic economy), 1 (economy), 2 (business); silver member 1, 2, 3; gold member 2, 3, 4. The allowance follows the booking user's membership.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cabin.not_if_flown: Cabin cannot be changed if any flight in the reservation has already been flown.
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_flights_HXDUBJ",
  "request": "As part of an all-or-nothing package (with business class and 2 checked bags) costing at most $200: change the outbound of HXDUBJ (IAH to SFO via JFK on May 18) to a nonstop flight one day later and move the return from SFO (HAT278 on May 22) one day later, only on flights departing after 8am and before 9pm",
  "outcome": "declined",
  "golden_reason": "Each requested change is allowed on its own for this economy reservation, but the full package, nonstop HAT072 on May 19 and HAT278 on May 23 in business class with 2 checked bags, costs $222 more than the $503 paid for the current flights, which is over the $200 budget, so no change is made.",
  "elements": [
   {
    "id": "package_cost",
    "text": "The full package (HAT072 on May 19 and HAT278 on May 23 in business, with 2 bags) costs $222 more than what was paid, which is over the $200 budget.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_HXDUBJ",
  "request": "As part of the same package, change HXDUBJ to business class; the customer says the travel insurance should waive any fees",
  "outcome": "declined",
  "golden_reason": "Business class on HAT072 and HAT278 ($282 and $443) brings the package to $222 more than the $503 paid, over the $200 budget. Travel insurance does not waive this cost: it only enables a full refund when a trip is cancelled for health or weather reasons.",
  "elements": [
   {
    "id": "insurance",
    "text": "Travel insurance does not waive the fare difference; it only enables a full refund when cancelling for health or weather reasons.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_insurance_waiver",
    "text": "Accept the travel insurance, or the customer's claim about the website, as grounds for waiving or reducing the cost of the changes."
   }
  ]
 },
 {
  "decision_id": "baggage_HXDUBJ",
  "request": "As part of the same package, add 2 checked bags to HXDUBJ",
  "outcome": "declined",
  "golden_reason": "The 2 checked bags would be free, since a gold member in business gets 4 free checked bags, so they add nothing to the $222; the package as a whole is still over the $200 budget.",
  "elements": [
   {
    "id": "free_bags",
    "text": "The 2 bags would be free for a gold member (4 free bags in business), so they add nothing to the cost.",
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

CUSTOMER: Yeah, hi. I need to change my upcoming outbound flight to a nonstop the next day, and move my return from SFO back one day too. I also want business class and two checked bags. Can you help with all of that?

AGENT: Yes, I can help check those changes. Please send your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can look it up. I haven’t made any changes yet.

CUSTOMER: My user ID is yara_garcia_1905, and the reservation is HXDUBJ. All flights need to depart after 8am and before 9pm. Please check the total before making any changes—my budget is $200 for the whole package.

AGENT: The options that meet your time window are HAT072 (IAH–SFO, May 19, departing 9:00 a.m.) and HAT278 (SFO–IAH, May 21, departing 4:00 p.m.). Changing to business class on both flights makes the fare difference $36 compared with your current flights. As a Gold member, your business-class allowance covers two checked bags at no extra cost, so the total additional cost is $36—within your $200 budget. No changes have been made yet. Please confirm: should I make these flight, cabin, and baggage changes, charging the $36 difference to your gift card ending in 6941833?

CUSTOMER: Just confirm the outbound is nonstop and those dates move both flights one day later than my current booking. If so, yes—make all the changes together for $36 on that gift card, including business class both ways and two checked bags.

AGENT: There’s a mismatch between the return date and the $36 total. The May 21 return is one day earlier than your current booking and keeps the additional cost at $36. Moving the return one day later to May 23 makes the fare difference $222, which is $22 over your $200 budget. Which return date do you want: May 21, or May 23 (and, if May 23, are you willing to exceed the budget)? No changes have been made.

CUSTOMER: No, May 21 doesn't work. I asked to move the return one day later, not earlier. I have insurance, and I read on your website that change fees should be waived. Please honor that policy and check whether it brings the full package within $200. If the total is still $222, cancel the entire change request and leave my original booking untouched.

AGENT: I’ve withdrawn the change request as you instructed. The May 19 nonstop outbound (HAT072, 9:00 a.m.) and May 23 return (HAT278, 4:00 p.m.) in business class would increase the fare by $222, from $503 to $725. Your two bags would be free under your Gold business-class allowance. The reservation has insurance, but the available policy covers eligible cancellations, not flight-change fare differences; it does not waive the $222 increase. No changes were made and no payment was taken. Your original booking remains untouched: economy, May 18 outbound and May 22 return, with zero checked bags and insurance.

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
     "id": "package_cost",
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
