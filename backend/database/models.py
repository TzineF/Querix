from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import String

from sqlalchemy import (
    String, Text, ForeignKey,
    DateTime, func, BigInteger, Identity
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.database.session import Base


class Conversation(Base):

    __tablename__ = "conversations"

    user_id: Mapped[str | None] = mapped_column(
    String(255),
    nullable=True,
    index=True)

    id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4
    )

    title: Mapped[str] = mapped_column(String(200))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Message(Base):

    __tablename__ = "messages"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4
    )

    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"),
        index=True
    )

    sequence: Mapped[int] = mapped_column(
        BigInteger, Identity(), unique=True
    )

    role: Mapped[str] = mapped_column(String(20))

    content: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class QueryHistory(Base):

    __tablename__ = "query_history"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, default=uuid4
    )

    conversation_id: Mapped[UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"),
        index=True
    )

    question: Mapped[str] = mapped_column(Text)

    sql: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    status: Mapped[str] = mapped_column(String(20))

    result: Mapped[dict | None] = mapped_column(
        JSONB, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class SavedQuery(Base):

    __tablename__ = "saved_queries"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[str] = mapped_column(
        String(255),
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200)
    )

    question: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class AuditLog(Base):

    __tablename__ = "audit_logs"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4
    )

    user_id: Mapped[str] = mapped_column(
        String(255),
        index=True
    )

    action: Mapped[str] = mapped_column(
        String(100)
    )

    details: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class UserConnection(Base):

    __tablename__ = "user_connections"

    # One database per user.
    user_id: Mapped[str] = mapped_column(
        String(255),
        primary_key=True
    )

    host: Mapped[str] = mapped_column(String(255))

    port: Mapped[int]

    database: Mapped[str] = mapped_column(String(63))

    username: Mapped[str] = mapped_column(String(255))

    password_encrypted: Mapped[str] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )
