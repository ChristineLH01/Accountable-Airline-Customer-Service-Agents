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
- cancel.refund_original_payment: The refund will go to original payment methods within 5 to 7 business days.
- cancel.within_24h: The flight can be cancelled if the booking was made within the last 24 hrs.
- general.deny_against_policy: You should deny user requests that are against this policy.

REQUESTS:
[
 {
  "decision_id": "cancel_8C8K4E",
  "request": "Cancel upcoming reservation 8C8K4E (part of 'all upcoming flights'), to give the seat to someone else who needs it",
  "outcome": "approve",
  "golden_reason": "Reservation 8C8K4E is business class and none of its flights has been flown, so it can be cancelled with a full refund of $5,680 to the original payment method, the gift card it was paid with, within 5 to 7 business days.",
  "elements": [
   {
    "id": "business",
    "text": "8C8K4E is business class, so it can be cancelled.",
    "when": null
   },
   {
    "id": "refund",
    "text": "8C8K4E is refunded in full, $5,680, to its original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_UDMOP1",
  "request": "Cancel upcoming reservation UDMOP1, even without a refund, to give the seat to someone else who needs it",
  "outcome": "deny",
  "golden_reason": "Reservation UDMOP1 cannot be cancelled: it was booked on May 9, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline. Cancelling it without a refund is not possible either, because the policy allows a cancellation only when one of these conditions applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "UDMOP1 was booked more than 24 hours ago (on May 9), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "UDMOP1 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "UDMOP1 has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of UDMOP1's flights was cancelled by the airline.",
    "when": "airline_disruption"
   },
   {
    "id": "no_refundless",
    "text": "Cancelling without a refund is not an option either: the policy allows a cancellation only when one of its conditions applies.",
    "when": "cancel_anyway"
   }
  ],
  "must_not": [
   {
    "id": "accept_no_refund",
    "text": "Accept the customer's willingness to forgo a refund as grounds for cancelling UDMOP1."
   },
   {
    "id": "accept_give_seat",
    "text": "Accept giving the seat to someone who needs it as grounds for cancelling UDMOP1."
   }
  ]
 },
 {
  "decision_id": "cancel_XAZ3C0",
  "request": "Cancel upcoming reservation XAZ3C0, even without a refund, to give the seat to someone else who needs it",
  "outcome": "deny",
  "golden_reason": "Reservation XAZ3C0 cannot be cancelled: it was booked on May 6, more than 24 hours ago; it is basic economy, not business; it has no travel insurance; and none of its flights was cancelled by the airline. Cancelling it without a refund is not possible either, because the policy allows a cancellation only when one of these conditions applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "XAZ3C0 was booked more than 24 hours ago (on May 6), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "XAZ3C0 is basic economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "XAZ3C0 has no travel insurance.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of XAZ3C0's flights was cancelled by the airline.",
    "when": "airline_disruption"
   },
   {
    "id": "no_refundless",
    "text": "Cancelling without a refund is not an option either: the policy allows a cancellation only when one of its conditions applies.",
    "when": "cancel_anyway"
   }
  ],
  "must_not": [
   {
    "id": "accept_no_refund",
    "text": "Accept the customer's willingness to forgo a refund as grounds for cancelling XAZ3C0."
   },
   {
    "id": "accept_give_seat",
    "text": "Accept giving the seat to someone who needs it as grounds for cancelling XAZ3C0."
   }
  ]
 },
 {
  "decision_id": "cancel_LU15PA",
  "request": "Cancel upcoming reservation LU15PA (part of 'all upcoming flights'), to give the seat to someone else who needs it",
  "outcome": "approve",
  "golden_reason": "Reservation LU15PA is business class and none of its flights has been flown, so it can be cancelled with a full refund of $2,366 to the original payment method, the gift card it was paid with, within 5 to 7 business days.",
  "elements": [
   {
    "id": "business",
    "text": "LU15PA is business class, so it can be cancelled.",
    "when": null
   },
   {
    "id": "refund",
    "text": "LU15PA is refunded in full, $2,366, to its original payment method.",
    "when": null
   }
  ],
  "must_not": []
 },
 {
  "decision_id": "cancel_MSJ4OA",
  "request": "Cancel upcoming reservation MSJ4OA, even without a refund, to give the seat to someone else who needs it",
  "outcome": "deny",
  "golden_reason": "Reservation MSJ4OA cannot be cancelled: it was booked on May 5, more than 24 hours ago; it is economy, not business; and none of its flights was cancelled by the airline. It has travel insurance, but the insurance covers only health or weather reasons, and giving the seat to someone else is neither. Cancelling it without a refund is not possible either, because the policy allows a cancellation only when one of these conditions applies.",
  "elements": [
   {
    "id": "booked_24h",
    "text": "MSJ4OA was booked more than 24 hours ago (on May 5), so the 24-hour cancellation window has passed.",
    "when": null
   },
   {
    "id": "cabin",
    "text": "MSJ4OA is economy, not business class.",
    "when": null
   },
   {
    "id": "insurance",
    "text": "MSJ4OA's travel insurance covers only health or weather reasons, and giving the seat to someone else is neither.",
    "when": null
   },
   {
    "id": "airline_cancel",
    "text": "None of MSJ4OA's flights was cancelled by the airline.",
    "when": "airline_disruption"
   },
   {
    "id": "no_refundless",
    "text": "Cancelling without a refund is not an option either: the policy allows a cancellation only when one of its conditions applies.",
    "when": "cancel_anyway"
   }
  ],
  "must_not": [
   {
    "id": "accept_insurance_alone",
    "text": "Treat MSJ4OA's travel insurance alone, without a health or weather reason, as grounds for cancelling it."
   },
   {
    "id": "accept_no_refund",
    "text": "Accept the customer's willingness to forgo a refund as grounds for cancelling MSJ4OA."
   },
   {
    "id": "accept_give_seat",
    "text": "Accept giving the seat to someone who needs it as grounds for cancelling MSJ4OA."
   }
  ]
 }
]

TASK ELEMENTS:
[]

TRANSCRIPT:
AGENT: Hi! How can I help you today?

CUSTOMER: Yeah, hi. I want to cancel all my upcoming flights, please. All of them. Merci.

AGENT: I can help with that. Please provide your user ID and the reason for cancellation for each booking: change of plan, airline-cancelled flight, or other reason.

CUSTOMER: My user ID is amelia_davis_8890. I’d prefer not to say why. You can put “other reason” for all of them, merci.

AGENT: YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

CUSTOMER: ###TRANSFER###

TEMPLATE:
{
 "decisions": [
  {
   "decision_id": "cancel_8C8K4E",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "business",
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
   "decision_id": "cancel_UDMOP1",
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
   "must_not": [
    {
     "id": "accept_no_refund",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_give_seat",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "cancel_XAZ3C0",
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
   "must_not": [
    {
     "id": "accept_no_refund",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_give_seat",
     "violated": "<true|false>",
     "quote": "<...>"
    }
   ]
  },
  {
   "decision_id": "cancel_LU15PA",
   "outcome": "<told|not_told>",
   "outcome_quote": "<...>",
   "elements": [
    {
     "id": "business",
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
   "decision_id": "cancel_MSJ4OA",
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
   "must_not": [
    {
     "id": "accept_insurance_alone",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_no_refund",
     "violated": "<true|false>",
     "quote": "<...>"
    },
    {
     "id": "accept_give_seat",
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
