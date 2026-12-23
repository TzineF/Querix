import asyncio
from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import httpx
import pytest

from backend.providers.adapters import adapter_for
from backend.providers.config import ProviderConfig
from backend.providers.types import Message, ModelRequest, ProviderError
from evaluation.run import judge, load_questions, summarize
from evaluation.scoring import percentile, rows_match


def call_adapter(monkeypatch, handler):

    client = httpx.AsyncClient

    monkeypatch.setattr(
        "backend.providers.adapters.freellmapi.httpx.AsyncClient",
        lambda **kwargs: client(
            transport=httpx.MockTransport(handler), **kwargs
        )
    )

    adapter = adapter_for(
        ProviderConfig(kind="freellmapi", model="auto", api_key="secret")
    )

    return asyncio.run(
        adapter.complete(
            ModelRequest(model="auto", messages=(Message("user", "Hi"),))
        )
    )


def test_adapter_reports_the_model_that_answered(monkeypatch):

    def handler(request):
        assert request.url.path == "/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer secret"
        return httpx.Response(
            200,
            headers={"X-Routed-Via": "groq/some-model"},
            json={
                "choices": [{"message": {"content": "Hello"}}],
                "usage": {"prompt_tokens": 3, "completion_tokens": 2}
            }
        )

    response = call_adapter(monkeypatch, handler)

    assert response.text == "Hello"
    assert response.model == "groq/some-model"
    assert response.usage.total == 5


@pytest.mark.parametrize("status, retryable", [(401, False), (429, True)])
def test_adapter_errors(monkeypatch, status, retryable):

    with pytest.raises(ProviderError) as caught:
        call_adapter(monkeypatch, lambda request: httpx.Response(status))

    assert caught.value.retryable is retryable


def test_adapter_unreachable(monkeypatch):

    def handler(request):
        raise httpx.ConnectError("refused")

    with pytest.raises(ProviderError) as caught:
        call_adapter(monkeypatch, handler)

    assert caught.value.retryable


def test_rows_match_ignores_names_types_and_extra_columns():

    expected = [{"month": date(2026, 1, 1), "sum": Decimal("140.00")}]

    assert rows_match(
        expected,
        [{"id": 9, "total": "140", "m": "2026-01-01T00:00:00+00:00"}]
    )
    assert not rows_match(expected, [{"m": "2026-01-01", "total": 141}])
    assert not rows_match(expected, expected * 2)


def test_rows_match_keeps_values_in_the_same_row():

    assert not rows_match(
        [{"n": "a", "v": 1}, {"n": "b", "v": 2}],
        [{"n": "a", "v": 2}, {"n": "b", "v": 1}]
    )


def test_rows_match_order():

    rows = [{"n": 1}, {"n": 2}]

    assert rows_match(rows, rows[::-1])
    assert not rows_match(rows, rows[::-1], ordered=True)


def test_judge():

    question = {"id": 1, "sql": "SELECT 1", "ordered": False}
    refusal = {"id": 2, "sql": None, "ordered": False}
    answers = {1: [{"n": 1}]}
    ran = {"execution": SimpleNamespace(rows=[{"x": 1}])}
    outage = {"error": "Model request failed: ProviderError"}

    assert judge(question, ran, answers) == "correct"
    assert judge(question, {"error": "Unknown"}, answers) == "failed"
    assert judge(refusal, ran, answers) == "wrong"
    assert judge(refusal, {"error": "blocked"}, answers) == "correct"
    # An outage must never count as a correct refusal.
    assert judge(refusal, outage, answers) == "provider_error"
    assert judge(
        refusal, {"error": "LLM returned invalid JSON"}, answers
    ) == "invalid_output"


def test_summary_and_percentile():

    summary = summarize([
        {
            "verdict": v, "difficulty": "easy", "model": "m",
            "seconds": 1.0, "model_seconds": 0.5
        }
        for v in ("correct", "wrong", "invalid_output", "provider_error")
    ])

    assert summary["correct_percent"] == 25.0
    assert summary["completed_percent"] == 50.0
    assert summary["valid_output_percent"] == 66.7
    assert percentile([float(n) for n in range(1, 31)], 95) == 29.0


def test_question_set():

    questions = load_questions()

    assert [q["id"] for q in questions] == list(range(1, 31))
    assert sum(q["sql"] is None for q in questions) == 4
