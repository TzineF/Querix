
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class HistoryItem(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    conversation_id: UUID
    question: str
    sql: str | None
    status: str
    created_at: datetime


class HistoryResponse(BaseModel):

    items: list[HistoryItem]
    total: int
    limit: int
    offset: int


class DashboardResponse(BaseModel):

    total_queries: int
    successful_queries: int
    failed_queries: int
    total_conversations: int
    success_rate: float
    recent_queries: list[HistoryItem]
