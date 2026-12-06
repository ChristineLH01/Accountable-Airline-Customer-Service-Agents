"""Agent B (self_check_agent): records, the gate, recording and costs.

The LLM is scripted: each test lists the replies it gives, created at call time.
"""

import pytest

from tau2.agent import self_check_agent as b
from tau2.data_model.message import (
    AssistantMessage,
    ToolCall,
    ToolMessage,
    UserMessage,
)
from tau2.runner.build import build_agent, build_environment

ANALYSIS_APPROVE = {
    "request_id": "cancel_59XX6W",
    "policy_paragraphs": ["P40"],
    "conditions": [
        {
            "name": "insured",
            "value": "yes",
            "source": "tool",
            "evidence": "insurance yes",
        }
    ],
    "decision": "approve",
    "reason": "Insured, and the reason is health.",
    "action": {"tool": "cancel_reservation", "reservation_id": "59XX6W"},
}
REQUEST = {"request_id": "cancel_59XX6W", "description": "Cancel 59XX6W"}


def _call(name, arguments, i=[0]):
    i[0] += 1
    return ToolCall(id=f"call{i[0]}", name=name, arguments=arguments)


def _calls(*calls):
    return lambda: AssistantMessage(
        role="assistant", tool_calls=list(calls), cost=0.01, generation_time_seconds=1.0
    )


def _text(text):
    return lambda: AssistantMessage(
        role="assistant", content=text, cost=0.01, generation_time_seconds=1.0
    )


class Script:
    def __init__(self, replies):
        self.replies = list(replies)
        self.seen_tools = []

    def __call__(self, model, messages, tools=None, **kwargs):
        self.seen_tools.append(None if tools is None else [t.name for t in tools])
        return self.replies.pop(0)()


@pytest.fixture
def agent():
    env = build_environment("airline")
    return build_agent("self_check_agent", env, llm="test/model", llm_args={})


def _turn(agent, monkeypatch, replies, state=None, message=None):
    script = Script(replies)
    monkeypatch.setattr(b, "generate", script)
    state = state or agent.get_init_state()
    message = message or UserMessage(role="user", content="Please cancel 59XX6W.")
    reply, state = agent.generate_next_message(message, state)
    return reply, state, script


def test_policy_paragraphs_are_numbered_without_changing_the_text():
    numbered = b.numbered_policy("# Title\n\nFirst.\n- item\n\n## Part\nSecond.")
    assert numbered == "# Title\n\n[P1] First.\n[P2] - item\n\n## Part\n[P3] Second."
    assert (
        b.POLICY_ID.sub("", numbered) == "# Title\n\nFirst.\n- item\n\n## Part\nSecond."
    )


def test_records_then_an_approved_action(agent, monkeypatch):
    cancel = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    reply, state, script = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", ANALYSIS_APPROVE)),
            _calls(cancel),
        ],
    )
    assert reply.tool_calls == [cancel]
    assert len(reply.internal_steps) == 4  # two record calls and their results
    assert reply.cost == pytest.approx(0.03)
    assert reply.generation_time_seconds == pytest.approx(3.0)
    assert "record_analysis" in script.seen_tools[0]
    assert state.requests["cancel_59XX6W"].description == "Cancel 59XX6W"
    assert state.pending == {cancel.id: 0}
    # The successful result uses the approval; a second cancel is refused.
    result = ToolMessage(id=cancel.id, role="tool", content="ok", requestor="assistant")
    again = _call("cancel_reservation", {"reservation_id": "59xx6w"})
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [_calls(again), _text("It is cancelled.")],
        state=state,
        message=result,
    )
    assert state.approvals[0].used
    assert reply.content == "It is cancelled."
    [refused_call, refusal] = reply.internal_steps
    assert refused_call.tool_calls == [again]
    assert refusal.error and "Not carried out" in refusal.content


def test_an_action_without_an_approval_is_refused(agent, monkeypatch):
    cancel = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    reply, state, _ = _turn(
        agent, monkeypatch, [_calls(cancel), _text("I need to check first.")]
    )
    assert reply.content == "I need to check first."
    assert reply.internal_steps[1].error
    assert not state.pending


def test_an_approval_covers_only_its_reservation(agent, monkeypatch):
    other = _call("cancel_reservation", {"reservation_id": "XEHM4B"})
    reply, _, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", ANALYSIS_APPROVE)),
            _calls(other),
            _text("Done."),
        ],
    )
    assert reply.content == "Done."
    assert any(
        isinstance(s, ToolMessage) and "Not carried out" in (s.content or "")
        for s in reply.internal_steps
    )


def test_a_failed_action_keeps_its_approval(agent, monkeypatch):
    cancel = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    _, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", ANALYSIS_APPROVE)),
            _calls(cancel),
        ],
    )
    failed = ToolMessage(
        id=cancel.id, role="tool", content="Error", requestor="assistant", error=True
    )
    retry = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    reply, state, _ = _turn(
        agent, monkeypatch, [_calls(retry)], state=state, message=failed
    )
    assert reply.tool_calls == [retry]
    assert not state.approvals[0].used


