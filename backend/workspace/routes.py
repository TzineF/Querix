
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.session import get_db

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)

from backend.workspace.schemas import (
    SavedQueryCreate,
    SavedQueryResponse,
    AuditLogResponse
)

from backend.workspace.service import (
    create_saved_query,
    list_saved_queries,
    delete_saved_query,
    list_audit_logs
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Workspace"]
)


@router.post(
    "/saved-queries",
    response_model=SavedQueryResponse,
    status_code=201
)
async def save_query(
    request: SavedQueryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    return await create_saved_query(
        db,
        current_user.id,
        request
    )


@router.get(
    "/saved-queries",
    response_model=list[SavedQueryResponse]
)
async def get_saved_queries(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    return await list_saved_queries(
        db,
        current_user.id
    )


@router.delete("/saved-queries/{saved_query_id}")
async def remove_saved_query(
    saved_query_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    deleted = await delete_saved_query(
        db,
        current_user.id,
        saved_query_id
    )

    if not deleted:

        raise HTTPException(
            status_code=404,
            detail="Saved query not found"
        )

    return {"deleted": True}


@router.get(
    "/audit-logs",
    response_model=list[AuditLogResponse]
)
async def get_audit_logs(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    return await list_audit_logs(
        db,
        current_user.id,
        limit,
        offset
    )
