from datetime import datetime
from uuid import UUID

from pydantic import (
    BaseModel,
    ConfigDict,
    Field
)


class ConversationCreate(BaseModel):

    title: str = Field(
        default="New Conversation",
        min_length=1,
        max_length=200
    )


class ConversationResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    title: str
    created_at: datetime


class MessageResponse(BaseModel):

    model_config = ConfigDict(
        from_attributes=True
    )

    id: UUID
    role: str
    content: str
    created_at: datetime