from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.config import get_settings
from backend.connections.sources import open_sql


class SQLExecutionError(Exception):

    def __init__(
        self,
        message: str,
        sqlstate: str | None = None
    ):

        super().__init__(message)

        self.sqlstate = sqlstate


def execute_sql(sql: str) -> dict:

    settings = get_settings()

    try:

        with open_sql() as conn:

            conn.execute(
                text("SET TRANSACTION READ ONLY")
            )

            conn.execute(
                text("SET LOCAL search_path TO pg_catalog")
            )

            result = conn.execute(text(sql))

            columns = list(result.keys())

            rows = [
                dict(row)
                for row in result.mappings().fetchmany(
                    settings.sql_max_rows
                )
            ]

            return {
                "columns": columns,
                "rows": rows,
                "row_count": len(rows)
            }

    except SQLAlchemyError as exc:

        original = getattr(exc, "orig", None)

        sqlstate = getattr(original, "sqlstate", None)

        raise SQLExecutionError(
            message="Database query execution failed",
            sqlstate=sqlstate
        ) from exc