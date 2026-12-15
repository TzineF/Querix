
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.database.session import get_db

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)

from backend.history.schemas import (
    HistoryResponse,
    DashboardResponse
)

from backend.history.service import (
    list_history,
    get_dashboard
)


router = APIRouter(
    prefix="/api/v1",
    tags=["History and Dashboard"]
)


@router.get(
    "/history",
    response_model=HistoryResponse
)
async def history_endpoint(
    search: str = Query(default="", max_length=200),
    query_status: Literal["completed", "failed"] | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    return await list_history(
        db=db,
        user_id=current_user.id,
        search=search,
        query_status=query_status,
        limit=limit,
        offset=offset
    )


@router.get(
    "/dashboard",
    response_model=DashboardResponse
)
async def dashboard_endpoint(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    return await get_dashboard(
        db=db,
        user_id=current_user.id
    )
