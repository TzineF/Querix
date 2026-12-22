import asyncio
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)
from backend.config import get_settings
from backend.connections.schemas import ConnectionInfo, ConnectionSave
from backend.connections.service import (
    CredentialError,
    check_target,
    delete_user_connection,
    get_cipher,
    get_user_connection,
    save_user_connection
)
from backend.connections.target import DatabaseTarget, UnsafeHostError
from backend.database.session import get_db
from backend.security.rate_limit import enforce_rate_limit


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/connections",
    tags=["Connections and Settings"]
)


@router.get("", response_model=ConnectionInfo)
async def get_connection(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    saved = await get_user_connection(db, current_user.id)

    if saved is None:
        return ConnectionInfo(
            source="demo",
            database=get_settings().db_name
        )

    return ConnectionInfo(
        source="user",
        host=saved.host,
        port=saved.port,
        database=saved.database,
        username=saved.username
    )


@router.post(
    "",
    response_model=ConnectionInfo,
    dependencies=[Depends(enforce_rate_limit)]
)
async def save_connection(
    request: ConnectionSave,
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    try:
        get_cipher()

    except CredentialError as exc:
        logger.error("Cannot store credentials: %s", exc)

        raise HTTPException(
            status_code=503,
            detail="Saving connections is not configured on this server."
        )

    try:
        await asyncio.to_thread(
            check_target,
            DatabaseTarget(
                host=request.host,
                port=request.port,
                database=request.database,
                username=request.username,
                password=request.password.get_secret_value()
            )
        )

    except UnsafeHostError as exc:
        raise HTTPException(status_code=400, detail=f"{exc}.")

    except SQLAlchemyError:
        # Driver messages can reveal network details, so stay generic.
        raise HTTPException(
            status_code=400,
            detail=(
                "Could not connect. Check the host, port, database name, "
                "username and password, and that the database accepts "
                "SSL connections from the internet."
            )
        )

    await save_user_connection(db, current_user.id, request)

    return ConnectionInfo(
        source="user",
        host=request.host,
        port=request.port,
        database=request.database,
        username=request.username
    )


@router.delete("")
async def remove_connection(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
):

    if not await delete_user_connection(db, current_user.id):
        raise HTTPException(
            status_code=404,
            detail="No saved connection"
        )

    return {"deleted": True}
