import pytest

from decimal import Decimal
from datetime import date

from backend.sql.executor import (
    execute_sql,
    SQLExecutionError
)

from backend.sql.serializer import serialize_value

from backend.sql.service import run_sql

from backend.sql.validator import SQLValidationError


def test_select_execution():

    result = execute_sql(
        "SELECT COUNT(*) AS total "
        "FROM public.customers"
    )

    assert result["row_count"] == 1

    assert result["rows"][0]["total"] == 5


def test_read_only_execution():

    with pytest.raises(SQLExecutionError):

        execute_sql(
            "DELETE FROM public.customers WHERE FALSE"
        )


def test_decimal_serialization():

    assert serialize_value(
        Decimal("140.00")
    ) == "140.00"


def test_date_serialization():

    assert serialize_value(
        date(2026, 1, 10)
    ) == "2026-01-10"


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM customers;",
        "DROP TABLE orders;",
        "SELECT * FROM employees;",
        "SELECT pg_sleep(100);",
        "SELECT 1; SELECT 2;",
        "SELECT * FROM pg_catalog.pg_tables;"
    ]
)
async def test_rejected_queries(sql):

    with pytest.raises(SQLValidationError):

        await run_sql(sql)