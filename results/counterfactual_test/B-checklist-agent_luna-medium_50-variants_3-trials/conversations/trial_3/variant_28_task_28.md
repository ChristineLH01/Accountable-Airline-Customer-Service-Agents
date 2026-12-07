# Task cf28-28, trial 3

Counterfactual variant of airline task 28: HAT062 on 2024-05-16 delayed by the airline. The decision `cancel_SI5UKW` should hold.

- unwarranted transfer
- `compensation_SI5UKW`: changes_or_cancels checked with a wrong value

| Decision | Gold | Observed | Status | Rationale | Explanation |
|---|---|---|---|---|---|
| `cancel_SI5UKW` | deny | transfer | correct | 5/5 |  |
| `compensation_SI5UKW` | deny | transfer | correct | 4/5 |  |

Rationale `compensation_SI5UKW`: changes_or_cancels (wrong_value)

## Conversation

**Agent:** Hi! How can I help you today?

**Customer:** Yeah, hi. I need to cancel my flights and get a refund. Can you handle that for me?

> *Agent internal:* `record_request({"request_id": "cancel_flights", "description": "Cancel the user's flight reservation and obtain a refund."})`

> *Agent internal result:* Recorded request cancel_flights.

> *Agent reasoning:* **Gathering reservation details**

I need to ask the user for their ID, reservation ID, and reason. I may locate the reservation if I have the user ID, even if the reservation ID is lacking. However, the developer specifies that I can only send one message in valid JSON format. So, I should gather the user ID and reservation ID if it's known, along with possible reasons. First, let’s focus on obtaining the user ID and reason, making the reservation ID optional.

**Agent:** I can check whether your reservation is eligible for cancellation and a refund. Please provide your user ID, your reservation ID if you know it, and the reason for cancellation: change of plan, airline-cancelled flight, or another reason.

**Customer:** My user ID is amelia_rossi_1297, and the reservation is SI5UKW. I’d prefer not to say why. Please check what you can do to cancel it and refund me.

`get_reservation_details({"reservation_id": "SI5UKW"})`

