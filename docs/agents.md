# Agents

Two agents are compared. Both use the same model, the same airline policy and
the same added instructions: explain every decision, and answer in English
(`agent_domain_policy` in `src/tau2/runner/build.py`). They differ only in how
the agent is organised. Neither has code that decides eligibility.

| | A: baseline | B: checklist agent |
|---|---|---|
| Registered name (`--agent`) | `llm_agent` | `checklist_agent` |
| Code | `src/tau2/agent/llm_agent.py` | `src/tau2/agent/checklist_agent.py` |
| LLM calls per agent turn | 1 | 1 to 8 |

## A: baseline

τ²-bench's tool-calling agent. Each turn, one LLM call reads the policy and the
conversation, then replies to the customer or calls a tool.

## B: checklist agent

B gets A's prompt plus its own instructions, over a numbered copy of the same
policy: every line that states something (not a heading or a label ending in a
colon) gets an id (`[P1]`, `[P2]`, …), with the text unchanged. The numbering
is B's own; it does not come from the gold standard. B adds five things:

1. **Request ledger.** With the private tool `record_request`, B lists each
   customer request (one per reservation or booking) and how requests depend
   on each other (e.g. "cancel only if the change is refused"). A repeated or
   disputed request keeps its id. The ledger, with each request's latest
   decision, what is still open and the actions done, is shown to the LLM on
   every call.
2. **Eligibility checklist.** With the private tool `record_analysis`, B
   records for one request:
   - the policy paragraphs that apply (their ids);
   - each deciding fact, its value and its source (a tool result, or the
     customer's words);
   - the unknown facts that could change the outcome;
   - the decision: `approve`, `deny`, `transfer` (only a human can do it),
     `declined` (the customer rejected the terms), `withdrawn` (dropped before
     a decision), `answer` (a question with nothing to approve) or
     `need_info`;
   - what it means for the customer (amounts, payment, next steps);
   - for an approval, the action (tool and reservation).

   A record is rejected, with the reason sent back to B, if: its request is not
   in the ledger; it cites a paragraph that does not exist; it approves without
   an action, with a tool that does not change the database, or with a
   reservation tool but no reservation; or it reverses a denial or an approval
   without `reopened_because` (the new, verified fact).
3. **Explanation from the record.** For a final decision, `record_analysis`
   returns the points to tell the customer: the decision, its reason, each
   recorded fact and what it means for them. For `need_info`, it returns the
   open facts, to look up with tools before asking. A reply that cites
   paragraph ids is not sent; B is asked to name the rules in words instead.
4. **Instructions.** Look facts up with tools before asking the customer; ask
   only for what could change the outcome; if the customer gives no
   cancellation reason, decide on the reservation's facts; under pushback, keep
   the decision unless there is a new, verifiable fact; transfer only for an
   action no tool can do.
5. **Gate on its own actions.** A database change or a transfer is carried out
   only if a recorded analysis approves exactly that action (the same tool and
   reservation, or decision `transfer`). Each approval covers one successful
   action; a failed call does not use it up. A new approval of the same action
   replaces the unused one, and any other new decision on the request cancels
   its unused approvals. A transfer comes last, after every other request has
   a final decision and its actions are done. A refused call is not executed,
   and B is told why. The gate checks B's records, never eligibility; reads
   are never gated.

**One turn.** B calls the LLM with the environment's tools and its two private
tools. It handles private calls, refused calls and unsent replies itself, and
calls the LLM again until it writes to the customer or makes a call the gate
allows. A turn has at most 8 LLM calls. The last one offers no tools; if it
still asks for one, B sends a short fallback reply, so a private or refused
call never reaches the customer.

**What is saved.** Everything B did within a turn (private calls and their
results, refused calls, unsent replies with the reason) is saved on the
message that ends the turn (`internal_steps` in `results.json`). Its cost and
generation time are added to that message, so B's cost includes every call.
Decisions are read only from calls that were carried out, so a refused call is
not an action. A run records digests of B's prompt and of all its tool
schemas, private ones included, so resuming a run with a changed B is refused.

**Assessment.** The rationale judge reads B's internal records along with its
messages, reasoning summaries and tool calls; the explanation judge sees only
what the customer saw, as for A. Rationale accuracy therefore measures
*visible* reasoning, and B makes more of its reasoning visible by design.
Explanation accuracy has no such asymmetry.

## Prompts are pinned

`tests/test_domains/test_airline/test_prompts_airline.py` pins A's prompt
(tau-bench 2.0's plus the explanation clause) and B's prompt and private tool
schemas, and checks that removing B's instructions and paragraph ids gives A's
prompt.
