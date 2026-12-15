from sqlalchemy import URL

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)

from sqlalchemy.orm import DeclarativeBase

from backend.config import get_settings


settings = get_settings()


DATABASE_URL = URL.create(
    drivername="postgresql+asyncpg",
    username=settings.app_db_user,
    password=settings.app_db_password.get_secret_value(),
    host=settings.app_db_host,
    port=settings.app_db_port,
    database=settings.app_db_name
)


engine = create_async_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    hide_parameters=True,
    connect_args={"ssl": "require"}
)


AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


async def get_db():

    async with AsyncSessionLocal() as session:

        yield session