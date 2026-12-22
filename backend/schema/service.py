from sqlalchemy.exc import SQLAlchemyError

from backend.connections.target import UnsafeHostError
from backend.connections.sources import (
    open_sql,
    discover_schema
)

from backend.schema.schemas import SchemaTable


class DatabaseUnavailableError(Exception):

    pass


def load_schema() -> list[SchemaTable]:

    try:

        with open_sql() as conn:

            return discover_schema(conn)

    except (SQLAlchemyError, UnsafeHostError) as exc:

        raise DatabaseUnavailableError(
            "Could not read the connected database. "
            "Check it on the Connections page."
        ) from exc
