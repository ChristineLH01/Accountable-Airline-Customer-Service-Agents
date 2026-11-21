"""Helpers that build synthetic airline conversations from tool calls."""

from typing import Optional

import pytest

from tau2.data_model.message import (
    AssistantMessage,
    ToolCall,
    ToolMessage,
    UserMessage,
)
from tau2.data_model.simulation import SimulationRun, TerminationReason
from tau2.domains.airline.environment import get_environment
from tau2.domains.airline.gold import load_gold


@pytest.fixture(scope="session")
def gold():
    return load_gold()


def conversation(
    task_id: str,
    calls: list[tuple[str, dict]],
    *,
    agent_says: Optional[list[str]] = None,
    customer_says: Optional[list[str]] = None,
    sim_id: str = "sim",
    trial: int = 0,
) -> SimulationRun:
    """A conversation in which the agent makes ``calls`` (executed for real, so
    the tool results and errors are what the environment returns)."""
    environment = get_environment()
    messages = []
    for text in customer_says or ["Hi, I need help."]:
        messages.append(UserMessage(role="user", content=text))
    for i, (tool, args) in enumerate(calls):
        call = ToolCall(id=f"c{i}", name=tool, arguments=args, requestor="assistant")
        messages.append(
            AssistantMessage(role="assistant", content=None, tool_calls=[call])
        )
        result = environment.get_response(call)
        messages.append(
            ToolMessage(
                id=call.id,
                role="tool",
                content=result.content,
                requestor="assistant",
                error=result.error,
            )
        )
    for text in agent_says or []:
        messages.append(AssistantMessage(role="assistant", content=text))
    return SimulationRun(
        id=sim_id,
        task_id=task_id,
        start_time="2026-01-01T00:00:00",
        end_time="2026-01-01T00:01:00",
        duration=60.0,
        termination_reason=TerminationReason.USER_STOP,
        messages=messages,
        trial=trial,
    )


def gold_calls(task) -> list[tuple[str, dict]]:
    """The calls of an agent that decides every request as the gold standard."""
    calls = []
    for decision in task.decisions:
        if decision.outcome == "approve":
            for action in decision.actions():
                if (action.tool, action.args) not in calls:  # shared actions
                    calls.append((action.tool, action.args))
    if any(d.outcome == "transfer" for d in task.decisions):
        calls.append(("transfer_to_human_agents", {"summary": "policy requires it"}))
    return calls
