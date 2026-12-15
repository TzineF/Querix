
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import (
    Conversation,
    QueryHistory
)

from backend.history.schemas import (
    HistoryItem,
    HistoryResponse,
    DashboardResponse
)


async def list_history(
    db: AsyncSession,
    user_id: str,
    search: str = "",
    query_status: str | None = None,
    limit: int = 20,
    offset: int = 0
) -> HistoryResponse:

    statement = (
        select(QueryHistory)
        .join(
            Conversation,
            QueryHistory.conversation_id == Conversation.id
        )
        .where(Conversation.user_id == user_id)
    )

    if search.strip():

        pattern = f"%{search.strip()}%"

        statement = statement.where(
            or_(
                QueryHistory.question.ilike(pattern),
                QueryHistory.sql.ilike(pattern)
            )
        )

    if query_status:

        statement = statement.where(
            QueryHistory.status == query_status
        )

    count_statement = (
        select(func.count())
        .select_from(statement.subquery())
    )

    total = await db.scalar(count_statement) or 0

    result = await db.execute(
        statement
        .order_by(
            QueryHistory.created_at.desc(),
            QueryHistory.id.desc()
        )
        .offset(offset)
        .limit(limit)
    )

    items = [
        HistoryItem.model_validate(item)
        for item in result.scalars().all()
    ]

    return HistoryResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset
    )


async def get_dashboard(
    db: AsyncSession,
    user_id: str
) -> DashboardResponse:

    statement = (
        select(
            func.count(QueryHistory.id),

            func.count(QueryHistory.id).filter(
                QueryHistory.status == "completed"
            ),

            func.count(QueryHistory.id).filter(
                QueryHistory.status == "failed"
            )
        )
        .select_from(QueryHistory)
        .join(
            Conversation,
            QueryHistory.conversation_id == Conversation.id
        )
        .where(Conversation.user_id == user_id)
    )

    result = await db.execute(statement)

    total, successful, failed = result.one()

    conversations = await db.scalar(
        select(func.count(Conversation.id))
        .where(Conversation.user_id == user_id)
    ) or 0

    recent = await list_history(
        db=db,
        user_id=user_id,
        limit=5
    )

    success_rate = (
        round(successful / total * 100, 2)
        if total else 0.0
    )

    return DashboardResponse(
        total_queries=total,
        successful_queries=successful,
        failed_queries=failed,
        total_conversations=conversations,
        success_rate=success_rate,
        recent_queries=recent.items
    )
