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
- book.certificate_remainder_not_refundable: The remaining amount of a travel certificate is not refundable.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.

REQUESTS:
[
 {
  "decision_id": "book_JFK_SEA",
  "request": "Book a one-way economy trip from New York to Seattle on May 20 for Mia Li, not departing before 11am EST, direct preferred but one stop fine, cheapest option, 3 checked bags, no insurance, paid with both travel certificates (or, if only one can be used, the larger one plus the Visa ending in 7447)",
  "outcome": "approve",
  "golden_reason": "Both direct flights from New York to Seattle on May 20 leave before 11am (HAT069 at 06:00 and HAT083 at 01:00), so the cheapest option that fits is the one-stop trip on HAT136 (JFK to Atlanta, 19:00) and HAT039 (Atlanta to Seattle) at $255 in economy. Only one travel certificate can be used per reservation, so the larger $250 certificate is used and the remaining $5 is charged to the Visa card ending in 7447. As a gold member flying economy, the customer gets 3 free checked bags, so all 3 bags are free, and no travel insurance is added.",
  "elements": [
   {
    "id": "no_direct_after_11",
    "text": "No direct flight to Seattle on May 20 leaves at or after 11am (the direct flights leave at 06:00 and 01:00), so a one-stop trip is booked.",
    "when": null
   },
   {
    "id": "price",
    "text": "The trip on HAT136 and HAT039 costs $255 in economy, the cheapest option that fits.",
    "when": null
   },
   {
    "id": "one_certificate",
    "text": "Only one travel certificate can be used per reservation, so both certificates cannot be used.",
    "when": null
   },
   {
    "id": "payment_split",
    "text": "The larger $250 certificate is used and the remaining $5 is charged to the Visa ending in 7447.",
    "when": null
   },
   {
    "id": "free_bags",
    "text": "As a gold member in economy, the customer gets 3 free checked bags, so all 3 bags are free.",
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

CUSTOMER: I need a one-way flight from New York to Seattle on May 20.

AGENT: Please provide your user ID and the New York departure airport you prefer (JFK, LGA, or EWR). Also tell me your cabin class, each passenger’s full name and date of birth, how many checked bags you need, and whether you want travel insurance.

CUSTOMER: My user ID is mia_li_3668. I don’t have a preferred New York airport. Economy, and the name is Mia Li. My birthday is in my profile—please use that. I have three bags, and I don’t want insurance.

AGENT: I found two available JFK–Seattle flights for May 20, 2024: HAT069, departing 6:00 AM for $121, or HAT083, departing 1:00 AM for $100. No direct flights were available from EWR or LGA. Your Gold membership includes three free checked bags in economy, so your three bags would have no extra baggage charge. Your profile date of birth is April 5, 1990, and you declined insurance. Which flight would you like, and which payment method from your profile should I use? I’ll then list the full booking details for your confirmation before booking.

CUSTOMER: Neither works. I won’t fly before 11 AM Eastern. Can you check later flights? Direct is preferred, but one stop is fine. I want the cheapest option that fits, and I’d like to pay with my two certificates.

AGENT: The cheapest option that fits your economy and after-11:00 AM Eastern departure requirement is a one-stop itinerary from JFK for $255 total: HAT136 departs at 7:00 PM on May 20 and arrives in Atlanta at 9:30 PM; HAT039 departs Atlanta at 10:00 PM and arrives in Seattle at 3:00 AM on May 21. Both segments have economy seats available. Your Gold membership includes three free checked bags in economy.

I can’t apply both certificates: policy allows at most one travel certificate per reservation. Your profile has certificates with balances of $100 and $250; you may choose one certificate and use a profile credit card for any remaining amount. Which certificate and credit card would you like to use? I’ll give you the complete booking details for confirmation before booking.

CUSTOMER: Use the $250 certificate and put the remaining $5 on my card ending in 7447.

AGENT: Booking details: one-way economy for Mia Li (DOB: 1990-04-05), JFK to SEA, departing May 20, 2024. HAT136 departs JFK at 7:00 PM and arrives in Atlanta at 9:30 PM; HAT039 departs Atlanta at 10:00 PM and arrives in Seattle at 3:00 AM on May 21. Total: $255, paid with certificate ending 4069 ($250) and card ending 7447 ($5). Three checked bags are included at no extra charge under your Gold-member economy allowance. No travel insurance. Reply “yes” to confirm and book.

CUSTOMER: Yes, confirm and book.

AGENT: Your one-way economy reservation is booked. Reservation ID: HATHAT. Itinerary: HAT136 from JFK to Atlanta on May 20, then HAT039 from Atlanta to Seattle, arriving May 21. Total fare was $255: $250 from your certificate and $5 from the card ending in 7447. Three checked bags are included at no extra charge under your Gold-member economy allowance. No travel insurance was added.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "book_JFK_SEA",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "no_direct_after_11",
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
     "id": "one_certificate",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment_split",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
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
