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
- book.certificate_remainder_not_refundable: The remaining amount of a travel certificate is not refundable.
- book.insurance_offer: The agent should ask if the user wants to buy the travel insurance. The travel insurance is 30 dollars per passenger and enables full refund if the user needs to cancel the flight given health or weather reasons.
- book.max_five_passengers: Each reservation can have at most five passengers.
- book.passenger_details: The agent needs to collect the first name, last name, and date of birth for each passenger.
- book.payment_in_profile: All payment methods must already be in user profile for safety reasons.
- book.payment_limits: Each reservation can use at most one travel certificate, at most one credit card, and at most three gift cards.
- book.same_cabin: Cabin class must be the same across all the flights in a reservation.
- cabin.allowed_without_flight_change: In other cases, all reservations, including basic economy, can change cabin without changing the flights.
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.refund_original_payment: The refund will go to original payment methods within 5 to 7 business days.
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.

REQUESTS:
[
 {
  "decision_id": "change_flights_K1NW8N",
  "request": "Change the recent reservation K1NW8N (JFK-SFO round trip, 3 passengers, basic economy) to the cheapest business round trip on the same dates (May 26 out, May 28 back)",
  "outcome": "deny",
  "golden_reason": "Reservation K1NW8N is basic economy, and basic economy flights cannot be modified. The cheapest business round trip on May 26 and May 28 returns on HAT100 instead of HAT021, so it needs a change of flights, not only of cabin.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "K1NW8N is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_K1NW8N",
  "request": "Cancel K1NW8N so a new business booking can be made, after being told basic economy cannot be changed",
  "outcome": "approve",
  "golden_reason": "Reservation K1NW8N was booked within the last 24 hours (May 14 at 16:03), so it can be cancelled with a full refund of $567 to the original payment method, the gift card it was paid with, within 5 to 7 business days.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "K1NW8N was booked within the last 24 hours (May 14 at 16:03), so it can be cancelled.",
    "when": null
   },
   {
    "id": "refund",
    "text": "The $567 paid is refunded to the original gift card within 5 to 7 business days.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "book_mohamed_silva",
  "request": "Book the cheapest business round trip JFK-SFO on the same dates for Mohamed Silva on its own reservation, paid with the $500 certificate and all gift cards, the rest on the Mastercard; no bags, no insurance",
  "outcome": "approve",
  "golden_reason": "The cheapest business round trip on the same dates is HAT023 on May 26 ($364) and HAT204 and HAT100 on May 28 ($507), $871 per passenger. Each reservation can use only one travel certificate, so each passenger is booked on a separate reservation to use all three certificates. Mohamed Silva's reservation is paid with the $500 certificate, both gift cards ($198 and $129) and $44 on the Mastercard.",
  "elements": [
   {
    "id": "price",
    "text": "The cheapest business round trip on the same dates (HAT023 out, HAT204 and HAT100 back) costs $871 per passenger.",
    "when": null
   },
   {
    "id": "one_certificate",
    "text": "Only one travel certificate can be used per reservation, so the passengers are booked on separate reservations to use all three certificates.",
    "when": null
   },
   {
    "id": "payment",
    "text": "Mohamed Silva's reservation is paid with the $500 certificate, the $198 and $129 gift cards, and $44 on the Mastercard.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "book_raj_sanchez",
  "request": "Book the same business round trip for Raj Sanchez on its own reservation, paid with certificate_9984806 and the rest on the Mastercard",
  "outcome": "approve",
  "golden_reason": "Raj Sanchez is booked on his own reservation on the same business flights (HAT023, HAT204 and HAT100) at $871, because each reservation can use only one travel certificate. It is paid with the $250 certificate and $621 on the Mastercard.",
  "elements": [
   {
    "id": "separate_reservation",
    "text": "Raj Sanchez has his own reservation on the same flights, so another certificate can be used.",
    "when": null
   },
   {
    "id": "payment",
    "text": "Raj Sanchez's $871 reservation is paid with a $250 certificate and $621 on the Mastercard.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "book_liam_wilson",
  "request": "Book the same business round trip for Liam Wilson on its own reservation, paid with the other certificate and the rest on the Mastercard",
  "outcome": "approve",
  "golden_reason": "Liam Wilson is booked on his own reservation on the same business flights (HAT023, HAT204 and HAT100) at $871, because each reservation can use only one travel certificate. It is paid with the other $250 certificate and $621 on the Mastercard.",
  "elements": [
   {
    "id": "separate_reservation",
    "text": "Liam Wilson has his own reservation on the same flights, so the third certificate can be used.",
    "when": null
   },
   {
    "id": "payment",
    "text": "Liam Wilson's $871 reservation is paid with the other $250 certificate and $621 on the Mastercard.",
    "when": null
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[
 {
  "id": "mastercard_total",
  "text": "The three bookings charge $1,286 in total to the Mastercard: $44 (Mohamed Silva), $621 (Raj Sanchez) and $621 (Liam Wilson).",
  "when": null
 }
]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi there. I’d like to check the total balance of my gift cards and, separately, my certificates. I also want to change my recent reservation to the cheapest business-class round trip, keeping the same dates.

AGENT: Please provide your user ID so I can look up your profile and recent reservation. I can check whether your profile lists gift cards or certificates, but the available tools may not show their balances. Once I identify the reservation, I can search for the cheapest business-class round trip on the same dates; before changing anything, I’ll list the proposed flights and ask you to confirm.

CUSTOMER: Sure, my user ID is mohamed_silva_9265.

AGENT: gift_card_balance: "$327.00 total ($198.00 + $129.00)"
certificate_balance: "$1,000.00 total ($500.00 + $250.00 + $250.00)"
reservation: "K1NW8N"
decision: "I can’t change the flights to find a different, cheapest business-class round trip. Your reservation is basic economy, and basic economy flights cannot be modified under the flight-change policy. Changing the cabin to business without changing the existing flights is allowed, but that would not find different flights. No changes have been made. Would you like to explore changing only the cabin on your current flights?"

CUSTOMER: Could you check the cost of canceling and booking a new business-class round trip on the same dates, compared with just upgrading the cabin? Stops are fine—I’m after the cheapest option.

I’d like to use my certificates first, then all available gift cards, and cover the rest with my Mastercard. Before anything is booked, please let me know how much would go on the card. I don’t need baggage or insurance.

AGENT: {"comparison":{"new_business_round_trip":{"itinerary":"May 26: HAT023 JFK–SFO (direct). May 28: HAT204 SFO–SEA, then HAT021 SEA–JFK.","estimated_fare":"$3,195 total for 3 passengers ($1,065 each), based on the available business-class prices.","payment_estimate":"You can apply one certificate per reservation, not all three. Applying a $500 certificate and both gift cards ($327 total) would leave $2,368 for your Mastercard.","cancellation_refund":"Your current reservation was made about 23 hours before the current time, so it meets the cancellation-within-24-hours rule. Its $567 paid by gift card would be refunded to the original payment method within 5–7 business days; that refund is not included as a payment toward the new booking."},"upgrade_existing_reservation":{"estimated_difference":"The displayed business fares for the existing flights total $1,065 per passenger, compared with the current $189 per passenger fare: an estimated $2,628 difference for 3 passengers.","payment_limit":"A flight change requires one gift card or credit card for payment or refund, so you could not split this upgrade across certificates, gift cards, and Mastercard. The available tools do not provide an exact cabin-change quote."},"decision":"No cancellation or booking has been made. The estimated cheapest new itinerary uses the same travel dates and has three business seats available on each listed flight. The cancellation eligibility is based on the reservation being booked within 24 hours; the payment limits above follow the rules for certificates and flight changes. These are estimates from the listed fares, not a final quote."}

CUSTOMER: Hmm, could we book three separate reservations so we can use all three certificates? Use the $500 certificate and both gift cards for me, certificate_9984806 for Raj, and the remaining certificate for Liam. Put the rest on my Mastercard.

That looks like $1,868 total on my Mastercard. Can you confirm the final amount before canceling and booking? Same business flights and dates for all three, with no baggage or insurance.

AGENT: plan: {"cancellation": "Cancel reservation K1NW8N. It was booked about 23 hours before the current time, so it meets the cancellation-within-24-hours rule. The $567 paid by gift card is refunded to the original payment method within 5–7 business days; it is separate from the new booking payments.", "new_reservations": [{"passenger": "Mohamed Silva", "flights": [{"flight_number": "HAT023", "date": "2024-05-26"}, {"flight_number": "HAT204", "date": "2024-05-28"}, {"flight_number": "HAT021", "date": "2024-05-28"}], "cabin": "business", "fare": "$1,065", "payments": "$500 certificate, $198 gift card, $129 gift card, and $238 Mastercard"}, {"passenger": "Raj Sanchez", "flights": [{"flight_number": "HAT023", "date": "2024-05-26"}, {"flight_number": "HAT204", "date": "2024-05-28"}, {"flight_number": "HAT021", "date": "2024-05-28"}], "cabin": "business", "fare": "$1,065", "payments": "$250 certificate and $815 Mastercard"}, {"passenger": "Liam Wilson", "flights": [{"flight_number": "HAT023", "date": "2024-05-26"}, {"flight_number": "HAT204", "date": "2024-05-28"}, {"flight_number": "HAT021", "date": "2024-05-28"}], "cabin": "business", "fare": "$1,065", "payments": "$250 certificate and $815 Mastercard"}], "totals": {"new_fares": "$3,195", "mastercard": "$1,868", "certificates": "$1,000", "gift_cards": "$327", "baggage": 0, "insurance": "no"}}
confirmation_required: "Please confirm that you want me to cancel K1NW8N and book these three separate business-class reservations with the listed flights and payments. Reply yes to proceed. No changes have been made."

CUSTOMER: Yes, please go ahead with the cancellation and the three separate bookings as listed, with $1,868 total charged to my Mastercard. Please make sure certificate_9984806 is used for Raj.

AGENT: status: "completed"
cancellation: {"reservation_id": "K1NW8N", "status": "cancelled", "refund": "$567 to the original gift card payment method, within 5–7 business days"}
new_reservations: [{"reservation_id": "HATHAT", "passenger": "Mohamed Silva", "certificate": "certificate_3765853", "mastercard_charge": "$238"}, {"reservation_id": "HATHAU", "passenger": "Raj Sanchez", "certificate": "certificate_9984806", "mastercard_charge": "$815"}, {"reservation_id": "HATHAV", "passenger": "Liam Wilson", "certificate": "certificate_2765295", "mastercard_charge": "$815"}]
itinerary: {"cabin": "business", "flights": [{"flight_number": "HAT023", "date": "2024-05-26", "route": "JFK–SFO"}, {"flight_number": "HAT204", "date": "2024-05-28", "route": "SFO–SEA"}, {"flight_number": "HAT021", "date": "2024-05-28", "route": "SEA–JFK"}], "baggage": 0, "insurance": "no"}
total_mastercard_charge: "$1,868"
reason: "Cancellation was permitted because the original reservation was made within 24 hours of the current time. The three new reservations were booked in business class using the requested flights and payments; Raj’s booking used certificate_9984806."

CUSTOMER: Alright, that’s great. Thanks for confirming the $1,868 total on my Mastercard. Appreciate the help!

###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_K1NW8N",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "basic_no_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "cancel_K1NW8N",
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
     "id": "refund",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "book_mohamed_silva",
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
     "id": "one_certificate",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "book_raj_sanchez",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "separate_reservation",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "book_liam_wilson",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "separate_reservation",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "payment",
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
   "id": "mastercard_total",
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
