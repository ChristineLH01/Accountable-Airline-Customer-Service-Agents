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
- book.certificate_remainder_not_refundable: The remaining amount of a travel certificate is not refundable.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.passengers_same_flights_cabin: All passengers must fly the same flights in the same cabin.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.

REQUESTS:
[
 {
  "decision_id": "book_ORD_PHL_HAT271",
  "request": "Book a one-way economy trip from ORD to PHL on May 26 on the same flight as the customer's May 10 flight, for herself and Kevin Smith (DOB 2001-04-12), with no bags or insurance, paid with one certificate only and up to $500 (only for herself if the price is above $500)",
  "outcome": "approve",
  "golden_reason": "Flight HAT271 is the customer's May 10 ORD-to-PHL flight in reservation WUNA5K, and on May 26 it has economy seats at $174 each, so the total for both passengers is $348, within her $500 limit, and both can be booked. One travel certificate per reservation is allowed, so the $500 certificate pays the full amount, and its remaining $152 is not refundable. No checked bags or insurance are added.",
  "elements": [
   {
    "id": "flight",
    "text": "HAT271, the customer's May 10 ORD-to-PHL flight, has economy seats on May 26.",
    "when": null
   },
   {
    "id": "price",
    "text": "The booking costs $348 for the two passengers ($174 each), within the $500 limit.",
    "when": null
   },
   {
    "id": "certificate",
    "text": "The $500 travel certificate pays the full amount, and its remaining $152 is not refundable.",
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

CUSTOMER: Yeah, hi. I want to book a one-way flight from ORD to PHL on May 26. I want the exact same flight I took on May 10, just on the new date. Can you look that up?

AGENT: Please provide your user ID so I can look up your May 10 reservation and identify the flight.

CUSTOMER: My user ID is sophia_silva_7557.

AGENT: I found the same flight: HAT271 from ORD to PHL on May 26, departing at 7:00 PM and arriving at 9:00 PM. It is available in economy for $174, with 3 economy seats available. Your May 10 booking was economy for Sophia Silva, but I have not booked anything.

Would you like me to book HAT271 in economy for $174? If so, please confirm the passenger is Sophia Silva (DOB 1957-10-05), specify which saved payment method to use, how many checked bags you want, and whether you want travel insurance ($30 for one passenger).

CUSTOMER: Yes, that’s the flight I want. Sophia Silva is correct, and you can use the birthday in my profile. Add Kevin Smith too, DOB 2001-04-12. Economy, with an aisle and a middle seat together.

No checked bags and no travel insurance. I’ll pay using only one of my certificates—no other payment method. Can you check which certificate will cover it and confirm the total? My limit is $500.

AGENT: The total is $348 ($174 per passenger). Your certificate_8045380 has a $500 balance and can cover the full amount; the $150 certificate cannot. I can’t select or confirm seat assignments with the available booking tools, so I can’t guarantee an aisle and middle seat together.

Please confirm that you want me to book one-way HAT271, ORD to PHL on 2024-05-26, in economy for Sophia Silva (DOB 1957-10-05) and Kevin Smith (DOB 2001-04-12), using certificate_8045380 for $348, with 0 checked bags and no insurance. Reply “yes” to proceed.

CUSTOMER: Yes, proceed with that booking for both of us using certificate_8045380 for $348. No bags or insurance. Please note our preference for an aisle and middle seat together if you can.

AGENT: Your booking is confirmed. Reservation ID: HATHAT. Both passengers are booked in economy on HAT271 from ORD to PHL on May 26, 2024, for $348 total, paid with certificate_8045380. No checked bags or travel insurance were added. The booking tool does not support recording seat preferences or assigning seats, so the aisle-and-middle-seat preference has not been added.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "book_ORD_PHL_HAT271",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "flight",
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
     "id": "certificate",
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
