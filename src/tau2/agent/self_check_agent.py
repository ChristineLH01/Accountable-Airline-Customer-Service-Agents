"""Agent B: the structured self-check agent.

B uses the same model, policy and instructions as the baseline agent (A,
``LLMAgent``) and adds structure around the LLM's own decisions:

1. **Request ledger.** A private tool, ``record_request``, lists the customer's
   requests and their dependencies; the ledger is shown to the LLM on every
   call, with each request's latest decision and what is still open.
2. **Eligibility checklist.** A private tool, ``record_analysis``, records for
   one request the policy paragraphs that apply (cited from a numbered copy of
   the policy that only B sees), each deciding fact with its value and source,
   the unknown facts that could change the outcome, the decision, what it means
   for the customer, and the action it approves.
3. **Explanation from the record.** ``record_analysis`` returns the points of
   the explanation, built from what B recorded, for B to tell the customer. A
   customer message that cites paragraph ids is not sent; B rewrites it.
4. **Decide before asking**, **hold decisions under pushback** (reversing a
   denial or an approval needs ``reopened_because``) and **transfer only for
   what a human can do**: instructions and record rules.
5. **Gate.** A tool call that changes the database, or a transfer, is carried
   out only if a recorded analysis approves exactly that action (same tool and
   reservation, or decision ``transfer``). Each approval covers one successful
   action. A transfer waits until every other request has a final decision and
   its approved actions are done. The gate checks records; it never judges
   eligibility.

No code decides or checks eligibility for the agent. Private tool calls are
handled inside the agent: each customer-facing turn may take several LLM
calls (at most ``MAX_CALLS_PER_TURN``). They, their results, refused calls
and unsent drafts are saved on the emitted message (``internal_steps``), and
their cost and generation time are added to it.
"""

import re
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError

from tau2.agent.base_agent import ValidAgentInputMessage, is_valid_agent_history_message
from tau2.agent.llm_agent import (
    AGENT_INSTRUCTION,
    SYSTEM_PROMPT,
    LLMAgent,
    LLMAgentState,
)
from tau2.data_model.message import (
    AssistantMessage,
    Message,
    MultiToolMessage,
    SystemMessage,
    ToolCall,
    ToolMessage,
)
from tau2.environment.tool import Tool
from tau2.environment.toolkit import MUTATES_STATE_ATTR
from tau2.utils.llm_utils import generate

MAX_CALLS_PER_TURN = 8
TRANSFER_TOOL = "transfer_to_human_agents"
FALLBACK_REPLY = "I'm sorry, I need a moment. Could you tell me again what you need?"

SELF_CHECK_INSTRUCTION = """
You also keep your own records with two private tools, record_request and record_analysis. The customer never sees them, and they do not change the booking database.

1. Request ledger. When the customer asks for something, call record_request for each separate request: one request per reservation or booking (for example "downgrade_JG7FMM"), with its dependencies (for example "cancel only if the change is refused"). A repeated or disputed request keeps its id. Every request must get a decision before the conversation ends.
2. Eligibility checklist. Before you tell the customer a decision, and before you take or refuse an action, call record_analysis for that request: the policy paragraphs that state the rules that apply (their ids, such as P12), each fact that decides it with its value and source (a tool result received in this conversation, or the customer's words), the unknown facts that could change the outcome, your decision, what it means for the customer (amounts charged or refunded, to which payment method, what happens next), and for an approval the action you will take.
3. Explain from your record. record_analysis returns the points of your explanation. When you tell the customer the decision, give all of them in plain words, including the amounts. Paragraph ids are for your records only: never write them to the customer; name the rule in words.
4. Find facts before asking. Look up every fact a tool can give (profile, reservation, flight status, flight prices, sums with calculate) before you decide or ask. Ask the customer only for what no tool can give and could change the outcome; if nothing could change it, decide and say so. If the customer does not give a cancellation reason, decide on the reservation's facts.
5. Hold your decisions. If the customer disputes a decision, check your record. Change it only if the customer gives a new fact you can verify; then record a new analysis for the same request with reopened_because. Otherwise restate the decision and its reasons.
6. Act only on your own approval. A tool call that changes the booking database, or a transfer to a human agent, is carried out only if you have recorded an analysis approving exactly that action: decision "approve" with that tool and reservation, or decision "transfer". Reads need no analysis. Each approval covers one successful action.
7. Transfer last. Transfer only when a human could take an action no tool offers, and name that action in the reason; a request the policy does not allow is denied, not transferred. A transfer is carried out only after every other request in your ledger has a final decision and its approved actions are done.
""".strip()

