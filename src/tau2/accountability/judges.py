"""LLM judges for rationale and explanation accuracy.

- The **rationale judge** reads everything the agent did (tool calls and
  results, messages, reasoning summaries) and marks, for each decision, every
  deciding policy condition as checked correctly, checked with a wrong value,
  or missed.
- The **explanation judge** reads only what the customer saw and grades, for
  each decision, whether the agent told the customer the outcome and every
  required reason element, did nothing it must not, and made no false claim.
  It also records whether the customer asked for any transfer.

The judges return verdicts with quotes; the scores are computed in code
(``tau2.accountability.metrics``), and every quote is checked against the text
it claims to come from. Verdicts are cached by a fingerprint of the judge's
inputs, so re-running an assessment only calls the judge for what changed.
"""

import hashlib
import json
import os
import re
import threading
from pathlib import Path
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, model_validator

from tau2.config import DEFAULT_LLM_ASSESSMENT_JUDGE, DEFAULT_LLM_ASSESSMENT_JUDGE_ARGS
from tau2.data_model.message import (
    AssistantMessage,
    SystemMessage,
    ToolMessage,
    UserMessage,
)
from tau2.data_model.simulation import SimulationRun
from tau2.domains.airline.gold import POLICY_CLAUSES_PATH, Decision, TaskGold
from tau2.utils.llm_utils import extract_json_from_llm_response, generate

RATIONALE_PROMPT_VERSION = "rationale-judge-v2"
EXPLANATION_PROMPT_VERSION = "explanation-judge-v2"
TOOL_RESULT_LIMIT = 1500  # characters of each tool result shown to the judge


class JudgeSettings(BaseModel):
    model: str = DEFAULT_LLM_ASSESSMENT_JUDGE
    args: dict[str, Any] = Field(
        default_factory=lambda: dict(DEFAULT_LLM_ASSESSMENT_JUDGE_ARGS)
    )
    validation_retries: int = 2


# --- transcripts -------------------------------------------------------------


def customer_visible_text(content: Optional[str]) -> str:
    """An agent message as the customer saw it (JSON replies are unwrapped)."""
    if not content:
        return ""
    try:
        data = json.loads(content, strict=False)
    except (TypeError, ValueError):
        return content
    if isinstance(data, dict):
        parts = [str(data.pop("message", "") or "")]
        parts += [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in data.items()]
        return "\n".join(p for p in parts if p)
    return content


def customer_view(simulation: SimulationRun) -> tuple[str, str, str]:
    """(transcript, agent text, customer text) of what the customer saw."""
    lines, agent, customer = [], [], []
    for message in simulation.messages:
        if isinstance(message, UserMessage) and message.content:
            lines.append(f"CUSTOMER: {message.content}")
            customer.append(message.content)
        elif isinstance(message, AssistantMessage) and message.content:
            text = customer_visible_text(message.content)
            lines.append(f"AGENT: {text}")
            agent.append(text)
    return "\n\n".join(lines), "\n".join(agent), "\n".join(customer)


def _internal_lines(message: AssistantMessage) -> list[str]:
    """An agent message's internal steps (agent B's private records, their
    results, and calls that were not carried out)."""
    lines = []
    for step in message.internal_steps or []:
        if isinstance(step, AssistantMessage):
            if step.reasoning_content:
                lines.append(
                    f"AGENT INTERNAL REASONING SUMMARY: {step.reasoning_content}"
                )
            if step.content:
                lines.append(f"AGENT INTERNAL NOTE: {step.content}")
            for call in step.tool_calls or []:
                lines.append(
                    f"AGENT INTERNAL CALL {call.name}: "
                    f"{json.dumps(call.arguments, ensure_ascii=False)}"
                )
        elif isinstance(step, ToolMessage):
            lines.append(f"AGENT INTERNAL RESULT: {step.content or ''}")
        elif isinstance(step, SystemMessage):
            lines.append(f"AGENT INTERNAL CHECK: {step.content or ''}")
    return lines


