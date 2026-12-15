from backend.connections.sources import (
    open_sql,
    discover_schema
)

from backend.schema.schemas import SchemaTable


def load_schema() -> list[SchemaTable]:

    with open_sql() as conn:

        tables = discover_schema(conn)

    return tables