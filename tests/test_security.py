
from unittest.mock import patch

import pytest

from fastapi import HTTPException
from fastapi.testclient import TestClient
from redis.exceptions import RedisError

from backend.app import app
from backend.auth.dependencies import AuthenticatedUser
from backend.security.rate_limit import enforce_rate_limit


def test_security_headers():

    with TestClient(app) as client:

        response = client.get("/")

        assert response.status_code == 200

        assert (
            response.headers["X-Content-Type-Options"]
            == "nosniff"
        )

        assert (
            response.headers["X-Frame-Options"]
            == "DENY"
        )

        assert (
            response.headers["Cache-Control"]
            == "no-store"
        )


def test_oversized_request():

    with TestClient(app) as client:

        response = client.post(
            "/api/v1/query",
            json={"question": "a" * 100000}
        )

        assert response.status_code == 413


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/schema",
        "/api/v1/history",
        "/api/v1/dashboard",
        "/api/v1/conversations",
        "/api/v1/saved-queries",
        "/api/v1/audit-logs",
        "/api/v1/settings",
        "/api/v1/connections/status"
    ]
)
def test_unauthenticated_access(path):

    with TestClient(app) as client:

        response = client.get(path)

        assert response.status_code == 401


@pytest.mark.asyncio
async def test_rate_limit_allowed():

    user = AuthenticatedUser(id="test-user")

    with patch(
        "backend.security.rate_limit.check_rate_limit",
        return_value=(True, 60)
    ):

        await enforce_rate_limit(user)


@pytest.mark.asyncio
async def test_rate_limit_exceeded():

    user = AuthenticatedUser(id="test-user")

    with patch(
        "backend.security.rate_limit.check_rate_limit",
        return_value=(False, 30)
    ):

        with pytest.raises(HTTPException) as exc:

            await enforce_rate_limit(user)

        assert exc.value.status_code == 429

        assert exc.value.headers["Retry-After"] == "30"


@pytest.mark.asyncio
async def test_redis_unavailable():

    user = AuthenticatedUser(id="test-user")

    with patch(
        "backend.security.rate_limit.check_rate_limit",
        side_effect=RedisError("Connection failed")
    ):

        with pytest.raises(HTTPException) as exc:

            await enforce_rate_limit(user)

        assert exc.value.status_code == 503


def test_cors_allowed_origin():

    with TestClient(app) as client:

        response = client.options(
            "/api/v1/query",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST"
            }
        )

        assert response.status_code == 200

        assert (
            response.headers["access-control-allow-origin"]
            == "http://localhost:3000"
        )


def test_cors_rejected_origin():

    with TestClient(app) as client:

        response = client.options(
            "/api/v1/query",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "POST"
            }
        )

        assert response.status_code == 400
