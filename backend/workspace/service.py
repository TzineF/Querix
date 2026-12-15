
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.models import (
    SavedQuery,
    AuditLog
)

from backend.workspace.schemas import (
    SavedQueryCreate
)


def record_audit(
    db: AsyncSession,
    user_id: str,
    action: str,
    details: dict | None = None
):

    db.add(
        AuditLog(
            user_id=user_id,
            action=action,
            details=details
        )
    )


async def create_saved_query(
    db: AsyncSession,
    user_id: str,
    request: SavedQueryCreate
):

    saved = SavedQuery(
        user_id=user_id,
        title=request.title,
        question=request.question
    )

    db.add(saved)

    await db.flush()

    record_audit(
        db,
        user_id,
        "saved_query.created",
        {"saved_query_id": str(saved.id)}
    )

    await db.commit()
    await db.refresh(saved)

    return saved


async def list_saved_queries(
    db: AsyncSession,
    user_id: str
):

    result = await db.execute(
        select(SavedQuery)
        .where(SavedQuery.user_id == user_id)
        .order_by(
            SavedQuery.created_at.desc(),
            SavedQuery.id.desc()
        )
        .limit(100)
    )

    return list(result.scalars().all())


async def delete_saved_query(
    db: AsyncSession,
    user_id: str,
    saved_query_id: UUID
):

    result = await db.execute(
        select(SavedQuery)
        .where(
            SavedQuery.id == saved_query_id,
            SavedQuery.user_id == user_id
        )
    )

    saved = result.scalar_one_or_none()

    if saved is None:
        return False

    await db.delete(saved)

    record_audit(
        db,
        user_id,
        "saved_query.deleted",
        {"saved_query_id": str(saved_query_id)}
    )

    await db.commit()

    return True


async def list_audit_logs(
    db: AsyncSession,
    user_id: str,
    limit: int = 50,
    offset: int = 0
):

    result = await db.execute(
        select(AuditLog)
        .where(AuditLog.user_id == user_id)
        .order_by(
            AuditLog.created_at.desc(),
            AuditLog.id.desc()
        )
        .offset(offset)
        .limit(limit)
    )

    return list(result.scalars().all())
