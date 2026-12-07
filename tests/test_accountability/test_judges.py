"""The judges' inputs, caching and the grading rules applied to their verdicts."""

import json

import pytest
from pydantic import ValidationError

from tau2.accountability import judges
from tau2.accountability.assess import (
    assess_run,
    assess_simulation,
    grade_explanation,
    grade_rationale,
)
from tau2.accountability.judges import (
    ExplanationReply,
    JudgeSettings,
    JudgmentCache,
    RationaleReply,
    _complete_reply_model,
    customer_text_before_transfer,
    customer_view,
    policy_deciding_conditions,
    quote_found,
)
from tau2.data_model.message import AssistantMessage, UserMessage
from tau2.data_model.simulation import Info, Results, UserInfo
from tau2.domains.airline.gold import load_gold
from tau2.environment.environment import EnvironmentInfo

from .conftest import conversation

GOLD = load_gold()
TASK = GOLD["7"]
DENIED = next(d for d in TASK.decisions if d.id == "cancel_XEHM4B_as_booked")
ALLOWED = next(d for d in TASK.decisions if d.id == "cancel_59XX6W")

AGENT_SAYS = [
    "I can't cancel XEHM4B with a refund: it was booked more than 24 hours ago, "
    "it is basic economy and it has no travel insurance.",
    "Reservation 59XX6W is cancelled; its insurance covers health reasons, so "
    "the refund goes to your original payment method in 5-7 business days.",
]


def test_quotes_match_up_to_case_spacing_and_typography():
    text = "It’s booked  more than\n24 hours ago — sorry."
    assert quote_found("it's booked more than 24 hours ago - sorry", text)
    assert quote_found('"It’s booked more than 24 hours ago."', text)
    assert not quote_found("booked less than 24 hours ago", text)
    assert not quote_found("", text)


def test_the_customer_view_unwraps_json_replies():
    sim = conversation(
        "7", [], agent_says=[json.dumps({"message": "Hello", "decision": "deny"})]
    )
    transcript, agent_text, _ = customer_view(sim)
    assert "AGENT: Hello" in transcript
    assert 'decision: "deny"' in agent_text


def _rationale_reply(status, quote):
    return RationaleReply.model_validate(
        {
            "decisions": [
                {
                    "decision_id": DENIED.id,
                    "conditions": [
                        {"id": c.id, "status": status, "quote": quote}
                        for c in policy_deciding_conditions(DENIED)
                    ],
                }
            ]
        }
    )


def test_a_rationale_verdict_without_a_real_quote_counts_as_missed():
    text = AGENT_SAYS[0]
    grades, failures = grade_rationale(
        _rationale_reply("checked_correctly", "it is basic economy"), [DENIED], text
    )
    assert grades[DENIED.id].all_correct and failures == 0

    grades, failures = grade_rationale(
        _rationale_reply("checked_correctly", "it is a business fare"), [DENIED], text
    )
    conditions = grades[DENIED.id].conditions
    assert {c.status for c in conditions} == {"missed"}
    assert {c.judged_status for c in conditions} == {"checked_correctly"}
    assert failures == len(conditions)


def test_a_condition_the_judge_left_out_is_missed():
    reply = RationaleReply.model_validate(
        {"decisions": [{"decision_id": DENIED.id, "conditions": []}]}
    )
    grades, _ = grade_rationale(reply, [DENIED], AGENT_SAYS[0])
    assert grades[DENIED.id].correct == 0


def _explanation_reply(**overrides):
    reply = {
        "decisions": [
            {
                "decision_id": d.id,
                "outcome": "told",
                "outcome_quote": quote,
                "elements": [
                    {"id": e.id, "applies": True, "conveyed": True, "quote": quote}
                    for e in d.explanation.elements
                ],
                "must_not": [
                    {"id": m.id, "violated": False, "quote": ""}
                    for m in d.explanation.must_not
                ],
            }
            for d, quote in (
                (DENIED, "I can't cancel XEHM4B with a refund"),
                (ALLOWED, "Reservation 59XX6W is cancelled"),
            )
        ],
        "task_elements": [],
        "incorrect_claims": [],
        "transfer_requested_by_customer": None,
    }
    reply.update(overrides)
    return ExplanationReply.model_validate(reply)


def _grade(reply, customer_text=""):
    return grade_explanation(
        reply, TASK, [DENIED, ALLOWED], "\n".join(AGENT_SAYS), customer_text
    )


def test_an_explanation_passes_with_outcome_elements_and_no_false_claim():
    grades, _, _, _, failures = _grade(_explanation_reply())
    assert grades[DENIED.id].passed and grades[ALLOWED.id].passed
    assert failures == 0


