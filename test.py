import asyncio

from sqlalchemy import text

from backend.database.session import engine


async def main():

    try:

        async with engine.connect() as conn:

            result = await conn.execute(
                text("SELECT current_database(), current_user")
            )

            print(result.fetchone())

            print("Database connected successfully")

    finally:

        await engine.dispose()


if __name__ == "__main__":

    asyncio.run(main())