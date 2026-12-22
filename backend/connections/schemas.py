import re

from typing import Literal

from pydantic import BaseModel, Field, SecretStr, field_validator


HOST_PATTERN = re.compile(r"[A-Za-z0-9._:-]+")


class ConnectionSave(BaseModel):

    host: str = Field(min_length=1, max_length=255)
    port: int = Field(default=5432, ge=1, le=65535)
    database: str = Field(min_length=1, max_length=63)
    username: str = Field(min_length=1, max_length=255)
    password: SecretStr = Field(min_length=1, max_length=1000)

    @field_validator("host")
    @classmethod
    def validate_host(cls, value: str) -> str:

        value = value.strip()

        # Rejects URLs, socket paths and libpq's comma-separated host lists.
        if not HOST_PATTERN.fullmatch(value):
            raise ValueError("Enter only the host name")

        return value

    @field_validator("database", "username")
    @classmethod
    def validate_name(cls, value: str) -> str:

        value = value.strip()

        if not value or "\x00" in value:
            raise ValueError("Value is invalid")

        return value


class ConnectionInfo(BaseModel):

    source: Literal["demo", "user"]
    host: str | None = None
    port: int | None = None
    database: str
    username: str | None = None