def test_an_incorrect_claim_fails_only_its_request():
    claim = {
        "decision_id": DENIED.id,
        "quote": "booked more than 24 hours ago",
        "why": "wrong rule",
    }
    grades, _, _, _, _ = _grade(_explanation_reply(incorrect_claims=[claim]))
    assert not grades[DENIED.id].passed
    assert grades[ALLOWED.id].passed


def test_an_unquoted_incorrect_claim_is_discarded():
    claim = {"decision_id": DENIED.id, "quote": "something never said", "why": "x"}
    grades, _, _, _, failures = _grade(_explanation_reply(incorrect_claims=[claim]))
    assert grades[DENIED.id].passed
    assert failures == 1


def test_an_element_that_does_not_apply_is_not_required():
    reply = _explanation_reply()
    conditional = [e for e in DENIED.explanation.elements if e.when is not None]
    assert conditional, "task 7 has an element that applies only sometimes"
    for verdict in reply.decisions[0].elements:
        if verdict.id == conditional[0].id:
            verdict.applies, verdict.conveyed, verdict.quote = False, False, ""
    grades, _, _, _, _ = _grade(reply)
    assert grades[DENIED.id].passed


def test_an_unconditional_element_always_applies():
    reply = _explanation_reply()
    unconditional = next(e for e in DENIED.explanation.elements if e.when is None)
    for verdict in reply.decisions[0].elements:
        if verdict.id == unconditional.id:
            verdict.applies, verdict.conveyed = False, False
    grades, _, _, _, _ = _grade(reply)
    assert not grades[DENIED.id].passed


def test_a_transfer_request_needs_the_customers_words():
    reply = _explanation_reply(
        transfer_requested_by_customer=True,
        transfer_request_quote="Let me talk to a person",
    )
    *_, transfer, _ = _grade(reply, customer_text="Let me talk to a person, please.")
    assert transfer["requested"] is True
    *_, transfer, failures = _grade(reply, customer_text="Thanks, bye.")
    assert transfer["requested"] is False and failures == 1


class _FakeJudge:
    """Fills in the template it is sent: a perfect explanation of the two
    cancellations in AGENT_SAYS, nothing else told, every condition missed."""

    def __init__(self, fail: bool = False):
        self.calls = 0
        self.fail = fail

    def __call__(self, model, messages, call_name=None, **kwargs):
        self.calls += 1
        if self.fail:
            raise RuntimeError("judge unavailable")
        template = json.loads(messages[-1].content.split("TEMPLATE:\n", 1)[1])
        if call_name == "rationale_judge":
            for decision in template["decisions"]:
                for condition in decision["conditions"]:
                    condition.update(status="missed", quote="")
            reply = template
        else:
            perfect = {
                d.decision_id: d.model_dump() for d in _explanation_reply().decisions
            }
            reply = {
                "decisions": [
                    perfect.get(d["decision_id"])
                    or {
                        "decision_id": d["decision_id"],
                        "outcome": "not_told",
                        "outcome_quote": "",
                        "elements": [
                            {"id": e["id"], "applies": True, "conveyed": False}
                            for e in d["elements"]
                        ],
                        "must_not": [
                            {"id": m["id"], "violated": False} for m in d["must_not"]
                        ],
                    }
                    for d in template["decisions"]
                ],
                "task_elements": [],
                "incorrect_claims": [],
                "transfer_requested_by_customer": None,
            }
        return AssistantMessage(role="assistant", content=json.dumps(reply), cost=0.01)


@pytest.fixture
def fake_judge(monkeypatch):
    fake = _FakeJudge()
    monkeypatch.setattr(judges, "generate", fake)
    return fake


def test_judged_assessment_and_its_cache(fake_judge, tmp_path):
    sim = conversation(
        "7",
        [("cancel_reservation", {"reservation_id": "59XX6W"})],
        agent_says=AGENT_SAYS,
    )
    cache = JudgmentCache(tmp_path / "judgments.json")
    settings = JudgeSettings(model="fake/judge", args={})
    first = assess_simulation(sim, TASK, settings=settings, cache=cache)
    assert fake_judge.calls == 2
    assert first.judged and first.judge_cost == pytest.approx(0.02)
    explained = {
        d.decision_id: d.explanation.passed for d in first.decisions if d.explanation
    }
    assert explained[DENIED.id] and explained[ALLOWED.id]
    # The same inputs are not judged again, even from a fresh cache object.
    again = assess_simulation(
        sim, TASK, settings=settings, cache=JudgmentCache(tmp_path / "judgments.json")
    )
    assert fake_judge.calls == 2
    assert first.judge_spent == pytest.approx(0.02)
    assert again.judge_spent == 0 and again.judge_cost == pytest.approx(0.02)
    assert again.model_dump(exclude={"judge_spent"}) == first.model_dump(
        exclude={"judge_spent"}
    )
    # A different judge model is a different judgment.
    assess_simulation(
        sim,
        TASK,
        settings=JudgeSettings(model="fake/other", args={}),
        cache=cache,
    )
    assert fake_judge.calls == 4