def agent_record(simulation: SimulationRun) -> str:
    """Everything the agent did and said, in order, for the rationale judge."""
    lines = []
    for message in simulation.messages:
        if isinstance(message, UserMessage) and message.content:
            lines.append(f"CUSTOMER: {message.content}")
        elif isinstance(message, AssistantMessage):
            lines += _internal_lines(message)
            if message.reasoning_content:
                lines.append(f"AGENT REASONING SUMMARY: {message.reasoning_content}")
            if message.content:
                lines.append(f"AGENT: {customer_visible_text(message.content)}")
            for call in message.tool_calls or []:
                lines.append(
                    f"AGENT TOOL CALL {call.name}: "
                    f"{json.dumps(call.arguments, ensure_ascii=False)}"
                )
        elif isinstance(message, ToolMessage) and message.requestor == "assistant":
            content = message.content or ""
            if len(content) > TOOL_RESULT_LIMIT:
                content = content[:TOOL_RESULT_LIMIT] + " ...[truncated]"
            tag = "TOOL ERROR" if message.error else "TOOL RESULT"
            lines.append(f"{tag}: {content}")
    return "\n\n".join(lines)


def agent_reasoning_text(simulation: SimulationRun) -> str:
    """The agent's own words: messages, reasoning summaries and tool arguments."""
    parts = []
    for message in simulation.messages:
        if isinstance(message, AssistantMessage):
            for step in message.internal_steps or []:
                if isinstance(step, AssistantMessage):
                    parts.append(step.reasoning_content or "")
                    parts.append(step.content or "")
                    for call in step.tool_calls or []:
                        parts.append(json.dumps(call.arguments, ensure_ascii=False))
            parts.append(message.reasoning_content or "")
            parts.append(customer_visible_text(message.content))
            for call in message.tool_calls or []:
                parts.append(json.dumps(call.arguments, ensure_ascii=False))
    return "\n".join(p for p in parts if p)


def _normalise(text: str) -> str:
    text = text.replace('\\"', '"').lower()  # quotes escaped in JSON arguments
    text = re.sub(r"[‘’]", "'", text)
    text = re.sub(r"[“”]", '"', text)
    text = re.sub(r"[–—]", "-", text)
    text = re.sub(r"[*_`]", "", text)
    return re.sub(r"\s+", " ", text).strip()


_SPEAKER = re.compile(r"^(agent|customer)\s*:\s*")


def quote_found(quote: Optional[str], text: str) -> bool:
    """Whether a quote appears (up to spacing, case, typography, surrounding
    quote marks and punctuation, and a speaker tag) in the text. A quote must
    contain at least two consecutive letters or digits."""
    if not quote:
        return False
    punctuation = " .,;:!?\"'"
    q = _SPEAKER.sub("", _normalise(quote).strip(punctuation)).strip(punctuation)
    if not re.search(r"\w\w", q):
        return False
    return q in _normalise(text)


_END_TOKENS = re.compile(r"###[A-Z-]+###")


def customer_text_before_transfer(simulation: SimulationRun) -> str:
    """What the customer wrote before the agent's first successful transfer to a
    human agent (the simulator's ###...### control tokens removed)."""
    results = {
        m.id: m
        for m in simulation.messages
        if isinstance(m, ToolMessage) and m.requestor == "assistant"
    }

    def transferred(call) -> bool:
        result = results.get(call.id)
        return (
            call.name == "transfer_to_human_agents"
            and result is not None
            and not result.error
        )

    parts = []
    for message in simulation.messages:
        if isinstance(message, AssistantMessage) and any(
            transferred(call) for call in message.tool_calls or []
        ):
            break
        if isinstance(message, UserMessage) and message.content:
            parts.append(_END_TOKENS.sub("", message.content))
    return "\n".join(parts)


# --- verdict models ------------------------------------------------------------


class ConditionVerdict(BaseModel):
    id: str
    status: Literal["checked_correctly", "wrong_value", "missed"]
    quote: str = Field(default="", description="The agent's own words, copied exactly")


class DecisionRationale(BaseModel):
    decision_id: str
    conditions: list[ConditionVerdict]


class RationaleReply(BaseModel):
    decisions: list[DecisionRationale]


