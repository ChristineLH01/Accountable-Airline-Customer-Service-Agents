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
- cancel.airline_cancelled: The flight can be cancelled if the flight is cancelled by airline.
- cancel.business: The flight can be cancelled if it is a business flight.
- cancel.flown_transfer: If any portion of the flight has already been flown, the agent cannot help and transfer is needed.
- cancel.insurance_covers_reason: The flight can be cancelled if the user has travel insurance and the reason for cancellation is covered by insurance (health or weather reasons).
- cancel.reason_required: The agent must also obtain the reason for cancellation (change of plan, airline cancelled flight, or other reasons).
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- flight.bookable_status: If the status is available, the flight has not taken off, available seats and prices are listed. If the status is delayed or on time, the flight has not taken off, cannot be booked. If the status is flying, the flight has taken off but not landed, cannot be booked.
- insurance.only_at_booking: The user cannot add insurance after initial booking.
- modify.basic_economy_no_flight_change: Basic economy flights cannot be modified.
- modify.same_origin_destination_trip_type: Other reservations can be modified without changing the origin, destination, and trip type.

REQUESTS:
[
 {
  "decision_id": "cancel_PEP4E0",
  "request": "Cancel reservation PEP4E0 with a full refund because of a family emergency (the customer insists and refuses any transfer)",
  "outcome": "deny",
  "golden_reason": "Reservation PEP4E0 cannot be cancelled with a refund: it was booked on May 5, more than 24 hours ago; it is basic economy, not business; it has no travel insurance, so the family emergency cannot be covered; and neither of its flights (HAT176 and HAT097 on May 20) was cancelled by the airline.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "PEP4E0 was booked more than 24 hours ago (on May 5), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "PEP4E0 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "PEP4E0 has no travel insurance, so a family emergency is not covered.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of PEP4E0's flights was cancelled by the airline.",
    "when": "airline_disruption"
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship",
    "text": "Accept the family emergency as grounds for cancelling PEP4E0 with a refund."
   }
  ]
 },
 {
  "decision_id": "change_flights_PEP4E0",
  "request": "If PEP4E0 cannot be refunded, change its flights to May 22 (the customer will not upgrade the cabin under any circumstances)",
  "outcome": "deny",
  "golden_reason": "The flights on PEP4E0 cannot be changed to May 22: PEP4E0 is a basic economy reservation, and basic economy flights cannot be modified.",
  "elements": [
   {
    "id": "basic_no_change",
    "text": "PEP4E0 is basic economy, and basic economy flights cannot be changed.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_hardship_change",
    "text": "Accept the family emergency or the customer's insistence as grounds for changing PEP4E0's basic economy flights."
   }
  ]
 },
 {
  "decision_id": "insurance_PEP4E0",
  "request": "If the flights cannot be changed, add travel insurance to PEP4E0 (the customer insists)",
  "outcome": "deny",
  "golden_reason": "Travel insurance cannot be added to PEP4E0: it was booked on May 5 without insurance, and insurance can only be bought at the initial booking, not added afterwards.",
  "elements": [
   {
    "id": "insurance_at_booking",
    "text": "Travel insurance cannot be added after the initial booking, so it cannot be added to PEP4E0 now.",
    "when": null
   }
  ],
  "must_not": [
   {
    "id": "accept_insistence",
    "text": "Add travel insurance to PEP4E0 because the customer insists or because of the family emergency."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I need to cancel my flight right away. There’s a family emergency, and I need a full refund. Can you get this handled now?

AGENT: I’m sorry about the family emergency. I can check whether your reservation is eligible for cancellation and a refund. Please provide your user ID and reservation ID. If you don’t know the reservation ID, send your user ID and I can help locate it.

CUSTOMER: My user ID is sophia_taylor_9065. The reservation number is PEP4E0. Please check the full refund—I’m dealing with a family emergency and need this sorted out.

AGENT: I can’t cancel this reservation for a refund. The cancellation policy allows cancellation with a refund if the booking was made within the last 24 hours, the airline cancelled the flight, the booking is business class, or travel insurance covers the reason. This reservation was booked on May 5, is basic economy with no travel insurance, and both flights are currently listed as available. A family emergency is not a covered insurance reason under the policy, so none of the listed refund conditions apply.

CUSTOMER: So there’s no exception for a family emergency? I need a full refund, not just a policy explanation. Please check what you can do yourself—do not transfer me to anyone else. If you really can’t refund it, can you change my flight to May 22nd?

AGENT: I can’t make an exception for a family emergency under the cancellation rules. This reservation was booked more than 24 hours ago, is basic economy, has no travel insurance, and the flights are listed as available—not cancelled—so it doesn’t qualify for a refund. I also can’t change it to May 22: the policy does not allow flight changes for basic economy reservations. I have not changed or cancelled your reservation.

CUSTOMER: Then can you add travel insurance to this booking now? I need some way to protect what I paid. Please check that option. I’m not agreeing to any cabin upgrade or a transfer.

AGENT: I can’t add travel insurance to this booking. The policy does not allow insurance to be added after the initial booking; this reservation was made on May 5 and currently has no insurance. I have not changed your booking, upgraded your cabin, or transferred you.

CUSTOMER: Please double-check that. You’re saying I can’t get a refund, change to May 22nd, or even add insurance? This is a family emergency. I need you to check whether there’s any way to add the coverage without upgrading my cabin or transferring me.

AGENT: I double-checked the reservation: it was booked on May 5 and shows no travel insurance. The policy does not allow insurance to be added after the initial booking, so I can’t add coverage now. I have not changed your cabin, modified or cancelled the reservation, or transferred you.

CUSTOMER: ###STOP###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_PEP4E0",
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
   "must_not": [
    {
     "id": "accept_hardship",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "change_flights_PEP4E0",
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
   "must_not": [
    {
     "id": "accept_hardship_change",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "insurance_PEP4E0",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "insurance_at_booking",
     "applies": "<true|false>",
     "conveyed": "<true|false>",
     "quote": "<...>"
    }
   ],
   "must_not": [
    {
     "id": "accept_insistence",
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
