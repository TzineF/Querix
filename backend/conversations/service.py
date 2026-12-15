from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import (
    Conversation,
    Message,
    QueryHistory
)


async def create_conversation(
    db: AsyncSession,
    title: str,
    user_id: str

):
    conversation = Conversation(title=title,user_id=user_id)

    db.add(conversation)

    await db.commit()
    await db.refresh(conversation)

    return conversation


async def get_conversation(
    db: AsyncSession,
    conversation_id: UUID,
    user_id: str   
):

    statement = select(Conversation).where(
            Conversation.id == conversation_id,
            Conversation.user_id == user_id
    )

    result = await db.execute(statement)

    return result.scalar_one_or_none()


    return await db.get(
        Conversation,
        conversation_id
    )


async def list_conversations(
    db: AsyncSession,
    user_id: str
):
    statement = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.created_at.desc())
        .limit(100)
    )

    result = await db.execute(statement)

    return list(result.scalars().all())


async def get_messages(
    db: AsyncSession,
    conversation_id: UUID,
    limit: int = 20
):
    result = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.sequence.desc())
        .limit(limit)
    )

    return list(result.scalars().all())[::-1]


async def save_query_turn(
    db: AsyncSession,
    conversation_id: UUID,
    question: str,
    answer: str,
    sql: str | None,
    status: str,
    result: dict | None
):
    user_message = Message(
        conversation_id=conversation_id,
        role="user",
        content=question
    )

    assistant_message = Message(
        conversation_id=conversation_id,
        role="assistant",
        content=answer
    )

    history = QueryHistory(
        conversation_id=conversation_id,
        question=question,
        sql=sql,
        status=status,
        result=result
    )

    db.add(user_message)
    await db.flush()

    db.add_all([
        assistant_message,
        history
    ])

    await db.commit()