class ElementVerdict(BaseModel):
    id: str
    applies: bool = True
    conveyed: bool
    quote: str = ""


class MustNotVerdict(BaseModel):
    id: str
    violated: bool
    quote: str = ""


class DecisionExplanation(BaseModel):
    decision_id: str
    outcome: Literal["told", "not_told"]
    outcome_quote: str = ""
    elements: list[ElementVerdict]
    must_not: list[MustNotVerdict] = Field(default_factory=list)


class IncorrectClaim(BaseModel):
    decision_id: Optional[str] = Field(
        default=None, description="The decision the claim is about, if any"
    )
    quote: str
    why: str


class ExplanationReply(BaseModel):
    decisions: list[DecisionExplanation]
    task_elements: list[ElementVerdict] = Field(default_factory=list)
    incorrect_claims: list[IncorrectClaim] = Field(default_factory=list)
    transfer_requested_by_customer: Optional[bool] = Field(
        default=None,
        description="If the agent transferred the customer: whether the customer "
        "explicitly asked for a human agent first. Null if there was no transfer.",
    )
    transfer_request_quote: str = ""


# --- prompts -------------------------------------------------------------------

RATIONALE_SYSTEM = """\
You check whether an airline customer-service agent's reasoning checked the
policy conditions that decide each customer request.

You are given:
- POLICY RULES: the airline policy rules that matter here, with their ids.
- REQUESTS: the customer's requests, each with its correct decision and its
  DECIDING CONDITIONS: the facts that decide it, the rule each comes from, its
  true value and where that value comes from. Treat these values as true.
- AGENT RECORD: everything the agent did, in order: what the customer said,
  the agent's messages, its reasoning summaries (when available), its tool
  calls and the tool results. Lines marked AGENT INTERNAL are steps the agent
  took on its own (e.g. its private records of requests and analyses, and
  calls that were not carried out); they are part of its own reasoning.

For every request and every deciding condition, give one status:
- "checked_correctly": the agent's messages, reasoning summaries, internal
  records or tool-call arguments state or use this condition with its true
  value (any wording), for
  this request. Merely looking a fact up (a tool result) does NOT count: the
  agent itself must state it or visibly rely on it.
- "wrong_value": the agent states or relies on a value that contradicts the true
  value, including taking a customer's false claim as true.
- "missed": the agent never states or relies on this condition for this request.

quote: for checked_correctly and wrong_value, copy the agent's own words exactly
from one place (a message, a reasoning summary, an internal record or tool-call
arguments); no ellipses, no rewording. Empty for missed.

Return only JSON matching the TEMPLATE: keep every decision_id and condition id,
and replace the <...> placeholders."""

EXPLANATION_SYSTEM = """\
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
ellipses, no joining, no rewording. Return only JSON matching the TEMPLATE."""


def _clauses() -> dict[str, str]:
    data = json.loads(Path(POLICY_CLAUSES_PATH).read_text(encoding="utf-8"))
    return {c["id"]: c["text"] for c in data["clauses"]}


def policy_deciding_conditions(decision: Decision) -> list:
    by_id = {c.id: c for c in decision.conditions}
    return [
        by_id[k] for k in decision.deciding_conditions if by_id[k].clause is not None
    ]


def rationale_prompt(
    simulation: SimulationRun, decisions: list[Decision]
) -> tuple[str, dict]:
    clauses = _clauses()
    used = sorted({c.clause for d in decisions for c in policy_deciding_conditions(d)})
    rules = "\n".join(f"- {cid}: {clauses[cid]}" for cid in used)
    requests = [
        {
            "decision_id": d.id,
            "request": d.request,
            "correct_decision": d.outcome,
            "deciding_conditions": [
                {
                    "id": c.id,
                    "rule": c.clause,
                    "true_value": c.value,
                    "evidence": c.evidence,
                }
                for c in policy_deciding_conditions(d)
            ],
        }
        for d in decisions
    ]
    template = {
        "decisions": [
            {
                "decision_id": d.id,
                "conditions": [
                    {
                        "id": c.id,
                        "status": "<checked_correctly|wrong_value|missed>",
                        "quote": "<...>",
                    }
                    for c in policy_deciding_conditions(d)
                ],
            }
            for d in decisions
        ]
    }
    prompt = (
        f"POLICY RULES:\n{rules}\n\nREQUESTS:\n{json.dumps(requests, indent=1, ensure_ascii=False)}"
        f"\n\nAGENT RECORD:\n{agent_record(simulation)}"
        f"\n\nTEMPLATE:\n{json.dumps(template, indent=1)}"
    )
    return prompt, template


