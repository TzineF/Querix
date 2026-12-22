
import asyncio
import logging

from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text

from backend.config import get_settings
from backend.connections.service import get_database_target
from backend.connections.sources import open_sql
from backend.connections.target import (
    DatabaseTarget,
    current_target,
    use_target
)
from backend.providers.config import get_provider_config
from backend.auth.dependencies import get_current_user


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Connections and Settings"],
    dependencies=[Depends(get_current_user)]
)


def check_connection():

    settings = get_settings()
    target = current_target()
    ssl_mode = target.ssl_mode if target else settings.db_ssl_mode
    started = perf_counter()

    try:

        with open_sql() as conn:

            database = conn.execute(
                text("SELECT current_database()")
            ).scalar_one()

            read_only = conn.execute(
                text("SHOW transaction_read_only")
            ).scalar_one()

        return {
            "status": "connected",
            "database": database,
            "database_type": "PostgreSQL",
            "read_only": read_only == "on",
            "latency_ms": round(
                (perf_counter() - started) * 1000, 2
            ),
            "ssl_mode": ssl_mode,
            "error": None
        }

    except Exception:

        logger.warning("Database connection check failed")

        return {
            "status": "disconnected",
            "database": (
                target.database if target else settings.db_name
            ),
            "database_type": "PostgreSQL",
            "read_only": None,
            "latency_ms": None,
            "ssl_mode": ssl_mode,
            "error": "Unable to connect to the database."
        }


@router.get("/connections/status")
async def connection_status(
    target: DatabaseTarget | None = Depends(get_database_target)
):

    with use_target(target):
        return await asyncio.to_thread(check_connection)


@router.get("/settings")
async def application_settings():

    try:

        settings = get_settings()
        provider = get_provider_config()

        return {
            "provider": provider.kind,
            "model": provider.model,
            "temperature": provider.temperature,
            "llm_timeout": provider.timeout,
            "database_timeout": settings.db_timeout,
            "max_rows": settings.sql_max_rows
        }

    except Exception:

        logger.warning("Unable to retrieve settings")

        raise HTTPException(
            status_code=503,
            detail="Application settings unavailable"
        )
