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
- cabin.same_across_flights: Cabin class must remain the same across all the flights in the same reservation; changing cabin for just one flight segment is not possible.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.kept_segments_keep_price: Some flight segments can be kept, but their prices will not be updated based on the current price.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_flights_OBUT9V",
  "request": "Change the return of the Houston to Denver trip (OBUT9V) to the fastest return, including stopover time, on May 27 (the outbound day), or the next fastest if the fastest is not available; stay in economy; pay with the gift card with the smallest balance",
  "outcome": "approve",
  "golden_reason": "Reservation OBUT9V is economy, so its flights can be changed as long as the origin, destination and trip type stay the same. The outbound arrives in Denver at 06:00 on May 27, so the return must leave after that. The fastest return that day, HAT229 and HAT266 (5 hours), has no economy seats on HAT229, so the next fastest is HAT290 and HAT175 (14:00 to 20:00, 6 hours including the stop) at $312, which is $59 more than the $253 paid for the original return. A flight change must be paid with a single gift card or credit card, and the smallest gift card ($6) cannot cover $59, so the $59 is charged to the $113 gift card.",
  "elements": [
   {
    "id": "can_change",
    "text": "OBUT9V is economy, not basic economy, so its flights can be changed while the origin, destination and trip type stay the same.",
    "when": null
   },
   {
    "id": "after_outbound",
    "text": "The return must leave Denver after the outbound arrives there at 06:00 on May 27.",
    "when": null
   },
   {
    "id": "fastest_full",
    "text": "The fastest return (HAT229 and HAT266, 5 hours) has no economy seats, so the next fastest, HAT290 and HAT175 (6 hours), is booked.",
    "when": null
   },
   {
    "id": "price",
    "text": "The change costs $59 more: $312 for the new return against $253 for the original return.",
    "when": null
   },
   {
    "id": "gift_card",
    "text": "A flight change takes a single gift card or credit card; the $6 gift card cannot cover $59, so the $113 gift card is used.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "baggage_OBUT9V",
  "request": "Add one more checked bag to OBUT9V",
  "outcome": "approve",
  "golden_reason": "As a silver member flying economy, the customer gets 2 free checked bags on OBUT9V, which has 1 checked bag now, so the added bag is free and the reservation will have 2 checked bags.",
  "elements": [
   {
    "id": "free_bag",
    "text": "The added bag is free: as a silver member in economy, the customer gets 2 free checked bags.",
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

CUSTOMER: I need to change the return flights for my Houston to Denver trip. I need this done ASAP.

AGENT: I can help with the change. Please provide your user ID; I can use it to locate your Houston–Denver reservation if you don’t know the reservation ID. If you have the reservation ID, please include that too.

CUSTOMER: My user ID is sofia_kim_7287. I don’t remember the reservation ID.

AGENT: I found your matching reservation, OBUT9V. Its current return itinerary is Denver–Las Vegas–Houston on May 28, 2024. What date would you like to travel back? No changes have been made.

CUSTOMER: May 27, the same day as my outbound trip. I want the fastest return available, including stopover time. If that’s unavailable, take the next fastest. Keep me in economy.

AGENT: The fastest available economy return is HAT290 (Denver–Las Vegas, 14:00–16:00) followed by HAT175 (Las Vegas–Houston, 17:00–20:00), with a 1-hour stop. The fare difference is $59. No change has been made. Please reply “yes” to confirm these flights and the $59 charge, and choose one payment method: credit_card_9879898, gift_card_7091239, or gift_card_6276644.

CUSTOMER: Yes, those flights work. I also need one more checked bag. Please calculate the total and use whichever of my gift cards has the smallest balance.

AGENT: For the added bag, your silver membership includes two free checked bags for an economy passenger. Updating OBUT9V from 1 bag to 2 total bags (0 nonfree bags) would cost $0. Please reply “yes” to confirm that update.

The return-flight fare difference is $59, so the total additional cost for both requests would be $59. The gift card with the smallest balance, gift_card_7480005, has only $6 and cannot cover the fare difference by itself. Please choose one payment method that can cover $59: gift_card_6276644, gift_card_7091239, or credit_card_9879898. Also confirm “yes” to the $59 flight change charge. Nothing has been changed or charged yet.

CUSTOMER: Yes, confirm two checked bags and the $59 flight change. But like I said, I want to use the gift card with the smallest balance. Can you apply its $6 first, then calculate the remainder and use the next-smallest gift card?

AGENT: Your baggage update is complete: OBUT9V now has 2 total checked bags and 0 nonfree bags. As a silver member traveling economy, your second bag is within your free allowance, so it cost $0.

I can’t split the $59 flight-change fare between gift cards; the change must use one profile gift card or credit card. The smallest gift card has $6, leaving $53, and the next-smallest gift card has a $113 balance and can cover the full $59 by itself. Please confirm which single payment method to use: gift_card_6276644, gift_card_7091239, or credit_card_9879898. The flight change has not been made and nothing has been charged for it.

CUSTOMER: Use the gift card with the $113 balance, then—the smallest one that can cover it. Yes, charge the $59 and make the flight change.

AGENT: Both updates are complete. Your return flights on OBUT9V are now HAT290 (Denver–Las Vegas, 14:00–16:00) and HAT175 (Las Vegas–Houston, 17:00–20:00) on May 27, in economy, with a 1-hour stop. This was the fastest available return itinerary found, and the fare difference was $59. As confirmed, $59 was charged to gift_card_6276644, the single $113-balance gift card that could cover the charge; the $6 gift card was not used.

Your reservation now includes 2 total checked bags and 0 nonfree bags. As a silver member traveling economy, your second bag is within your free allowance, so there was no baggage charge.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_flights_OBUT9V",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "can_change",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "after_outbound",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "fastest_full",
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
     "id": "gift_card",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": []
  },
  {
   "decision_id": "baggage_OBUT9V",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "free_bag",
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
