from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class JobRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000
    )

    max_retries: int = Field(
        default=2,
        ge=0,
        le=5
    )

    delay_seconds: int = Field(
        default=0,
        ge=0,
        le=300
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty")

        return value


class JobResponse(BaseModel):

    job_id: str
    status: str


class JobStatusResponse(BaseModel):

    job_id: str

    status: Literal[
        "PENDING",
        "STARTED",
        "SUCCESS",
        "FAILURE",
        "RETRY",
        "REVOKED"
    ]

    result: dict[str, Any] | None = None
    error: str | None = None