import asyncio
import socket

from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cryptography.fernet import Fernet
from pydantic import SecretStr, ValidationError

from backend.config import Settings
from backend.connections import service
from backend.connections.schemas import ConnectionSave
from backend.connections.target import (
    DatabaseTarget,
    UnsafeHostError,
    current_target,
    resolve_host,
    use_target
)
from backend.sql.validator import SQLValidationError, validate_query


TARGET = DatabaseTarget(
    host="db.example.com",
    port=5432,
    database="mine",
    username="me",
    password="s3cret"
)


def resolves_to(*addresses):

    return patch(
        "backend.connections.target.socket.getaddrinfo",
        return_value=[
            (
                socket.AF_INET6 if ":" in address else socket.AF_INET,
                socket.SOCK_STREAM, 6, "", (address, 5432)
            )
            for address in addresses
        ]
    )


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.0.0.5",
        "192.168.1.1",
        "169.254.169.254",
        "100.64.0.1",
        "0.0.0.0",
        "224.0.0.1",
        "::1",
        "fd00::1",
        "::ffff:127.0.0.1",
        "64:ff9b::7f00:1"
    ]
)
def test_internal_hosts_are_rejected(address):

    with resolves_to(address), pytest.raises(UnsafeHostError):
        resolve_host("db.example.com", 5432)


def test_host_with_any_internal_address_is_rejected():

    with resolves_to("8.8.8.8", "10.0.0.5"):
        with pytest.raises(UnsafeHostError):
            resolve_host("db.example.com", 5432)


def test_public_host_prefers_ipv4():

    with resolves_to("2606:4700:4700::1111", "8.8.8.8"):
        assert resolve_host("db.example.com", 5432) == "8.8.8.8"


@pytest.mark.parametrize(
    "host",
    ["a.com,127.0.0.1", "/var/run/postgresql", "postgresql://a.com", " "]
)
def test_malformed_hosts_are_rejected(host):

    with pytest.raises(ValidationError):
        ConnectionSave(
            host=host, database="d", username="u", password="p"
        )


def test_password_is_hidden_from_repr():

    assert "s3cret" not in repr(TARGET)


@pytest.mark.asyncio
async def test_concurrent_requests_keep_their_own_target():

    async def request(name):

        target = DatabaseTarget("h", 1, name, "u", "p")

        with use_target(target):
            await asyncio.sleep(0.01)
            seen = await asyncio.to_thread(current_target)

        return seen.database

    names = [str(number) for number in range(20)]

    assert await asyncio.gather(*map(request, names)) == names

    assert current_target() is None


def fake_db(saved):

    db = MagicMock()
    db.execute = AsyncMock(
        return_value=MagicMock(
            scalar_one_or_none=MagicMock(return_value=saved)
        )
    )

    return db


def use_key(key):

    return patch.object(
        service,
        "get_settings",
        return_value=SimpleNamespace(
            credentials_encryption_key=SecretStr(key) if key else None
        )
    )


def saved_connection(key):

    return SimpleNamespace(
        host="db.example.com",
        port=5432,
        database="mine",
        username="me",
        password_encrypted=Fernet(key).encrypt(b"s3cret").decode()
    )


@pytest.mark.asyncio
async def test_saved_credentials_are_decrypted():

    key = Fernet.generate_key().decode()

    with use_key(key):
        target = await service.load_target(
            fake_db(saved_connection(key)), "user"
        )

    assert target == TARGET


@pytest.mark.asyncio
async def test_no_saved_connection_uses_demo():

    assert await service.load_target(fake_db(None), "user") is None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "current_key",
    [None, "not-a-key", Fernet.generate_key().decode()]
)
async def test_unreadable_credentials_never_fall_back_to_demo(current_key):

    saved = saved_connection(Fernet.generate_key().decode())

    with use_key(current_key):
        with pytest.raises(service.CredentialError):
            await service.load_target(fake_db(saved), "user")


def test_cors_origin_trailing_slash_is_ignored():

    settings = Settings(cors_origins="https://a.example/, https://b.example")

    assert settings.allowed_origins == [
        "https://a.example", "https://b.example"
    ]


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT id FROM customers WHERE id > 1 AND id < 5",
        "SELECT id FROM customers WHERE id = 1 OR id = 2",
        "SELECT id FROM customers c WHERE EXISTS (SELECT 1 FROM customers)",
        "SELECT ROW_NUMBER() OVER (ORDER BY id) FROM customers",
        "SELECT STRING_AGG(name, ',') FROM customers"
    ]
)
def test_common_queries_are_allowed(sql):

    validate_query(sql, {"public.customers"})


def test_and_does_not_hide_a_blocked_function():

    with pytest.raises(SQLValidationError):
        validate_query(
            "SELECT id FROM customers WHERE id = 1 AND pg_sleep(9) IS NULL",
            {"public.customers"}
        )
