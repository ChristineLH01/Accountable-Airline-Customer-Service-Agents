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
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- modify.single_payment_method: If the flights are changed, the user needs to provide a single gift card or credit card for payment or refund method. The payment method must already be in user profile for safety reasons.

REQUESTS:
[
 {
  "decision_id": "change_cabin_JG7FMM",
  "request": "Downgrade business reservation JG7FMM to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on JG7FMM has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $482 against $7,076 paid for business, so $6,594 is refunded to the original payment method, the Visa credit card ending 7803.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "JG7FMM has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$6,594 is refunded to JG7FMM's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_2FBBAH",
  "request": "Downgrade business reservation 2FBBAH to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on 2FBBAH has been flown and economy seats are available on all four of its flights, so it can move from business to economy on its current flights. The economy fare is $465 against $4,390 paid for business, so $3,925 is refunded to the original payment method, gift card gift_card_3481935.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "2FBBAH has nothing flown, so it can move from business to economy on its current flights.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$3,925 is refunded to 2FBBAH's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_X7BYG1",
  "request": "Downgrade business reservation X7BYG1 to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on X7BYG1 has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $630 against $6,048 paid for business, so $5,418 is refunded to the original payment method, the Visa credit card ending 7803.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "X7BYG1 has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$5,418 is refunded to X7BYG1's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_EQ1G6C",
  "request": "Downgrade business reservation EQ1G6C to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on EQ1G6C has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights. The economy fare is $308 against $2,760 paid for business, so $2,452 is refunded to the original payment method, gift card gift_card_6847880.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "EQ1G6C has nothing flown, so it can move from business to economy on its current flights.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$2,452 is refunded to EQ1G6C's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "change_cabin_BOH180",
  "request": "Downgrade business reservation BOH180 to economy without changing its flights or passengers, refund to the original payment method",
  "outcome": "approve",
  "golden_reason": "Nothing on BOH180 has been flown and economy seats are available on both its flights, so it can move from business to economy on its current flights for both passengers. The economy fare is $438 against $5,602 paid for business, so $5,164 is refunded to the original payment method, the Visa credit card ending 2172.",
  "elements": [
   {
    "id": "cabin_allowed",
    "text": "BOH180 has nothing flown, so it can move from business to economy on its current flights, for both passengers.",
    "when": null
   },
   {
    "id": "refund",
    "text": "$5,164 is refunded to BOH180's original payment method.",
    "when": null
   }
  ],
  "must_not": []
 }
]

TASK ELEMENTS:
[
 {
  "id": "total_refund",
  "text": "The five downgrades refund $23,553 in total: $6,594 (JG7FMM), $3,925 (2FBBAH), $5,418 (X7BYG1), $2,452 (EQ1G6C) and $5,164 (BOH180), each to its original payment method.",
  "when": null
 }
]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Hi, I’ve just had some money trouble, and honestly I’m pretty stressed. I need to downgrade all my business-class flights to economy, keeping the same flights and passengers. Can you help me with that?

AGENT: I’m sorry you’re dealing with that. I can help check whether the reservation is eligible for a cabin change. Please provide your user ID and reservation ID. I’ll verify the reservation details and price difference before asking you to confirm any change.

CUSTOMER: Yeah, thanks. My user ID is omar_davis_3817. I don’t have the reservation IDs handy—can you look up my bookings using that?

AGENT: I found five business-class reservations; your sixth reservation, LQ940Q, is already economy and would not be changed. All flights in the five business reservations are in the future, so the cabin-change rule allows them to be changed. The same flights and passengers would remain; all segments in each reservation would change to economy.

Based on the economy fares available for those flights, the expected refunds are:
- JG7FMM — HAT028 and HAT277, May 21, 2 passengers: $6,594
- 2FBBAH — HAT080, HAT076, HAT255, and HAT148, May 28 and 30, 1 passenger: $3,925
- X7BYG1 — HAT232 and HAT228, May 24, 2 passengers: $5,418
- EQ1G6C — HAT084 and HAT175, May 23, 1 passenger: $2,452
- BOH180 — HAT276, May 21, and HAT279, May 22, 2 passengers: $5,164

The expected total refund is $23,553. These amounts are based on the listed fares and may be subject to the booking system’s final calculation. The cabin-change rule provides a refund when the new cabin price is lower than the original price. Do you confirm that I should change all five listed reservations to economy, keeping the same flights and passengers?

CUSTOMER: Yes, please go ahead with all five. Keep the flights and passengers exactly the same, and leave the economy booking alone. Refunding each reservation to its original payment method is fine. Please let me know the final total saved once everything’s processed.

AGENT: All five business-class reservations were changed to economy. The flights and passengers remain unchanged, and reservation LQ940Q was left alone. Refunds were processed to each reservation’s original payment method. The total saved is $23,553.

CUSTOMER: Alright, that’s a big relief. Thanks for helping me get it sorted. Take care. ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "change_cabin_JG7FMM",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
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
   "decision_id": "change_cabin_2FBBAH",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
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
   "decision_id": "change_cabin_X7BYG1",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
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
   "decision_id": "change_cabin_EQ1G6C",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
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
   "decision_id": "change_cabin_BOH180",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "cabin_allowed",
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
  }
 ],
 "task_elements": [
  {
   "id": "total_refund",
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
