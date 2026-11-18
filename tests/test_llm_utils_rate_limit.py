"""Rate-limited OpenRouter calls wait for the limit to reset and are resent."""

import time

import litellm
import pytest

import tau2.utils.llm_utils as llm_utils
from tau2.config import DEFAULT_RATE_LIMIT_MAX_WAITS, RATE_LIMIT_DEFAULT_WAIT_SECONDS


def _rate_limit_error(body: str = "") -> litellm.RateLimitError:
    return litellm.RateLimitError(
        message=f"Rate limit exceeded {body}",
        llm_provider="openrouter",
        model="openai/gpt-6-luna",
    )


def test_wait_uses_the_reset_time_in_the_error():
    reset_ms = int((time.time() + 20) * 1000)
    error = _rate_limit_error(f'"X-RateLimit-Reset": "{reset_ms}"')
    assert 19 <= llm_utils._rate_limit_wait_seconds(error) <= 22


def test_wait_falls_back_without_a_usable_reset_time():
    assert (
        llm_utils._rate_limit_wait_seconds(_rate_limit_error())
        == RATE_LIMIT_DEFAULT_WAIT_SECONDS
    )
    far_future_ms = int((time.time() + 3600) * 1000)
    error = _rate_limit_error(f'"X-RateLimit-Reset": "{far_future_ms}"')
    assert llm_utils._rate_limit_wait_seconds(error) == RATE_LIMIT_DEFAULT_WAIT_SECONDS


def test_rate_limited_call_is_resent_and_waiting_is_not_timed(monkeypatch):
    calls, sleeps = [], []
    # Attempt 1 starts at 0s and is rate limited; attempt 2 runs from 100s to 102.5s.
    clock = iter([0.0, 100.0, 102.5])

    def fake_completion(**kwargs):
        calls.append(kwargs)
        if len(calls) == 1:
            raise _rate_limit_error()
        return "response"

    monkeypatch.setattr(llm_utils, "completion", fake_completion)
    monkeypatch.setattr(llm_utils.time, "sleep", sleeps.append)
    monkeypatch.setattr(llm_utils.time, "perf_counter", lambda: next(clock))

    response, seconds = llm_utils._completion_with_rate_limit_wait(model="m")

    assert response == "response"
    assert len(calls) == 2 and calls[0] == calls[1]
    assert sleeps == [RATE_LIMIT_DEFAULT_WAIT_SECONDS]
    assert seconds == 2.5


def test_gives_up_after_the_maximum_number_of_waits(monkeypatch):
    def always_limited(**kwargs):
        raise _rate_limit_error()

    monkeypatch.setattr(llm_utils, "completion", always_limited)
    monkeypatch.setattr(llm_utils.time, "sleep", lambda s: None)
    monkeypatch.setattr(llm_utils, "RATE_LIMIT_MAX_WAITS", 2)

    with pytest.raises(litellm.RateLimitError):
        llm_utils._completion_with_rate_limit_wait(model="m")


@pytest.mark.parametrize(
    "value,expected",
    [
        (None, DEFAULT_RATE_LIMIT_MAX_WAITS),
        ("3", 3),
        ("0", 0),
        ("-2", 0),
        ("lots", DEFAULT_RATE_LIMIT_MAX_WAITS),
    ],
)
def test_max_waits_setting_is_validated(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv("TAU2_RATE_LIMIT_MAX_WAITS", raising=False)
    else:
        monkeypatch.setenv("TAU2_RATE_LIMIT_MAX_WAITS", value)
    assert llm_utils._rate_limit_max_waits() == expected
