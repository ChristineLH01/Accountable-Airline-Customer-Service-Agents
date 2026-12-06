# Agents

Two agents are compared. Both use the same model, the same airline policy, and
the same instructions to explain every decision and to answer in English
(`agent_domain_policy` in `src/tau2/runner/build.py`). They differ only in how
the agent is organised. No code decides or checks eligibility for either.

| | A: baseline | B: structured self-check |
|---|---|---|
| Registered name (`--agent`) | `llm_agent` | `self_check_agent` |
| Code | `src/tau2/agent/llm_agent.py` | `src/tau2/agent/self_check_agent.py` |
| LLM calls per agent turn | 1 | 1 or more (at most 8) |

## A: baseline

τ²-bench's tool-calling agent: one LLM call per turn reads the policy and the
conversation, then replies to the customer or calls a tool.

## B: structured self-check

B's prompt is A's, plus B's instructions, over a numbered copy of the same
policy: every line that states something (not a blank line, a heading, or a
label ending in a colon) gets an id (`[P1]`, `[P2]`, …) and the text is
otherwise unchanged. The numbering is B's own; it does not come from the gold
standard.

1. **Request ledger.** A private tool, `record_request`, lists each customer
   request (one per reservation or booking) with its dependencies (e.g.
   "cancel only if the change is refused"). A repeated or disputed request
   keeps its id. The ledger, with each request's latest decision, open
   requests and the actions carried out, is shown to the LLM on every call.
2. **Eligibility checklist.** A private tool, `record_analysis`, records for
   one request:
   - the policy paragraphs that state the rules that apply (their ids)
   - each deciding fact, its value and its source (a tool result received in
     the conversation, or the customer's words)
   - the unknown facts that could change the outcome
   - the decision: `approve`, `deny` (the policy does not allow it),
     `transfer` (only a human can do it), `declined` (the customer rejected
     offered terms), `withdrawn` (dropped before a decision), `answer` (a
     question with nothing to approve or deny) or `need_info`
   - what it means for the customer (amounts, payment method, next steps)
   - for an approval, the action (tool and reservation)

   Not recorded, with the reason returned to B: an analysis for a request not
   in the ledger; paragraph ids that do not exist; an approval without an
   action, of a tool that does not change the database (such as a read), or
   of a reservation tool without the reservation; and a reversal of a denial
   or an approval without `reopened_because` (the new, verified fact).
   `reopened_because` given for anything else is cleared.
3. **Explanation from the record.** For a final decision, `record_analysis`
   returns the points to tell the customer, built from B's own record: the
   decision, its reason, each recorded fact and the customer impact. For
   `need_info`, it returns the open facts, to look up with tools before asking.
   A message to the customer that cites paragraph ids is not sent: B is told
   to name the rules in words and writes it again.
4. **Instructions.** Find facts with tools before asking the customer; ask
   only for what could change the outcome; decide on the reservation's facts if
   the customer gives no cancellation reason; restate a decision under
   pushback unless there is a new, verifiable fact; transfer only for an
   action no tool offers.
5. **Gate on its own actions.** A call to a tool that changes the database, or
   to `transfer_to_human_agents`, is carried out only if a recorded analysis
   approves exactly that action: the same tool and reservation, or decision
   `transfer`. Each approval covers one successful action (a call that fails
   keeps it); a new approval replaces the request's unused approval of the
   same action, and any other decision replaces them all. A transfer is
   carried out only after every other request has a final decision and its
   approved actions are done. A refused call is not executed; B is told why.
   The gate checks records; it never checks eligibility. Reads are never gated.

**One turn.** B calls the LLM with the environment's tools and its two private
tools. It handles private calls, refused calls and unsent drafts itself and
calls the LLM again; the turn ends when B writes to the customer or makes a
call the gate allows. A turn has at most 8 LLM calls; the last offers no
tools, and if it still returns a tool call, B sends a short text reply
instead, so a refused or private call is never sent.

**What is saved.** B's private calls, their results, refused calls and unsent
drafts (with the note why) are saved on the message that ends the turn
(`internal_steps` in `results.json`). Their cost and generation time are added
to that message, so the agent's cost and time include every call. Decisions
are read only from calls that were carried out, so a refused call is not an
action. A run records digests of B's prompt and of all its tool schemas,
including the private ones, so a resume with a changed B is refused.

**Assessment.** The rationale judge reads B's internal records along with its
messages, reasoning summaries and tool calls; the explanation judge sees only
what the customer saw, as for A. Rationale accuracy therefore measures
*observable* reasoning, and B records more of it by design; the explanation
metric has no such asymmetry.

## Prompts are pinned

`tests/test_domains/test_airline/test_prompts_airline.py` pins A's prompt
(tau-bench 2.0's plus the explanation clause) and B's prompt and private tool
schemas, and checks that removing B's instructions and paragraph ids gives A's
prompt.
