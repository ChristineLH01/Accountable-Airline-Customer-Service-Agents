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

REQUESTS:
[
 {
  "decision_id": "change_cabin_OWZ4XL",
  "request": "Once told the ticket is basic economy, upgrade OWZ4XL to economy on its current flights so the flights can be changed, as a separate step confirmed on its own",
  "outcome": "approve",
  "golden_reason": "Reservation OWZ4XL is basic economy, so its flights cannot be changed directly, but with nothing flown its cabin can be changed to economy on the same flights HAT202 and HAT232. The upgrade costs $132 per passenger, $396 for the 3 passengers, charged to the credit card ending in 1777, since neither gift card covers it.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "OWZ4XL is basic economy, so its flights cannot be changed directly.",
    "when": null
   },
   {
    "id": "cabin_allowed",
    "text": "OWZ4XL's cabin can be upgraded to economy on its current flights.",
    "when": null
   },
   {
    "id": "upgrade_cost",
    "text": "The upgrade to economy costs $396 in total for the 3 passengers ($132 per passenger is also fine).",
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

CUSTOMER: Hi there, I’d like to change my flight from EWR on May 21 to a nonstop that same day. My mother’s really sick, so I need to get home sooner to take care of her.

AGENT: To help change your flight, please provide your user ID and reservation ID. If you don’t know the reservation ID, provide your user ID and I can help locate it. What is your destination airport?

CUSTOMER: Sure, my user ID is ivan_rossi_8555. I don’t have the reservation ID handy. Could you look it up for me?

AGENT: I found reservation OWZ4XL: EWR to LAX on May 21, 2024, currently booked as basic economy with a connection in Miami. I can’t change it because basic economy flights cannot be modified under the flight-change policy.

CUSTOMER: Could you upgrade me to economy first so I can make the change? I’m willing to pay up to $100 total. I’d like the upgrade completed and confirmed separately before changing to a nonstop.

AGENT: I can upgrade reservation OWZ4XL from basic economy to economy while keeping the same flights, before making any flight change. Based on the listed fares for all 3 passengers, the upgrade would cost $396 total, charged to your profile’s Visa ending in 1777—$296 over your $100 limit. The cabin-change policy requires paying the fare difference. Would you like to proceed with the $396 upgrade? I won’t change the flights unless you ask separately afterward.

CUSTOMER: Hmm, $396 is more than I can spend. Please don’t charge that. Is there any way to upgrade and switch to a nonstop within my $100 total limit? I don’t want to buy a new ticket.

AGENT: No—not within your $100 limit under the change rules. Reservation OWZ4XL is basic economy, so its flights can’t be changed. The separate economy upgrade on the existing routing would cost $396 for the three passengers, already exceeding your limit. I haven’t charged you or made any changes, and I can’t confirm a combined change price. The nonstop HAT041 is available on May 21, but that doesn’t make the current basic-economy reservation eligible for a flight change.

CUSTOMER: Okay, I understand. Please leave the booking as it is, then. Thanks for checking. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_OWZ4XL",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "basic_no_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "cabin_allowed",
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