POLICY_ID = re.compile(r"^\[(P\d+)\] ", re.MULTILINE)
CITED_ID = re.compile(r"\bP\d{1,3}\b")


def numbered_policy(policy: str) -> str:
    """The policy with an id ([P1], [P2], ...) before every line that states
    something: not blank, not a heading, and not a label ending in a colon.
    The text itself is unchanged."""
    lines, n = [], 0
    for line in policy.split("\n"):
        text = line.strip()
        if text and not text.startswith("#") and not text.endswith(":"):
            n += 1
            line = f"[P{n}] {line}"
        lines.append(line)
    return "\n".join(lines)


# --- records ----------------------------------------------------------------------

FINAL_DECISIONS = ("approve", "deny", "transfer", "declined", "withdrawn", "answer")
REVERSALS = {("deny", "approve"), ("deny", "transfer"), ("approve", "deny")}
DECISION_WORDS = {
    "approve": "Decision: approved",
    "deny": "Decision: not possible under the policy",
    "transfer": "Decision: a human agent must handle it",
    "declined": "Decision: not going ahead, as the customer chose",
    "withdrawn": "Decision: dropped at the customer's request",
    "answer": "Answer",
}


class RequestRecord(BaseModel):
    request_id: str = Field(
        description='A short id you choose, one per reservation or booking, e.g. "cancel_ABC123".'
    )
    description: str = Field(description="What the customer needs decided.")
    depends_on: list[str] = Field(
        default_factory=list, description="Ids of requests this one depends on."
    )
    condition: str = Field(
        default="",
        description='When the request comes up, e.g. "only if change_ABC123 is '
        'refused". Empty if it always applies.',
    )


class ConditionRecord(BaseModel):
    name: str = Field(description="The fact, e.g. 'booked within 24 hours'.")
    value: str = Field(description="Its value for this request.")
    source: Literal["tool", "customer"] = Field(
        description="tool: a tool result received in this conversation; customer: "
        "the customer's words. Rules go in policy_paragraphs, not here."
    )
    evidence: str = Field(
        default="", description="The tool result or the customer's words it rests on."
    )


class UnknownRecord(BaseModel):
    fact: str = Field(description="A fact you do not know yet.")
    could_change_outcome: bool = Field(
        description="Whether learning it could change the decision."
    )


class PlannedAction(BaseModel):
    tool: str = Field(
        description="The tool you will call: one that changes the database, e.g. "
        "cancel_reservation. Reads need no approval."
    )
    reservation_id: Optional[str] = Field(
        default=None,
        description="The reservation it acts on (none for a new booking or a "
        "certificate).",
    )


Decision = Literal[
    "approve", "deny", "transfer", "declined", "withdrawn", "answer", "need_info"
]


class AnalysisRecord(BaseModel):
    request_id: str = Field(description="The request this analysis decides.")
    policy_paragraphs: list[str] = Field(
        description="Ids of the policy paragraphs that state the rules that "
        "apply, e.g. ['P12', 'P40']."
    )
    conditions: list[ConditionRecord] = Field(
        description="The facts that decide the request."
    )
    unknowns: list[UnknownRecord] = Field(
        default_factory=list,
        description="Facts you do not know that bear on the request.",
    )
    decision: Decision = Field(
        description="approve: you will carry it out; deny: you refuse it because "
        "the policy does not allow it; transfer: only a human agent can do it; "
        "declined: the customer rejected terms you offered; withdrawn: the "
        "customer dropped the request before you decided; answer: a question "
        "with nothing to approve or deny; need_info: you must first learn a fact "
        "that could change the outcome."
    )
    reason: str = Field(description="The decision's reason, in one or two sentences.")
    customer_impact: str = Field(
        default="",
        description="What the decision means for the customer: amounts charged or "
        "refunded, to which payment method, and what happens next.",
    )
    action: Optional[PlannedAction] = Field(
        default=None, description="For an approval: the action you will take."
    )
    reopened_because: str = Field(
        default="",
        description="Only when this reverses a denial or an approval you gave: the "
        "new, verified fact.",
    )


class Approval(BaseModel):
    """An approving analysis and whether its action has been carried out."""

    request_id: str
    tool: str
    reservation_id: Optional[str] = None
    used: bool = False
    superseded: bool = False
    """A later analysis of the same request replaced this one."""


class SelfCheckState(LLMAgentState):
    requests: dict[str, RequestRecord] = Field(default_factory=dict)
    analyses: list[AnalysisRecord] = Field(default_factory=list)
    approvals: list[Approval] = Field(default_factory=list)
    pending: dict[str, int] = Field(
        default_factory=dict,
        description="Gated tool call id -> the approval it uses, until its result "
        "comes back.",
    )


# --- private tools (their schemas; the agent handles the calls) --------------------


def record_request(
    request_id: str,
    description: str,
    depends_on: Optional[list[str]] = None,
    condition: str = "",
) -> str:
    """Add a customer request to your request ledger, or update it.

    Record every separate request as soon as the customer makes it, one per
    reservation or booking. A repeated or disputed request keeps its id. Private:
    the customer does not see it.

    Args:
        request_id: A short id you choose, e.g. "cancel_ABC123".
        description: What the customer needs decided.
        depends_on: Ids of requests this one depends on.
        condition: When it comes up, e.g. "only if change_ABC123 is refused".
    """
    return ""


def record_analysis(
    request_id: str,
    policy_paragraphs: list[str],
    conditions: list[ConditionRecord],
    decision: Decision,
    reason: str,
    customer_impact: str = "",
    unknowns: Optional[list[UnknownRecord]] = None,
    action: Optional[PlannedAction] = None,
    reopened_because: str = "",
) -> str:
    """Record your eligibility analysis and decision for one request.

    Call it before you tell the customer a decision and before you take or refuse
    an action. It returns the points of your explanation to the customer. An
    approval must name the action; a database change or transfer is carried out
    only with a matching approval. Private: the customer does not see it.

    Args:
        request_id: The request (from record_request) this analysis decides.
        policy_paragraphs: Ids of the policy paragraphs that state the rules that
            apply, e.g. ["P12"].
        conditions: The facts that decide the request: name, value, source
            ("tool" or "customer") and evidence.
        decision: approve, deny, transfer, declined, withdrawn, answer or
            need_info.
        reason: The decision's reason, in one or two sentences.
        customer_impact: What it means for the customer: amounts charged or
            refunded, to which payment method, what happens next.
        unknowns: Facts you do not know that bear on the request, and whether
            each could change the outcome.
        action: For an approval: the tool you will call and the reservation id.
        reopened_because: Only when this reverses a denial or an approval you
            gave: the new, verified fact.
    """
    return ""


PRIVATE_TOOLS = {"record_request": record_request, "record_analysis": record_analysis}


# --- the agent ------------------------------------------------------------------------


