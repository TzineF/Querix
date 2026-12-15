import asyncio

from logging.config import fileConfig
from alembic import context

from backend.database.session import Base, engine
from backend.database import models


config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


target_metadata = Base.metadata


def run_migrations(connection):

    context.configure(
        connection=connection,
        target_metadata=target_metadata
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations():

    try:
        async with engine.connect() as connection:
            await connection.run_sync(run_migrations)

    finally:
        await engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not configured")

else:
    asyncio.run(run_async_migrations())