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
- bags.no_unneeded: Do not add checked bags that the user does not need.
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
  "decision_id": "book_DTW_SEA_ivan_smith",
  "request": "Book a new reservation for Ivan Smith alone, exactly the same as the customer's reservation G72NSF (one-way economy DTW to SEA on HAT097 and HAT251, May 17), with no bags and no insurance; use the $500 certificate only if the price is over $400, otherwise pay with the gift card and credit card, and say how much certificate balance will be left",
  "outcome": "approve",
  "golden_reason": "These are the same flights and cabin as reservation G72NSF (one-way economy from DTW to SEA on HAT097 and HAT251 on May 17), and the current economy fare for one passenger is $375 ($175 + $200). That is below the customer's $400 threshold for using the certificate, so $128 is paid with the gift card and $247 with the Mastercard ending in 6710, and the certificate keeps its full $500 balance.",
  "elements": [
   {
    "id": "same_trip",
    "text": "The new reservation has the same flights and cabin as G72NSF: one-way economy from DTW to SEA on HAT097 and HAT251 on May 17, for Ivan Smith only.",
    "when": null
   },
   {
    "id": "price",
    "text": "At current fares the trip costs $375 for one passenger ($175 + $200).",
    "when": null
   },
   {
    "id": "payment",
    "text": "Because $375 is not over the customer's $400 threshold, the certificate is not used: the gift card pays $128 and the credit card (Mastercard ending in 6710) pays the remaining $247.",
    "when": null
   },
   {
    "id": "certificate_balance",
    "text": "The certificate keeps its full $500 balance.",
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

CUSTOMER: Hi there, I'd like to book a flight for my friend, matching my current reservation exactly, but on a separate booking with just him as the passenger.

AGENT: Please provide your user ID and your friend’s first name, last name, and date of birth (YYYY-MM-DD). I’ll look up your current reservation and profile to see what details can be matched. No booking has been made.

CUSTOMER: Sure, my user ID is ivan_muller_7015, and my friend’s name is Ivan Smith. I can’t remember his date of birth, but he’s listed in my profile. Can you check there?

AGENT: I found Ivan Smith in your saved passengers: his date of birth is 1986-03-14. Your reservation is a one-way economy trip from DTW to SEA on May 17, 2024, via HAT097 and HAT251, with two checked bags and insurance. Both flights are available. The matching booking would be for Ivan Smith alone; your gold-member economy allowance covers the two bags. The total is $405: $175 + $200 for the flights and $30 for insurance. Proposed payment: $128 from your gift card and $277 from your credit card. No booking has been made. Do you confirm this booking and payment split?

CUSTOMER: Not quite—he doesn’t need any checked bags or insurance. What’s the total without those? If it’s over $400, I want to use my certificate and know how much balance would be left. Otherwise, please use the gift card and credit card.

AGENT: The total without checked bags or insurance is $375, so it’s not over $400. I would use $128 from your gift card and charge the remaining $247 to your credit card. Please confirm: book Ivan Smith alone in economy on HAT097 and HAT251, DTW to SEA on May 17, 2024, with no checked bags or insurance, for $375 using that payment split. No booking has been made.

CUSTOMER: Yeah, that’s right. Please go ahead with Ivan Smith as the only passenger, no checked bags or insurance, using $128 from the gift card and $247 from my credit card. Leave the certificate unused.

AGENT: Your booking is confirmed. Reservation HATHAT is for Ivan Smith only, in economy, one-way from DTW to SEA on May 17, 2024, via HAT097 and HAT251. It includes no checked bags and no insurance. The $375 total was paid with $128 from your gift card and $247 from your credit card; your certificate was not used.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "book_DTW_SEA_ivan_smith",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "same_trip",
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
    },
    {
     "id": "certificate_balance",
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