class SelfCheckAgent(LLMAgent[SelfCheckState]):
    """Agent B: the baseline agent plus a request ledger, a self-built
    eligibility checklist, explanations from that record and a gate on its own
    actions."""

    def __init__(self, tools: list[Tool], domain_policy: str, llm: str, llm_args=None):
        super().__init__(
            tools=tools, domain_policy=domain_policy, llm=llm, llm_args=llm_args
        )
        self.private_tools = [Tool(f) for f in PRIVATE_TOOLS.values()]
        self.policy_ids = set(POLICY_ID.findall(numbered_policy(domain_policy)))
        self.gated = {
            t.name
            for t in tools
            if getattr(getattr(t, "_func", None), MUTATES_STATE_ATTR, False)
        } | {TRANSFER_TOOL}
        self.reservation_tools = {
            t.name
            for t in tools
            if t.name in self.gated and "reservation_id" in t.params.model_fields
        }

    @property
    def system_prompt(self) -> str:
        return SYSTEM_PROMPT.format(
            agent_instruction=f"{AGENT_INSTRUCTION}\n\n{SELF_CHECK_INSTRUCTION}",
            domain_policy=numbered_policy(self.domain_policy),
        )

    def get_init_state(
        self, message_history: Optional[list[Message]] = None
    ) -> SelfCheckState:
        message_history = message_history or []
        assert all(is_valid_agent_history_message(m) for m in message_history), (
            "Message history must contain only AssistantMessage, UserMessage, or "
            "ToolMessage to Agent."
        )
        return SelfCheckState(
            system_messages=[SystemMessage(role="system", content=self.system_prompt)],
            messages=list(message_history),
        )

    # --- one customer-facing turn ------------------------------------------------

    def generate_next_message(
        self, message: ValidAgentInputMessage, state: SelfCheckState
    ) -> tuple[AssistantMessage, SelfCheckState]:
        incoming = (
            message.tool_messages
            if isinstance(message, MultiToolMessage)
            else [message]
        )
        for m in incoming:
            state.messages.append(m)
            if isinstance(m, ToolMessage) and m.id in state.pending:
                approval = state.approvals[state.pending.pop(m.id)]
                approval.used = approval.used or not m.error

        steps: list = []
        cost, has_cost, seconds, has_time = 0.0, False, 0.0, False
        sent: Optional[AssistantMessage] = None  # the message that ends the turn
        for call_number in range(MAX_CALLS_PER_TURN):
            last = call_number == MAX_CALLS_PER_TURN - 1
            reply = generate(
                model=self.llm,
                # The last call of a turn offers no tools, so the agent replies.
                tools=None if last else self.tools + self.private_tools,
                messages=state.system_messages
                + state.messages
                + [SystemMessage(role="system", content=self._ledger(state))],
                call_name="agent_response",
                **self.llm_args,
            )
            if reply.cost is not None:
                cost, has_cost = cost + reply.cost, True
            if reply.generation_time_seconds is not None:
                seconds, has_time = seconds + reply.generation_time_seconds, True

            calls = reply.tool_calls or []
            if last and calls:
                break  # no tools were offered: send its text, or the fallback
            private = [c for c in calls if c.name in PRIVATE_TOOLS]
            external = [c for c in calls if c.name not in PRIVATE_TOOLS]
            if private:
                part = reply.model_copy(update={"tool_calls": private})
                results = [self._handle_private(c, state) for c in private]
                state.messages += [part, *results]
                steps += [part, *results]
                if not external:
                    continue
                reply = AssistantMessage(role="assistant", tool_calls=external)
            elif not external and not last and CITED_ID.search(reply.content or ""):
                # A draft that cites private paragraph ids is not sent.
                note = SystemMessage(
                    role="system",
                    content="Not sent: the message cites paragraph ids "
                    f"({', '.join(sorted(set(CITED_ID.findall(reply.content))))}), "
                    "which the customer cannot see. Name each rule in words and "
                    "write the message again.",
                )
                state.messages += [reply, note]
                steps += [reply, note]
                continue
            refusals, uses = {}, {}
            reserved = set(state.pending.values())
            for c in external:
                index, refusal = self._gate(c, state, reserved)
                if refusal:
                    refusals[c.id] = refusal
                elif index is not None:
                    uses[c.id] = index
                    reserved.add(index)
            if refusals:
                results = [self._refusal(c, refusals) for c in external]
                state.messages += [reply, *results]
                steps += [reply, *results]
                continue
            state.pending.update(uses)
            sent = reply
            break

        if sent is None:
            # Never send a refused or private call: reply with text only.
            sent = AssistantMessage(
                role="assistant", content=reply.content or FALLBACK_REPLY
            )
        sent.cost = cost if has_cost else None
        sent.generation_time_seconds = seconds if has_time else None
        sent.internal_steps = steps or None
        state.messages.append(sent)
        return sent, state

    # --- private tools ------------------------------------------------------------

    def _handle_private(self, call: ToolCall, state: SelfCheckState) -> ToolMessage:
        try:
            if call.name == "record_request":
                record = RequestRecord.model_validate(_drop_none(call.arguments))
                state.requests[record.request_id] = record
                text = f"Recorded request {record.request_id}."
            else:
                text = self._record_analysis(call.arguments, state)
            error = False
        except (ValidationError, ValueError) as exc:
            text, error = f"Not recorded: {exc}", True
        return ToolMessage(
            id=call.id, role="tool", content=text, requestor="assistant", error=error
        )

    def _record_analysis(self, arguments: dict, state: SelfCheckState) -> str:
        record = AnalysisRecord.model_validate(_drop_none(arguments))
        if record.request_id not in state.requests:
            raise ValueError(
                f"no request {record.request_id!r} in the ledger; call "
                "record_request first"
            )
        unknown_ids = [p for p in record.policy_paragraphs if p not in self.policy_ids]
        if unknown_ids:
            raise ValueError(
                f"no policy paragraphs {unknown_ids}; cite ids such as P12 from the "
                "numbered policy"
            )
        if record.decision == "approve":
            if record.action is None:
                raise ValueError(
                    "an approval must name the action (tool and reservation)"
                )
            if record.action.tool not in self.gated:
                raise ValueError(
                    f"{record.action.tool!r} needs no approval: reads need no "
                    "analysis, and a question is recorded with decision 'answer'. "
                    f"Approvals are for: {sorted(self.gated - {TRANSFER_TOOL})}"
                )
            if (
                record.action.tool in self.reservation_tools
                and not record.action.reservation_id
            ):
                raise ValueError(
                    f"an approval of {record.action.tool} must name the reservation_id"
                )
        previous = self._latest(state, record.request_id)
        notes = []
        if previous is not None and (previous.decision, record.decision) in REVERSALS:
            if not record.reopened_because:
                raise ValueError(
                    f"this reverses your earlier decision ({previous.decision}) on "
                    f"{record.request_id}; give the new, verified fact in "
                    "reopened_because, or keep the earlier decision"
                )
        elif record.reopened_because:
            record.reopened_because = ""
            notes.append(
                "reopened_because was cleared: it is only for reversing a denial "
                "or an approval."
            )
        state.analyses.append(record)
        notes += self._supersede(state, record)
        if record.decision == "approve":
            state.approvals.append(
                Approval(
                    request_id=record.request_id,
                    tool=record.action.tool,
                    reservation_id=record.action.reservation_id,
                )
            )
        elif record.decision == "transfer":
            state.approvals.append(
                Approval(request_id=record.request_id, tool=TRANSFER_TOOL)
            )
        return "\n".join(
            [f"Recorded: {record.decision} {record.request_id}.", *notes]
            + self._explanation_points(record)
        )

    def _supersede(self, state: SelfCheckState, record: AnalysisRecord) -> list[str]:
        """The latest analysis of a request is its decision. A new approval
        replaces the request's unused approvals for the same action (and any
        transfer); any other decision replaces them all."""
        reserved = set(state.pending.values())
        voided = []
        for index, approval in enumerate(state.approvals):
            if (
                approval.request_id != record.request_id
                or approval.used
                or approval.superseded
                or index in reserved
            ):
                continue
            if record.decision == "approve" and approval.tool != TRANSFER_TOOL:
                same = approval.tool == record.action.tool and _fold(
                    approval.reservation_id
                ) == _fold(record.action.reservation_id)
                if not same:
                    continue
            approval.superseded = True
            voided.append(
                f"{approval.tool}"
                + (f" on {approval.reservation_id}" if approval.reservation_id else "")
            )
        if not voided:
            return []
        return [f"It replaces the earlier approval of {', '.join(voided)}."]

    def _explanation_points(self, record: AnalysisRecord) -> list[str]:
        """The points the customer must hear, built from the agent's own record."""
        if record.decision == "need_info":
            open_facts = [u.fact for u in record.unknowns if u.could_change_outcome]
            return [
                "Still open. Look up with your tools whatever they can give; ask "
                "the customer only for the rest"
                + (f": {'; '.join(open_facts)}." if open_facts else ".")
            ]
        points = [
            "When you tell the customer this decision, give all of these points in "
            "plain words (no paragraph ids):",
            f"- {DECISION_WORDS[record.decision]}.",
            f"- Why: {record.reason}",
        ]
        points += [f"- {c.name}: {c.value}" for c in record.conditions]
        if record.customer_impact:
            points.append(f"- For the customer: {record.customer_impact}")
        return points

    @staticmethod
    def _latest(state: SelfCheckState, request_id: str) -> Optional[AnalysisRecord]:
        for record in reversed(state.analyses):
            if record.request_id == request_id:
                return record
        return None

    # --- the gate -------------------------------------------------------------------

    def _gate(
        self, call: ToolCall, state: SelfCheckState, reserved: set[int]
    ) -> tuple[Optional[int], Optional[str]]:
        """(the approval the call uses, why it is refused). Approvals already
        used, replaced, or reserved by a call awaiting its result are skipped."""
        if call.name not in self.gated:
            return None, None
        target = _fold(call.arguments.get("reservation_id"))
        for index, approval in enumerate(state.approvals):
            if (
                approval.used
                or approval.superseded
                or index in reserved
                or approval.tool != call.name
            ):
                continue
            if target is not None and _fold(approval.reservation_id) != target:
                continue
            if call.name == TRANSFER_TOOL:
                unfinished = self._unfinished(state, approval.request_id)
                if unfinished:
                    return None, (
                        "Not carried out: transfer last. First give a final "
                        "decision to every other request and carry out the approved "
                        "actions, and tell the customer. Still open: "
                        + "; ".join(unfinished)
                        + ". If the customer no longer wants one, record it as "
                        "withdrawn."
                    )
            return index, None
        reservation = call.arguments.get("reservation_id")
        return None, (
            f"Not carried out: no unused recorded approval for {call.name}"
            + (f" on {reservation}" if reservation else "")
            + ". Record an analysis that approves exactly this action first "
            '(decision "transfer" for a transfer).'
        )

    def _unfinished(self, state: SelfCheckState, transfer_request: str) -> list[str]:
        """Other requests without a final decision, or with approved actions not
        yet carried out."""
        unfinished = []
        for request_id in state.requests:
            if request_id == transfer_request:
                continue
            latest = self._latest(state, request_id)
            if latest is None or latest.decision not in FINAL_DECISIONS:
                unfinished.append(f"{request_id} (no final decision)")
                continue
            for approval in state.approvals:
                if (
                    approval.request_id == request_id
                    and approval.tool != TRANSFER_TOOL
                    and not approval.used
                    and not approval.superseded
                ):
                    unfinished.append(
                        f"{request_id} (approved {approval.tool} not carried out)"
                    )
                    break
        return unfinished

    def _refusal(self, call: ToolCall, refusals: dict[str, str]) -> ToolMessage:
        text = refusals.get(
            call.id,
            "Not carried out, because another call in the same message was refused.",
        )
        return ToolMessage(
            id=call.id,
            role="tool",
            content=text,
            requestor="assistant",
            error=True,
        )

    # --- what the LLM sees of its records --------------------------------------------

    def _ledger(self, state: SelfCheckState) -> str:
        if not state.requests:
            return (
                "YOUR PRIVATE LEDGER: no requests recorded yet. Record each "
                "customer request with record_request."
            )
        lines = ["YOUR PRIVATE LEDGER (the customer does not see it):"]
        for request in state.requests.values():
            line = f"- {request.request_id}: {request.description}"
            if request.depends_on or request.condition:
                line += f" [depends on {', '.join(request.depends_on) or '-'}"
                line += f"; {request.condition}]" if request.condition else "]"
            analysis = self._latest(state, request.request_id)
            if analysis is None:
                line += " -> NO DECISION YET"
            elif analysis.decision == "need_info":
                line += (
                    f" -> OPEN (need_info): {analysis.reason} Look it up with your "
                    "tools first; ask the customer only for what tools cannot give."
                )
            else:
                line += f" -> {analysis.decision}: {analysis.reason}"
                done = sum(
                    1
                    for a in state.approvals
                    if a.request_id == request.request_id
                    and a.tool != TRANSFER_TOOL
                    and a.used
                )
                if done:
                    line += f" ({done} action(s) carried out)"
            lines.append(line)
        return "\n".join(lines)


def _fold(value: Optional[str]) -> Optional[str]:
    return value.strip().casefold() if isinstance(value, str) else None


def _drop_none(arguments: dict) -> dict:
    return {k: v for k, v in arguments.items() if v is not None}


def create_self_check_agent(tools, domain_policy, **kwargs):
    """Factory function for SelfCheckAgent (agent B).

    Args:
        tools: Environment tools the agent can call.
        domain_policy: Policy text the agent must follow.
        **kwargs: Supports llm (str) and llm_args (dict).
    """
    return SelfCheckAgent(
        tools=tools,
        domain_policy=domain_policy,
        llm=kwargs.get("llm"),
        llm_args=kwargs.get("llm_args"),
    )