def test_reads_are_never_gated(agent, monkeypatch):
    read = _call("get_reservation_details", {"reservation_id": "59XX6W"})
    reply, _, _ = _turn(agent, monkeypatch, [_calls(read)])
    assert reply.tool_calls == [read] and reply.internal_steps is None


def test_a_transfer_needs_a_transfer_decision(agent, monkeypatch):
    transfer = _call("transfer_to_human_agents", {"summary": "x"})
    analysis = {
        **ANALYSIS_APPROVE,
        "decision": "transfer",
        "action": None,
        "reason": "The customer asks for a human.",
    }
    reply, _, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(transfer),
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", analysis)),
            _calls(transfer),
        ],
    )
    assert reply.tool_calls == [transfer]
    assert reply.internal_steps[1].error  # the first attempt was refused


@pytest.mark.parametrize(
    "change, message",
    [
        ({"request_id": "unknown"}, "record_request first"),
        ({"policy_paragraphs": ["P999"]}, "no policy paragraphs"),
        ({"action": None}, "must name the action"),
        ({"action": {"tool": "get_user_details"}}, "needs no approval"),
        ({"action": {"tool": "cancel_reservation"}}, "must name the reservation_id"),
        ({"decision": "maybe"}, "Not recorded"),
    ],
)
def test_invalid_analyses_are_not_recorded(agent, monkeypatch, change, message):
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", {**ANALYSIS_APPROVE, **change})),
            _text("Let me check."),
        ],
    )
    result = reply.internal_steps[3]
    assert result.error and message in result.content
    assert not state.analyses and not state.approvals


def test_the_last_call_of_a_turn_offers_no_tools(agent, monkeypatch):
    replies = [_calls(_call("record_request", REQUEST))] * (b.MAX_CALLS_PER_TURN - 1)
    reply, _, script = _turn(
        agent, monkeypatch, replies + [_text("Here is my answer.")]
    )
    assert reply.content == "Here is my answer."
    assert script.seen_tools[-1] is None and script.seen_tools[0] is not None


def test_the_ledger_is_shown_on_every_call(agent, monkeypatch):
    seen = []

    def generate(model, messages, tools=None, **kwargs):
        seen.append(messages[-1].content)
        if len(seen) == 1:
            return _calls(_call("record_request", REQUEST))()
        return _text("Noted.")()

    monkeypatch.setattr(b, "generate", generate)
    agent.generate_next_message(
        UserMessage(role="user", content="hi"), agent.get_init_state()
    )
    assert "no requests recorded" in seen[0]
    assert "cancel_59XX6W: Cancel 59XX6W -> NO DECISION YET" in seen[1]


def test_internal_steps_survive_saving(agent, monkeypatch):
    reply, _, _ = _turn(
        agent,
        monkeypatch,
        [_calls(_call("record_request", REQUEST)), _text("Noted.")],
    )
    again = AssistantMessage.model_validate(reply.model_dump(mode="json"))
    assert [type(s).__name__ for s in again.internal_steps] == [
        "AssistantMessage",
        "ToolMessage",
    ]


def test_a_new_analysis_replaces_earlier_unused_approvals(agent, monkeypatch):
    deny = {
        **ANALYSIS_APPROVE,
        "decision": "deny",
        "action": None,
        "reason": "No.",
        "reopened_because": "The reservation shows no insurance after all.",
    }
    cancel = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", ANALYSIS_APPROVE)),
            _calls(_call("record_analysis", deny)),
            _calls(cancel),
            _text("It cannot be cancelled."),
        ],
    )
    assert state.approvals[0].superseded
    assert reply.content == "It cannot be cancelled."  # the cancel was refused


def test_a_question_is_answered_without_an_action(agent, monkeypatch):
    answer = {**ANALYSIS_APPROVE, "decision": "answer", "action": None}
    _, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", answer)),
            _text("You have three free bags."),
        ],
    )
    assert state.analyses[0].decision == "answer" and not state.approvals


def _results(reply):
    return [s.content for s in reply.internal_steps if isinstance(s, ToolMessage)]


def test_the_analysis_returns_the_points_of_the_explanation(agent, monkeypatch):
    deny = {
        **ANALYSIS_APPROVE,
        "decision": "deny",
        "action": None,
        "reason": "Basic economy, booked two weeks ago, no insurance.",
        "conditions": [
            {"name": "cabin", "value": "basic economy", "source": "tool"},
            {"name": "booked", "value": "May 1", "source": "tool"},
        ],
        "customer_impact": "No refund; the $296 stays paid.",
    }
    reply, _, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", deny)),
            _text("It cannot be cancelled."),
        ],
    )
    result = _results(reply)[1]
    assert "Decision: not possible under the policy." in result
    assert "- cabin: basic economy" in result and "- booked: May 1" in result
    assert "For the customer: No refund; the $296 stays paid." in result
    assert "no paragraph ids" in result


def test_a_message_citing_paragraph_ids_is_not_sent(agent, monkeypatch):
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _text("Under P97 it cannot be refunded."),
            _text("Basic economy is not refundable."),
        ],
    )
    assert reply.content == "Basic economy is not refundable."
    draft, note = reply.internal_steps
    assert draft.content.startswith("Under P97") and "P97" in note.content
    again = AssistantMessage.model_validate(reply.model_dump(mode="json"))
    assert type(again.internal_steps[1]).__name__ == "SystemMessage"


