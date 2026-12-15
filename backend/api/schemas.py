from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from backend.sql.schemas import ExecutionResult


class QueryRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=4000
    )

    max_retries: int = Field(
        default=2,
        ge=0,
        le=5
    )

    conversation_id: UUID | None = None

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:

        value = value.strip()

        if not value:
            raise ValueError("Question cannot be empty")

        return value


class QueryResponse(BaseModel):

    question: str

    status: Literal["completed", "failed"]

    sql: str | None = None

    explanation: str | None = None

    provider: str | None = None

    model: str | None = None

    retry_count: int = 0

    execution: ExecutionResult | None = None

    error: str | None = None

    conversation_id: UUID | None = None


class HealthResponse(BaseModel):

    status: str

    service: str


class ErrorResponse(BaseModel):

    detail: str