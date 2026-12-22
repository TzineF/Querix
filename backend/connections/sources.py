from contextlib import contextmanager
from collections.abc import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine, Connection
from sqlalchemy.pool import NullPool

from backend.config import get_settings
from backend.connections.target import (
    DatabaseTarget,
    current_target,
    resolve_host
)


def create_db_engine() -> Engine:

    settings = get_settings()

    connect_args = {
        "connect_timeout": 10,
        "application_name": "euron-sqlagent",
        # Server-side prepared statements break behind connection poolers.
        "prepare_threshold": None
    }

    target = current_target()

    if target is None:

        target = DatabaseTarget(
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
            username=settings.db_user,
            password=settings.db_password.get_secret_value(),
            ssl_mode=settings.db_ssl_mode
        )

    else:

        # Connect to the address that was checked. The host name is still
        # sent for SNI, which providers such as Neon need for routing.
        connect_args["hostaddr"] = resolve_host(
            target.host,
            target.port,
            allow_private=settings.allow_private_db_hosts
        )

    connect_args["sslmode"] = target.ssl_mode

    url = URL.create(
        drivername="postgresql+psycopg",
        username=target.username,
        password=target.password,
        host=target.host,
        port=target.port,
        database=target.database
    )

    return create_engine(
        url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args=connect_args
    )


@contextmanager
def open_sql() -> Iterator[Connection]:

    timeout_ms = get_settings().db_timeout * 1000

    engine = create_db_engine()

    try:
        with engine.connect() as conn:
            try:
                # Set per transaction, not as startup options, because
                # poolers such as PgBouncer reject those.
                conn.execute(text("SET TRANSACTION READ ONLY"))
                conn.execute(
                    text(f"SET LOCAL statement_timeout = {timeout_ms}")
                )

                yield conn
            finally:
                conn.rollback()

    finally:
        engine.dispose()


from sqlalchemy import inspect
from sqlalchemy.engine.reflection import ObjectKind

from backend.schema.schemas import (
    SchemaColumn,
    SchemaForeignKey,
    SchemaIndex,
    SchemaTable
)


def discover_schema(
    conn: Connection,
    schema: str = "public",
    max_tables: int = 2000
) -> list[SchemaTable]:

    inspector = inspect(conn)

    table_names = inspector.get_table_names(schema=schema)
    view_names = inspector.get_view_names(schema=schema)

    names = (table_names + view_names)[:max_tables]

    if not names:
        return []

    columns = inspector.get_multi_columns(
        schema=schema,
        filter_names=names,
        kind=ObjectKind.ANY
    )

    primary_keys = inspector.get_multi_pk_constraint(
        schema=schema,
        filter_names=names,
        kind=ObjectKind.ANY
    )

    foreign_keys = inspector.get_multi_foreign_keys(
        schema=schema,
        filter_names=names,
        kind=ObjectKind.ANY
    )

    indexes = inspector.get_multi_indexes(
        schema=schema,
        filter_names=names,
        kind=ObjectKind.ANY
    )

    discovered_tables = []

    for name in names:

        key = (schema, name)

        pk = primary_keys.get(key, {})

        pk_columns = set(
            pk.get("constrained_columns") or []
        )

        table = SchemaTable(
            schema_name=schema,
            name=name,
            kind="view" if name in view_names else "table"
        )

        for column in columns.get(key, []):

            table.columns.append(
                SchemaColumn(
                    name=column["name"],
                    type=str(column["type"]).lower(),
                    nullable=column.get("nullable", True),
                    primary_key=column["name"] in pk_columns
                )
            )

        for fk in foreign_keys.get(key, []):

            ref_schema = fk.get("referred_schema") or schema

            table.foreign_keys.append(
                SchemaForeignKey(
                    columns=fk["constrained_columns"],
                    ref_table=(
                        f"{ref_schema}.{fk['referred_table']}"
                    ),
                    ref_columns=fk["referred_columns"]
                )
            )

        for index in indexes.get(key, []):

            index_columns = [
                str(c)
                for c in index.get("column_names") or []
                if c
            ]

            if index_columns:

                table.indexes.append(
                    SchemaIndex(
                        name=index.get("name") or "",
                        columns=index_columns,
                        unique=bool(index.get("unique"))
                    )
                )

        discovered_tables.append(table)

    return sorted(
        discovered_tables,
        key=lambda table: table.name
    )