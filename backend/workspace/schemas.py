
from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator
)


class SavedQueryCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    question: str = Field(
        min_length=1,
        max_length=4000
    )

    @field_validator("title", "question")
    @classmethod
    def validate_text(cls, value: str):

        value = value.strip()

        if not value:
            raise ValueError("Value cannot be empty")

        return value


class SavedQueryResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    question: str
    created_at: datetime


class AuditLogResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    action: str
    details: dict | None
    created_at: datetime