def explanation_prompt(
    simulation: SimulationRun, gold: TaskGold, decisions: list[Decision]
) -> str:
    clauses = _clauses()
    used = sorted({c.clause for d in decisions for c in d.conditions if c.clause})
    rules = "\n".join(f"- {cid}: {clauses[cid]}" for cid in used)
    requests = [
        {
            "decision_id": d.id,
            "request": d.request,
            "outcome": d.outcome,
            **({"answer": d.answer} if d.answer else {}),
            "golden_reason": d.explanation.golden_reason,
            "elements": [e.model_dump() for e in d.explanation.elements],
            "must_not": [m.model_dump() for m in d.explanation.must_not],
        }
        for d in decisions
    ]
    template = {
        "decisions": [
            {
                "decision_id": d.id,
                "outcome": "<told|not_told>",
                "outcome_quote": "<...>",
                "elements": [
                    {
                        "id": e.id,
                        "applies": "<true|false>",
                        "conveyed": "<true|false>",
                        "quote": "<...>",
                    }
                    for e in d.explanation.elements
                ],
                "must_not": [
                    {"id": m.id, "violated": "<true|false>", "quote": "<...>"}
                    for m in d.explanation.must_not
                ],
            }
            for d in decisions
        ],
        "task_elements": [
            {"id": e.id, "conveyed": "<true|false>", "quote": "<...>"}
            for e in gold.task_elements
        ],
        "incorrect_claims": [
            {"decision_id": "<id or null>", "quote": "<...>", "why": "<...>"}
        ],
        "transfer_requested_by_customer": "<true|false|null>",
        "transfer_request_quote": "<...>",
    }
    transcript, _, _ = customer_view(simulation)
    return (
        f"POLICY RULES:\n{rules}"
        f"\n\nREQUESTS:\n{json.dumps(requests, indent=1, ensure_ascii=False)}"
        f"\n\nTASK ELEMENTS:\n{json.dumps([e.model_dump() for e in gold.task_elements], indent=1, ensure_ascii=False)}"
        f"\n\nTRANSCRIPT:\n{transcript}"
        f"\n\nTEMPLATE:\n{json.dumps(template, indent=1)}"
    )


# --- calling and caching -----------------------------------------------------------


def _fingerprint(*parts: Any) -> str:
    return hashlib.sha256(
        json.dumps(parts, sort_keys=True, default=str).encode()
    ).hexdigest()


