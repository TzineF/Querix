import pytest

from backend.agent.routing import (
    route_after_generation,
    route_after_validation,
    route_after_execution,
    route_after_correction
)


@pytest.mark.parametrize(
    "status, expected",
    [
        ("generated", "validate"),
        ("failed", "end")
    ]
)
def test_generation_routing(status, expected):

    assert route_after_generation({
        "status": status
    }) == expected


@pytest.mark.parametrize(
    "status, expected",
    [
        ("validated", "execute"),
        ("failed", "end")
    ]
)
def test_validation_routing(status, expected):

    assert route_after_validation({
        "status": status
    }) == expected


@pytest.mark.parametrize(
    "status, retryable, count, expected",
    [
        ("completed", False, 0, "end"),
        ("failed", True, 0, "correct"),
        ("failed", True, 1, "correct"),
        ("failed", True, 2, "end"),
        ("failed", False, 0, "end")
    ]
)
def test_execution_routing(
    status,
    retryable,
    count,
    expected
):

    state = {
        "status": status,
        "retryable": retryable,
        "retry_count": count,
        "max_retries": 2
    }

    assert route_after_execution(state) == expected


@pytest.mark.parametrize(
    "status, expected",
    [
        ("generated", "validate"),
        ("failed", "end")
    ]
)
def test_correction_routing(status, expected):

    assert route_after_correction({
        "status": status
    }) == expected