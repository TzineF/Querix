from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from backend.auth.dependencies import (
    AuthenticatedUser,
    get_current_user
)
from backend.config import get_settings
from backend.connections.schemas import ConnectionSave
from backend.connections.sources import open_sql
from backend.connections.target import DatabaseTarget, use_target
from backend.database.models import UserConnection
from backend.database.session import get_db
from backend.workspace.service import record_audit


class CredentialError(Exception):

    pass


def get_cipher() -> Fernet:

    key = get_settings().credentials_encryption_key

    if key is None or not key.get_secret_value():
        raise CredentialError(
            "CREDENTIALS_ENCRYPTION_KEY is not configured"
        )

    try:
        return Fernet(key.get_secret_value())
    except ValueError as exc:
        raise CredentialError(
            "CREDENTIALS_ENCRYPTION_KEY is not a valid Fernet key"
        ) from exc


async def get_user_connection(
    db: AsyncSession,
    user_id: str
) -> UserConnection | None:

    result = await db.execute(
        select(UserConnection)
        .where(UserConnection.user_id == user_id)
    )

    return result.scalar_one_or_none()


async def load_target(
    db: AsyncSession,
    user_id: str
) -> DatabaseTarget | None:
    """Return the user's database, or None when they use the demo.

    Raises rather than falling back to the demo when saved credentials
    cannot be read, so answers never silently come from the wrong database.
    """

    saved = await get_user_connection(db, user_id)

    if saved is None:
        return None

    try:
        password = get_cipher().decrypt(
            saved.password_encrypted.encode()
        ).decode()
    except InvalidToken as exc:
        raise CredentialError(
            "Saved database credentials cannot be decrypted"
        ) from exc

    return DatabaseTarget(
        host=saved.host,
        port=saved.port,
        database=saved.database,
        username=saved.username,
        password=password
    )


async def get_database_target(
    db: AsyncSession = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user)
) -> DatabaseTarget | None:

    try:
        target = await load_target(db, current_user.id)

    except CredentialError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "Your saved database credentials could not be read. "
                "Save the connection again."
            )
        ) from exc

    # Do not hold an app database connection during slow model calls.
    await db.rollback()

    return target


def check_target(target: DatabaseTarget) -> None:

    with use_target(target), open_sql() as conn:
        conn.execute(text("SELECT 1"))




async def save_user_connection(
    db: AsyncSession,
    user_id: str,
    request: ConnectionSave
) -> UserConnection:

    encrypted = get_cipher().encrypt(
        request.password.get_secret_value().encode()
    ).decode()

    # merge() inserts or updates by primary key.
    saved = await db.merge(
        UserConnection(
            user_id=user_id,
            host=request.host,
            port=request.port,
            database=request.database,
            username=request.username,
            password_encrypted=encrypted
        )
    )

    record_audit(
        db,
        user_id,
        "connection.saved",
        {"host": request.host, "database": request.database}
    )

    await db.commit()

    return saved


async def delete_user_connection(
    db: AsyncSession,
    user_id: str
) -> bool:

    saved = await get_user_connection(db, user_id)

    if saved is None:
        return False

    await db.delete(saved)

    record_audit(db, user_id, "connection.deleted")

    await db.commit()

    return True