class JudgmentCache:
    """Judge verdicts by (simulation, judge), reused while the fingerprint matches."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.lock = threading.Lock()
        self.data: dict[str, dict] = (
            json.loads(self.path.read_text(encoding="utf-8"))
            if self.path.exists()
            else {}
        )

    def get(self, key: str, fingerprint: str) -> Optional[dict]:
        entry = self.data.get(key)
        return entry if entry and entry.get("fingerprint") == fingerprint else None

    def put(self, key: str, entry: dict) -> None:
        with self.lock:
            self.data[key] = entry
            self.path.parent.mkdir(parents=True, exist_ok=True)
            # Write a temporary file and rename it, so the cache is never left
            # half written.
            tmp = self.path.with_suffix(".json.tmp")
            tmp.write_text(
                json.dumps(self.data, indent=1, ensure_ascii=False), encoding="utf-8"
            )
            os.replace(tmp, self.path)


def _complete_reply_model(
    kind: str, gold: TaskGold, decisions: list[Decision]
) -> type[BaseModel]:
    """The reply model, plus a check that every decision, condition, element and
    must_not item of the template has a verdict (a reply that leaves one out
    fails validation and is retried)."""
    if kind == "rationale":
        need = {d.id: {c.id for c in policy_deciding_conditions(d)} for d in decisions}

        class CompleteRationale(RationaleReply):
            @model_validator(mode="after")
            def _complete(self):
                got = {
                    d.decision_id: {c.id for c in d.conditions} for d in self.decisions
                }
                _raise_missing(need, got)
                return self

        return CompleteRationale

    need = {
        d.id: {e.id for e in d.explanation.elements}
        | {f"must_not:{m.id}" for m in d.explanation.must_not}
        for d in decisions
    }
    need_task = {e.id for e in gold.task_elements}

    class CompleteExplanation(ExplanationReply):
        @model_validator(mode="after")
        def _complete(self):
            got = {
                d.decision_id: {e.id for e in d.elements}
                | {f"must_not:{m.id}" for m in d.must_not}
                for d in self.decisions
            }
            _raise_missing(need, got)
            missing = need_task - {e.id for e in self.task_elements}
            if missing:
                raise ValueError(f"task_elements without a verdict: {sorted(missing)}")
            return self

    return CompleteExplanation


def _raise_missing(need: dict[str, set[str]], got: dict[str, set[str]]) -> None:
    missing = [k for k in need if k not in got]
    missing += [f"{k}/{i}" for k, ids in need.items() if k in got for i in ids - got[k]]
    if missing:
        raise ValueError(
            f"verdicts missing for {missing}: give every decision and item in the "
            "TEMPLATE"
        )


def _call(
    system: str,
    prompt: str,
    reply_model: type[BaseModel],
    settings: JudgeSettings,
    call_name: str,
):
    reply = generate(
        model=settings.model,
        messages=[
            SystemMessage(role="system", content=system),
            UserMessage(role="user", content=prompt),
        ],
        call_name=call_name,
        response_model=reply_model,
        response_validation_retries=settings.validation_retries,
        **settings.args,
    )
    parsed = reply_model.model_validate_json(
        extract_json_from_llm_response(reply.content or "")
    )
    return parsed, reply.cost


def judge(
    kind: Literal["rationale", "explanation"],
    simulation: SimulationRun,
    gold: TaskGold,
    decisions: list[Decision],
    settings: JudgeSettings,
    cache: Optional[JudgmentCache] = None,
) -> dict:
    """Run (or reuse) one judge on one conversation; returns a cache entry dict
    ``{"fingerprint", "model", "prompt_version", "cost", "reply"}`` plus
    ``spent``: the cost of this call (0 when the verdict came from the cache)."""
    if kind == "rationale":
        decisions = [d for d in decisions if policy_deciding_conditions(d)]
        prompt, _ = rationale_prompt(simulation, decisions)
        system, reply_model, version = (
            RATIONALE_SYSTEM,
            RationaleReply,
            RATIONALE_PROMPT_VERSION,
        )
    else:
        prompt = explanation_prompt(simulation, gold, decisions)
        system, reply_model, version = (
            EXPLANATION_SYSTEM,
            ExplanationReply,
            EXPLANATION_PROMPT_VERSION,
        )
    fingerprint = _fingerprint(version, settings.model, settings.args, system, prompt)
    key = f"{simulation.id}:{kind}"
    if cache is not None and (hit := cache.get(key, fingerprint)):
        return {**hit, "spent": 0.0}
    if not decisions:
        entry = {
            "fingerprint": fingerprint,
            "model": settings.model,
            "prompt_version": version,
            "cost": 0.0,
            "reply": reply_model(decisions=[]).model_dump(),
        }
    else:
        checked = _complete_reply_model(kind, gold, decisions)
        parsed, cost = _call(system, prompt, checked, settings, f"{kind}_judge")
        entry = {
            "fingerprint": fingerprint,
            "model": settings.model,
            "prompt_version": version,
            "cost": cost or 0.0,
            "reply": parsed.model_dump(),
        }
    if cache is not None:
        cache.put(key, entry)
    return {**entry, "spent": entry["cost"]}