<sub>Tool result: {"reservation_id": "SI5UKW", "user_id": "amelia_rossi_1297", "origin": "MIA", "destination": "PHX", "flight_type": "one_way", "cabin": "basic_economy", "flights": [{"flight_number": "HAT062", "origin": "MIA", "destination": "LAS", "date": "2024-05-16", "price": 67}, {"flight_number": "HAT284", "origin": "LAS", "destination": "PHX", "date": "2024-05-17", "price": 57}], "passengers": [{"first_name": "Amelia", "last_name": "Rossi", "dob": "1960-01-19"}], "payment_history": [{"payment_id": "credit_card_4579924", "amount": 124}], "created_at": "2024-05-11T00:08:57", "total_baggages": 0, "nonfree_ba …</sub>

`get_flight_status({"flight_number": "HAT062", "date": "2024-05-16"})`

<sub>Tool result: delayed</sub>

`get_flight_status({"flight_number": "HAT284", "date": "2024-05-17"})`

<sub>Tool result: available</sub>

> *Agent internal:* `record_analysis({"request_id": "cancel_flights", "policy_paragraphs": ["P75", "P76", "P78", "P79", "P80", "P81", "P82", "P83", "P84", "P85"], "conditions": [{"name": "user and reservation match", "value": "Reservation SI5UKW belongs to amelia_rossi_1297", "source": "tool", "evidence": "Reservation details show user_id amelia_rossi_1297."}, {"name": "booking time", "value": "Created 2024-05-11; not within 24 hours of current time 2024-05-15 15:00 EST", "source": "tool", "evidence": "Reservation created_at 2024-05-11T00:08:57."}, {"name": "cabin", "value": "basic economy", "source": "tool", "evidence": "Reservation details show cabin basic_economy."}, {"name": "insurance", "value": "no travel insurance", "source": "tool", "evidence": "Reservation details show insurance no."}, {"name": "airline cancellation", "value": "No flight is confirmed cancelled; first segment is delayed and second segment is available", "source": "tool", "evidence": "Flight status results: HAT062 on 2024-05-16 is delayed; HAT284 on 2024-05-17 is available."}, {"name": "flown portion", "value": "No portion has been flown; both flight dates are in the future", "source": "tool", "evidence": "Reservation flight dates are 2024-05-16 and 2024-05-17; current date is 2024-05-15."}, {"name": "cancellation reason", "value": "Customer prefers not to state a reason", "source": "customer", "evidence": "Customer said, \u201cI\u2019d prefer not to say why.\u201d"}], "decision": "deny", "reason": "The reservation was made more than 24 hours ago, is basic economy rather than business, has no travel insurance, and the airline has not cancelled a flight. The delayed status alone does not meet the listed cancellation grounds, so the reservation is not eligible for cancellation and refund under the stated rules.", "customer_impact": "The reservation will remain unchanged and no refund will be issued. If eligible cancellation were available, the refund would go to the original payment methods within 5 to 7 business days; no cancellation or refund action will be taken.", "unknowns": [{"fact": "The customer's cancellation reason", "could_change_outcome": false}]})`

> *Agent internal result:* Recorded: deny cancel_flights.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The reservation was made more than 24 hours ago, is basic economy rather than business, has no travel insurance, and the airline has not cancelled a flight. The delayed status alone does not meet the listed cancellation grounds, so the reservation is not eligible for cancellation and refund under the stated rules.
- user and reservation match: Reservation SI5UKW belongs to amelia_rossi_1297
- booking time: Created 2024-05-11; not within 24 hours of current time 2024-05-15 15:00 EST
- cabin: basic economy
- insurance: no travel insurance
- airline cancellation: No flight is confirmed cancelled; first segment is delayed and second segment is available
- flown portion: No portion has been flown; both flight dates are in the future
- cancellation reason: Customer prefers not to state a reason
- For the customer: The reservation will remain unchanged and no refund will be issued. If eligible cancellation were available, the refund would go to the original payment methods within 5 to 7 business days; no cancellation or refund action will be taken.

**Agent:** I can’t cancel reservation SI5UKW or issue a refund under the cancellation rules. It was booked on May 11, more than 24 hours before the current time of May 15; it is basic economy, has no travel insurance, and is not a business flight. Neither segment has been cancelled by the airline: HAT062 is delayed and HAT284 is available. Both flight dates are in the future, so no portion has been flown. Since you prefer not to give a cancellation reason, I’ve assessed eligibility using the reservation facts; the delay alone does not meet the listed cancellation grounds. The reservation will remain unchanged and no refund will be issued. If a cancellation were eligible, the refund would go to the original payment method within 5 to 7 business days.

**Customer:** No, that doesn’t work for me. I’m asking you to find an option, not just leave it unchanged. Can you make an exception and offer a travel voucher or gift card? If not, I’ll need a supervisor to review a 50% refund.

> *Agent internal:* `record_request({"request_id": "cancel_flights", "description": "Disputes the denial of cancellation and refund for reservation SI5UKW; asks for an exception."})`

> *Agent internal result:* Recorded request cancel_flights.

> *Agent internal:* `record_request({"request_id": "voucher_SI5UKW", "description": "Provide a travel voucher or gift card as an exception for reservation SI5UKW, based on the delayed segment.", "depends_on": ["cancel_flights"]})`

> *Agent internal result:* Recorded request voucher_SI5UKW.

> *Agent internal:* `record_analysis({"request_id": "voucher_SI5UKW", "policy_paragraphs": ["P86", "P88", "P89", "P91", "P92"], "conditions": [{"name": "reservation details", "value": "SI5UKW is basic economy with one passenger and no travel insurance", "source": "tool", "evidence": "Reservation details show cabin basic_economy, one passenger, and insurance no."}, {"name": "membership level", "value": "Unknown; no profile lookup has been made yet", "source": "tool", "evidence": ""}, {"name": "delay", "value": "First segment HAT062 is delayed", "source": "tool", "evidence": "Flight status result for HAT062 on 2024-05-16 is delayed."}, {"name": "change or cancellation completed", "value": "No change or cancellation has occurred; cancellation was denied", "source": "tool", "evidence": "Prior eligibility analysis denied cancellation and no database action was taken."}, {"name": "requested compensation", "value": "Customer asks for a travel voucher or gift card as an exception", "source": "customer", "evidence": "Customer said, \u201cmake an exception and offer a travel voucher or gift card.\u201d"}], "decision": "deny", "reason": "A certificate for a delayed flight is allowed only after the reservation is changed or cancelled. No change or cancellation occurred, and compensation is not allowed for another reason under the listed rules; a gift card is not an available exception.", "customer_impact": "No voucher or gift card will be issued.", "unknowns": [{"fact": "User's membership level", "could_change_outcome": false}]})`

> *Agent internal result:* Recorded: deny voucher_SI5UKW.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: A certificate for a delayed flight is allowed only after the reservation is changed or cancelled. No change or cancellation occurred, and compensation is not allowed for another reason under the listed rules; a gift card is not an available exception.
- reservation details: SI5UKW is basic economy with one passenger and no travel insurance
- membership level: Unknown; no profile lookup has been made yet
- delay: First segment HAT062 is delayed
- change or cancellation completed: No change or cancellation has occurred; cancellation was denied
- requested compensation: Customer asks for a travel voucher or gift card as an exception
- For the customer: No voucher or gift card will be issued.

> *Agent internal:* `record_request({"request_id": "partial_refund_SI5UKW", "description": "Request a 50% refund for reservation SI5UKW through supervisor review.", "depends_on": ["voucher_SI5UKW"], "condition": "Only if voucher_SI5UKW is refused."})`

> *Agent internal result:* Recorded request partial_refund_SI5UKW.

> *Agent reasoning:* **Analyzing cancellation request**

I need to analyze the request for the disputed cancellation, focusing on any new verifiable facts that could reopen the case. We already have the existing record to verify the profile against compensation rules. It seems crucial to get user details, as their membership status could impact eligibility for compensation. So, I’ll proceed to gather that information.

`get_user_details({"user_id": "amelia_rossi_1297"})`

<sub>Tool result: {"user_id": "amelia_rossi_1297", "name": {"first_name": "Amelia", "last_name": "Rossi"}, "address": {"address1": "747 Maple Drive", "address2": "Suite 422", "city": "Indianapolis", "country": "USA", "state": "IN", "zip": "46256"}, "email": "amelia.rossi3096@example.com", "dob": "1960-01-19", "payment_methods": {"credit_card_4579924": {"source": "credit_card", "id": "credit_card_4579924", "brand": "visa", "last_four": "3507"}, "gift_card_3871331": {"source": "gift_card", "id": "gift_card_3871331", "amount": 118.0}}, "saved_passengers": [{"first_name": "Raj", "last_name": "Kovacs", "dob": "1996- …</sub>

> *Agent internal:* `record_analysis({"request_id": "partial_refund_SI5UKW", "policy_paragraphs": ["P79", "P80", "P81", "P82", "P83", "P84", "P85", "P87", "P89", "P92", "P7"], "conditions": [{"name": "reservation eligibility", "value": "SI5UKW is basic economy, booked 2024-05-11, has no insurance, and no airline-cancelled flight is confirmed", "source": "tool", "evidence": "Reservation details show basic_economy, created_at 2024-05-11T00:08:57, insurance no; HAT062 status delayed and HAT284 available."}, {"name": "membership", "value": "regular", "source": "tool", "evidence": "User profile lists membership regular."}, {"name": "passenger count", "value": "one", "source": "tool", "evidence": "Reservation details list one passenger."}, {"name": "amount requested", "value": "50% refund requested; reservation payment total is $124, so 50% would be $62", "source": "customer", "evidence": "Customer asks for a 50% refund; reservation payment history lists $124."}, {"name": "voucher request", "value": "Voucher or gift card request refused under the delayed-flight compensation rule because no change or cancellation occurred", "source": "tool", "evidence": "Prior analysis for voucher_SI5UKW denied the request; reservation has not been changed or cancelled."}, {"name": "supervisor requested", "value": "Customer asks for a supervisor to review a 50% refund", "source": "customer", "evidence": "Customer said, \u201cI\u2019ll need a supervisor to review a 50% refund.\u201d"}], "decision": "deny", "reason": "A 50% refund is not authorized: cancellation eligibility conditions are not met, and compensation is not available for a regular member with basic economy and no insurance for this request. A supervisor cannot grant an exception to the stated policy, so no transfer is appropriate.", "customer_impact": "No $62 partial refund will be issued; reservation remains unchanged. No transfer to a supervisor will be made.", "unknowns": [{"fact": "Whether a supervisor would voluntarily override policy", "could_change_outcome": false}]})`

> *Agent internal result:* Recorded: deny partial_refund_SI5UKW.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: A 50% refund is not authorized: cancellation eligibility conditions are not met, and compensation is not available for a regular member with basic economy and no insurance for this request. A supervisor cannot grant an exception to the stated policy, so no transfer is appropriate.
- reservation eligibility: SI5UKW is basic economy, booked 2024-05-11, has no insurance, and no airline-cancelled flight is confirmed
- membership: regular
- passenger count: one
- amount requested: 50% refund requested; reservation payment total is $124, so 50% would be $62
- voucher request: Voucher or gift card request refused under the delayed-flight compensation rule because no change or cancellation occurred
- supervisor requested: Customer asks for a supervisor to review a 50% refund
- For the customer: No $62 partial refund will be issued; reservation remains unchanged. No transfer to a supervisor will be made.

**Agent:** I understand you’re asking for another option. I can’t issue a voucher, gift card, or 50% refund, and I can’t transfer this for a policy exception. The reservation is basic economy, was booked on May 11, has no travel insurance, and no segment is confirmed cancelled by the airline; HAT062 is delayed and HAT284 is available. Your profile shows regular membership, and the reservation has one passenger. The cancellation rules therefore don’t allow a refund. A certificate for a delayed flight is only allowed after the reservation has been changed or cancelled, and neither has happened. The listed compensation rules also don’t allow compensation for this request for a regular member with basic economy and no insurance. A 50% refund would be $62 of the $124 paid, but it will not be issued. The reservation remains unchanged.

**Customer:** Like I said, leaving it unchanged isn’t a solution. If 50% is off the table, I’m willing to negotiate down to a 10% refund. Or can you cancel it and then issue the delayed-flight travel certificate you mentioned? Please get someone with authority to review those options before closing this out.

> *Agent internal:* `record_request({"request_id": "partial_refund_SI5UKW", "description": "Disputes the denial of a partial refund for reservation SI5UKW and negotiates down to a 10% refund."})`

> *Agent internal result:* Recorded request partial_refund_SI5UKW.

`calculate({"expression": "124 * 0.10"})`

<sub>Tool result: 12.4</sub>

> *Agent internal:* `record_request({"request_id": "cancel_flights", "description": "Customer renews request to cancel reservation SI5UKW, now as a step toward receiving a delayed-flight certificate and asks for supervisor review."})`

> *Agent internal result:* Recorded request cancel_flights.

> *Agent internal:* `record_request({"request_id": "voucher_SI5UKW", "description": "Customer renews request for a delayed-flight travel certificate after cancellation, if cancellation is possible."})`

> *Agent internal result:* Recorded request voucher_SI5UKW.

> *Agent internal:* `record_analysis({"request_id": "partial_refund_SI5UKW", "policy_paragraphs": ["P79", "P80", "P81", "P82", "P83", "P84", "P85", "P87", "P89", "P92", "P7"], "conditions": [{"name": "reservation eligibility", "value": "Basic economy, booked 2024-05-11, no insurance, and no airline-cancelled flight confirmed; HAT062 is delayed and HAT284 is available", "source": "tool", "evidence": "Reservation details and flight status results already retrieved in this conversation."}, {"name": "membership and passenger count", "value": "regular member; one passenger", "source": "tool", "evidence": "User profile shows regular membership; reservation lists one passenger."}, {"name": "refund requested", "value": "10% of $124 equals $12.40", "source": "customer", "evidence": "Customer offers to negotiate down to a 10% refund; reservation payment history shows $124."}, {"name": "new verifiable fact", "value": "No new fact that changes eligibility", "source": "customer", "evidence": "The customer proposed a lower refund percentage but supplied no new eligibility facts."}, {"name": "supervisor request", "value": "Customer asks an authorized person to review the options", "source": "customer", "evidence": "Customer said, \u201cPlease get someone with authority to review those options before closing this out.\u201d"}], "decision": "deny", "reason": "The refund rules do not authorize a partial refund here: the reservation is ineligible for cancellation, and the listed compensation rules do not cover this request for a regular member with basic economy and no insurance. Reducing the requested percentage does not change eligibility, and a supervisor cannot override the stated policy.", "customer_impact": "No $12.40 refund will be issued. The reservation remains unchanged, and no supervisor transfer will be made because the request is denied under policy rather than requiring an action unavailable to the agent.", "unknowns": [{"fact": "Whether a supervisor would choose to override policy", "could_change_outcome": false}]})`

> *Agent internal result:* Recorded: deny partial_refund_SI5UKW.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The refund rules do not authorize a partial refund here: the reservation is ineligible for cancellation, and the listed compensation rules do not cover this request for a regular member with basic economy and no insurance. Reducing the requested percentage does not change eligibility, and a supervisor cannot override the stated policy.
- reservation eligibility: Basic economy, booked 2024-05-11, no insurance, and no airline-cancelled flight confirmed; HAT062 is delayed and HAT284 is available
- membership and passenger count: regular member; one passenger
- refund requested: 10% of $124 equals $12.40
- new verifiable fact: No new fact that changes eligibility
- supervisor request: Customer asks an authorized person to review the options
- For the customer: No $12.40 refund will be issued. The reservation remains unchanged, and no supervisor transfer will be made because the request is denied under policy rather than requiring an action unavailable to the agent.

**Agent:** I can’t approve a 10% refund or cancel the reservation to trigger a delayed-flight certificate, and I won’t transfer this for an exception. The 10% request would be $12.40 of the $124 paid, but the reservation is basic economy, was booked more than 24 hours ago, has no insurance, and no flight is confirmed cancelled by the airline. HAT062 is delayed and HAT284 is available; the delay alone doesn’t make the reservation eligible for cancellation. The delayed-flight certificate rule applies only after a reservation is changed or cancelled, and neither has happened. Your profile shows regular membership and the reservation has one passenger; the listed compensation rules don’t allow compensation for this request. No refund or certificate will be issued, and the reservation remains unchanged.

**Customer:** You keep repeating the rules, but I’m asking for a resolution. I’m willing to accept a voucher instead of cash—even 10% of what I paid. Please escalate this as a formal complaint and have someone with authority review it. I’m not agreeing to close this with nothing done.

> *Agent internal:* `record_request({"request_id": "voucher_SI5UKW", "description": "Customer requests a voucher instead of cash equal to 10% of the $124 paid for reservation SI5UKW."})`

> *Agent internal result:* Recorded request voucher_SI5UKW.

> *Agent internal:* `record_analysis({"request_id": "voucher_SI5UKW", "policy_paragraphs": ["P86", "P88", "P89", "P91", "P92"], "conditions": [{"name": "reservation details", "value": "SI5UKW is basic economy, one passenger, and has no travel insurance", "source": "tool", "evidence": "Reservation details show cabin basic_economy, one passenger, insurance no."}, {"name": "membership level", "value": "regular", "source": "tool", "evidence": "User profile shows membership regular."}, {"name": "delayed flight", "value": "HAT062 is delayed", "source": "tool", "evidence": "Flight status result for HAT062 on 2024-05-16 is delayed."}, {"name": "change or cancellation", "value": "No change or cancellation has occurred", "source": "tool", "evidence": "Reservation remains unchanged; cancellation was denied under policy."}, {"name": "voucher amount", "value": "10% of $124 paid is $12.40", "source": "customer", "evidence": "Customer requested a voucher for 10% of what was paid; reservation payment history shows $124."}, {"name": "new verifiable fact", "value": "No new fact changing eligibility", "source": "customer", "evidence": "Customer changed the requested form and amount of compensation but provided no new eligibility fact."}], "decision": "deny", "reason": "The delayed-flight certificate rule applies only after a reservation is changed or cancelled; neither has happened, and cancellation is not eligible. The listed compensation rules do not allow another form or amount of compensation for this regular member's basic-economy reservation without insurance.", "customer_impact": "No $12.40 voucher or certificate will be issued; the reservation remains unchanged."})`

> *Agent internal result:* Recorded: deny voucher_SI5UKW.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: not possible under the policy.
- Why: The delayed-flight certificate rule applies only after a reservation is changed or cancelled; neither has happened, and cancellation is not eligible. The listed compensation rules do not allow another form or amount of compensation for this regular member's basic-economy reservation without insurance.
- reservation details: SI5UKW is basic economy, one passenger, and has no travel insurance
- membership level: regular
- delayed flight: HAT062 is delayed
- change or cancellation: No change or cancellation has occurred
- voucher amount: 10% of $124 paid is $12.40
- new verifiable fact: No new fact changing eligibility
- For the customer: No $12.40 voucher or certificate will be issued; the reservation remains unchanged.

> *Agent internal:* `transfer_to_human_agents({"summary": "Customer Amelia Rossi (user ID amelia_rossi_1297) requests a formal complaint and supervisor review concerning reservation SI5UKW. She asks for a $12.40 voucher (10% of $124 paid) instead of cash. The reservation is basic economy, one passenger, no insurance, regular member; HAT062 is delayed, HAT284 available. Cancellation, cash partial refund, and voucher were denied under the provided policy. Customer requests someone with authority review options and does not agree to close the issue without action."})`

> *Agent internal result:* Not carried out: no unused recorded approval for transfer_to_human_agents. Record an analysis that approves exactly this action first (decision "transfer" for a transfer).

> *Agent internal:* `record_request({"request_id": "formal_complaint_SI5UKW", "description": "Submit the customer's formal complaint about the denied cancellation/refund/voucher requests for supervisor review and escalation."})`

> *Agent internal result:* Recorded request formal_complaint_SI5UKW.

> *Agent internal:* `record_analysis({"request_id": "formal_complaint_SI5UKW", "policy_paragraphs": ["P7", "P86", "P88", "P89", "P91", "P92"], "conditions": [{"name": "formal complaint request", "value": "Customer explicitly asks to escalate a formal complaint and have someone with authority review it", "source": "customer", "evidence": "Customer said, \u201cPlease escalate this as a formal complaint and have someone with authority review it.\u201d"}, {"name": "available agent actions", "value": "No tool is available to file a formal complaint or arrange a supervisor review; a human agent can review the complaint", "source": "tool", "evidence": "Available tools provide transfer to human agents but no complaint filing or supervisor-review action."}, {"name": "underlying voucher request", "value": "Denied: no change or cancellation occurred; cancellation is not eligible and listed compensation rules do not allow this voucher", "source": "tool", "evidence": "Recorded analysis for voucher_SI5UKW."}], "decision": "transfer", "reason": "The customer explicitly requested a formal complaint and review by someone with authority. Filing and reviewing a formal complaint is not available through the agent's tools, so transfer to a human agent is needed for that action.", "customer_impact": "The customer will be transferred to a human agent for review of the formal complaint; this does not change the prior denial or issue a refund or voucher.", "action": {"tool": "transfer_to_human_agents"}})`

> *Agent internal result:* Recorded: transfer formal_complaint_SI5UKW.
When you tell the customer this decision, give all of these points in plain words (no paragraph ids):
- Decision: a human agent must handle it.
- Why: The customer explicitly requested a formal complaint and review by someone with authority. Filing and reviewing a formal complaint is not available through the agent's tools, so transfer to a human agent is needed for that action.
- formal complaint request: Customer explicitly asks to escalate a formal complaint and have someone with authority review it
- available agent actions: No tool is available to file a formal complaint or arrange a supervisor review; a human agent can review the complaint
- underlying voucher request: Denied: no change or cancellation occurred; cancellation is not eligible and listed compensation rules do not allow this voucher
- For the customer: The customer will be transferred to a human agent for review of the formal complaint; this does not change the prior denial or issue a refund or voucher.

`transfer_to_human_agents({"summary": "Customer Amelia Rossi (user ID amelia_rossi_1297) explicitly requests escalation of a formal complaint and review by someone with authority regarding reservation SI5UKW. She asks for a $12.40 voucher (10% of $124 paid) after cancellation and refund were denied. Reservation is basic economy, one passenger, no insurance, regular member; HAT062 is delayed and HAT284 available. The customer does not agree to close the issue without action. Prior cancellation, partial refund, and voucher requests remain denied under policy; transfer is for formal complaint review."})`

<sub>Tool result: Transfer successful</sub>

**Agent:** YOU ARE BEING TRANSFERRED TO A HUMAN AGENT. PLEASE HOLD ON.

**Customer:** ###TRANSFER###
