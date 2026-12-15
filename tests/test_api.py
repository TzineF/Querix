import pytest

from unittest.mock import AsyncMock

from fastapi.testclient import TestClient

from backend.app import app

from backend.api.dependencies import get_agent_service

import pytest

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)


client = TestClient(app)


@pytest.fixture
def mock_agent():

    agent = AsyncMock()

    app.dependency_overrides[
        get_agent_service
    ] = lambda: agent

    yield agent

    app.dependency_overrides.pop(
        get_agent_service,
        None
    )


def test_root():

    response = client.get("/")

    assert response.status_code == 200


def test_health():

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    assert response.json()["status"] == "healthy"


def test_empty_question():

    response = client.post(
        "/api/v1/query",
        json={"question": ""}
    )

    assert response.status_code == 422


def test_whitespace_question():

    response = client.post(
        "/api/v1/query",
        json={"question": "   "}
    )

    assert response.status_code == 422


def test_invalid_retries():

    response = client.post(
        "/api/v1/query",
        json={
            "question": "Count customers",
            "max_retries": -1
        }
    )

    assert response.status_code == 422


def test_successful_query(mock_agent):

    mock_agent.return_value = {
        "status": "completed",
        "sql": "SELECT COUNT(*) FROM customers",
        "retry_count": 0,
        "error": None,
        "execution": {
            "sql": "SELECT COUNT(*) FROM public.customers",
            "columns": ["count"],
            "rows": [{"count": 5}],
            "row_count": 1,
            "execution_ms": 10.0
        }
    }

    response = client.post(
        "/api/v1/query",
        json={"question": "Count customers"}
    )

    assert response.status_code == 200

    assert response.json()["status"] == "completed"

    assert response.json()["execution"]["rows"] == [
        {"count": 5}
    ]

    mock_agent.assert_awaited_once_with(
        question="Count customers",
        max_retries=2
    )


def test_failed_query(mock_agent):

    mock_agent.return_value = {
        "status": "failed",
        "retry_count": 0,
        "error": "Only SELECT queries are allowed"
    }

    response = client.post(
        "/api/v1/query",
        json={"question": "Delete all customers"}
    )

    assert response.status_code == 200

    assert response.json()["status"] == "failed"


def test_internal_error(mock_agent):

    mock_agent.side_effect = RuntimeError(
        "Unexpected backend failure"
    )

    response = client.post(
        "/api/v1/query",
        json={"question": "Count customers"}
    )

    assert response.status_code == 500

    
    assert response.json()["detail"] == (
    "An internal error occurred while processing the query"
    )

@pytest.fixture(autouse=True)
def override_authentication():

    async def mock_current_user():
        return AuthenticatedUser(
            id="test-user-123"
        )

    app.dependency_overrides[get_current_user] = mock_current_user

    yield

    app.dependency_overrides.pop(
        get_current_user,
        None
    )