def test_a_transfer_waits_for_the_other_requests(agent, monkeypatch):
    other = {"request_id": "baggage_59XX6W", "description": "Add a bag"}
    transfer_analysis = {
        **ANALYSIS_APPROVE,
        "decision": "transfer",
        "action": None,
        "reason": "Only a human can do this.",
    }
    transfer = _call("transfer_to_human_agents", {"summary": "x"})
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_request", other)),
            _calls(_call("record_analysis", transfer_analysis)),
            _calls(transfer),
            _text("Let me first look at your bag."),
        ],
    )
    assert reply.content == "Let me first look at your bag."
    assert "transfer last" in _results(reply)[-1]
    assert "baggage_59XX6W (no final decision)" in _results(reply)[-1]
    # Once the other request has a final decision, the transfer goes through.
    withdrawn = {
        **ANALYSIS_APPROVE,
        "request_id": "baggage_59XX6W",
        "decision": "withdrawn",
        "action": None,
        "reason": "The customer no longer wants it.",
    }
    transfer2 = _call("transfer_to_human_agents", {"summary": "x"})
    reply, _, _ = _turn(
        agent,
        monkeypatch,
        [_calls(_call("record_analysis", withdrawn)), _calls(transfer2)],
        state=state,
    )
    assert reply.tool_calls == [transfer2]


def test_one_request_may_approve_actions_on_several_reservations(agent, monkeypatch):
    request = {"request_id": "downgrade_all", "description": "Downgrade both"}
    approve = lambda rid: {  # noqa: E731
        **ANALYSIS_APPROVE,
        "request_id": "downgrade_all",
        "action": {"tool": "cancel_reservation", "reservation_id": rid},
    }
    first = _call("cancel_reservation", {"reservation_id": "AAA111"})
    second = _call("cancel_reservation", {"reservation_id": "BBB222"})
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", request)),
            _calls(_call("record_analysis", approve("AAA111"))),
            _calls(_call("record_analysis", approve("BBB222"))),
            _calls(first, second),
        ],
    )
    assert reply.tool_calls == [first, second]
    assert not any(a.superseded for a in state.approvals)


def test_reversing_a_decision_needs_a_new_fact(agent, monkeypatch):
    deny = {**ANALYSIS_APPROVE, "decision": "deny", "action": None, "reason": "No."}
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", deny)),
            _calls(_call("record_analysis", ANALYSIS_APPROVE)),
            _text("It still cannot be cancelled."),
        ],
    )
    assert "reverses your earlier decision" in _results(reply)[2]
    assert [a.decision for a in state.analyses] == ["deny"]


def test_routine_reopened_because_is_cleared(agent, monkeypatch):
    routine = {**ANALYSIS_APPROVE, "reopened_because": "The customer said yes."}
    reply, state, _ = _turn(
        agent,
        monkeypatch,
        [
            _calls(_call("record_request", REQUEST)),
            _calls(_call("record_analysis", routine)),
            _text("Shall I cancel it?"),
        ],
    )
    assert state.analyses[0].reopened_because == ""
    assert "reopened_because was cleared" in _results(reply)[1]


def test_the_last_call_never_sends_a_tool_call(agent, monkeypatch):
    cancel = _call("cancel_reservation", {"reservation_id": "59XX6W"})
    replies = [_calls(_call("record_request", REQUEST))] * (b.MAX_CALLS_PER_TURN - 1)
    reply, state, _ = _turn(agent, monkeypatch, replies + [_calls(cancel)])
    assert reply.tool_calls is None and reply.content == b.FALLBACK_REPLY
    assert not state.pending
    reply.model_dump_json()  # serialisable: no step refers to itself


def test_text_written_with_a_private_call_is_kept_on_the_record(agent, monkeypatch):
    def with_text():
        return AssistantMessage(
            role="assistant",
            content="Recording your request.",
            tool_calls=[_call("record_request", REQUEST)],
        )

    reply, _, _ = _turn(agent, monkeypatch, [with_text, _text("Noted.")])
    assert reply.internal_steps[0].content == "Recording your request."


def test_the_ledger_shows_open_requests_and_actions_done(agent, monkeypatch):
    need = {
        **ANALYSIS_APPROVE,
        "decision": "need_info",
        "action": None,
        "reason": "Need the flight status.",
    }
    seen = []

    def generate(model, messages, tools=None, **kwargs):
        seen.append(messages[-1].content)
        if len(seen) == 1:
            return _calls(_call("record_request", REQUEST))()
        if len(seen) == 2:
            return _calls(_call("record_analysis", need))()
        return _text("Checking.")()

    monkeypatch.setattr(b, "generate", generate)
    agent.generate_next_message(
        UserMessage(role="user", content="hi"), agent.get_init_state()
    )
    assert "OPEN (need_info): Need the flight status." in seen[2]
    assert "Look it up with your tools first" in seen[2]