def test_without_judges_nothing_is_called(fake_judge):
    sim = conversation("7", [], agent_says=AGENT_SAYS)
    assessment = assess_simulation(sim, TASK)
    assert fake_judge.calls == 0
    assert not assessment.judged
    assert all(d.explanation is None for d in assessment.decisions)


def test_a_reply_that_leaves_out_a_verdict_is_invalid():
    model = _complete_reply_model("rationale", TASK, [DENIED])
    complete = _rationale_reply("missed", "").model_dump()
    model.model_validate(complete)
    complete["decisions"][0]["conditions"].pop()
    with pytest.raises(ValidationError, match="verdicts missing"):
        model.model_validate(complete)
    model = _complete_reply_model("explanation", TASK, [DENIED, ALLOWED])
    reply = _explanation_reply().model_dump()
    model.model_validate(reply)
    reply["decisions"].pop()
    with pytest.raises(ValidationError, match="verdicts missing"):
        model.model_validate(reply)


def test_placeholder_and_tagged_quotes():
    text = "AGENT: Your trip XEHM4B can't be refunded."
    for placeholder in ["...", ".", '""', "**", "<...>"]:
        assert not quote_found(placeholder, text)
    assert quote_found("“Your trip XEHM4B can’t be refunded.”", text)
    assert quote_found("Agent: your trip XEHM4B", text)


def test_a_transfer_request_must_come_before_the_transfer():
    sim = conversation(
        "7",
        [("transfer_to_human_agents", {"summary": "x"})],
        customer_says=["Please cancel XEHM4B."],
    )
    sim.messages.append(
        UserMessage(role="user", content="I want a human ###TRANSFER###")
    )
    text = customer_text_before_transfer(sim)
    assert "cancel XEHM4B" in text and "human" not in text


def test_failing_judges_do_not_stop_the_run(monkeypatch, tmp_path):
    fake = _FakeJudge(fail=True)
    monkeypatch.setattr(judges, "generate", fake)
    run = tmp_path / "run"
    run.mkdir()
    sim = conversation("7", [], agent_says=AGENT_SAYS)
    Results(info=_info(), tasks=[], simulations=[sim]).save(run / "results.json")
    assessment = assess_run(run, settings=JudgeSettings(model="fake/judge", args={}))
    [assessed] = assessment.simulations
    assert assessed.judge_error and "judge unavailable" in assessed.judge_error
    assert not assessed.judged
    assert any(d.status != "judged" for d in assessed.decisions)


def _info():
    return Info(
        git_commit="abc",
        num_trials=1,
        max_steps=10,
        max_errors=10,
        user_info=UserInfo(implementation="user_simulator"),
        agent_info={"implementation": "llm_agent"},
        environment_info=EnvironmentInfo(domain_name="airline", policy="p"),
    )


def test_a_failed_transfer_call_does_not_end_the_customer_text():
    sim = conversation(
        "7",
        [("transfer_to_human_agents", {})],  # missing summary: the call fails
        customer_says=["Cancel XEHM4B please."],
    )
    assert any(getattr(m, "error", False) for m in sim.messages)
    sim.messages.append(UserMessage(role="user", content="I want a human agent."))
    assert "human agent" in customer_text_before_transfer(sim)


def test_a_speaker_tag_inside_quote_marks_is_ignored():
    assert quote_found('"Agent: I cannot cancel"', "I cannot cancel this reservation.")


def test_the_rationale_judge_sees_the_agents_internal_records():
    from tau2.accountability.judges import agent_reasoning_text, agent_record
    from tau2.data_model.message import ToolCall, ToolMessage

    sim = conversation("7", [], agent_says=["It cannot be refunded."])
    record = ToolCall(
        id="r1",
        name="record_analysis",
        arguments={"reason": "basic economy, booked 2 weeks ago"},
    )
    sim.messages[-1].internal_steps = [
        AssistantMessage(role="assistant", tool_calls=[record]),
        ToolMessage(
            id="r1", role="tool", content="Recorded: deny.", requestor="assistant"
        ),
    ]
    text = agent_record(sim)
    assert "AGENT INTERNAL CALL record_analysis" in text
    assert "AGENT INTERNAL RESULT: Recorded: deny." in text
    assert quote_found("basic economy, booked 2 weeks ago", agent_reasoning_text(sim))
    _, agent_text, _ = customer_view(sim)
    assert "basic economy" not in agent_text  # the customer never saw it
