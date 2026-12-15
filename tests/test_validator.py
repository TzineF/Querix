import pytest

from sqlglot import exp

from backend.sql.validator import (
    validate_sql,
    SQLValidationError
)


from backend.schema.schemas import SchemaTable

from backend.sql.validator import (
    build_allowed_tables,
    validate_query
)



@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM customers;",
        "SELECT COUNT(*) FROM orders;",
        "SELECT name FROM customers;",
        "SELECT * FROM customers WHERE name = 'Delete';"
    ]
)
def test_valid_queries(sql):

    result = validate_sql(sql)

    assert isinstance(result, exp.Select)


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM customers;",
        "DROP TABLE orders;",
        "UPDATE products SET unit_price = 0;",
        "INSERT INTO customers (id) VALUES (10);",
        "TRUNCATE TABLE customers;",
        "SELECT 1; SELECT 2;",
        "SELECT * INTO new_table FROM customers;",
        "SELECT * FROM customers FOR UPDATE;",
        """
        WITH removed AS (
            DELETE FROM customers RETURNING id
        )
        SELECT * FROM removed;
        """,
        "SELECT (",
        "",
        "   "
    ]
)
def test_invalid_queries(sql):

    with pytest.raises(SQLValidationError):

        validate_sql(sql)


from backend.schema.schemas import SchemaTable

from backend.sql.validator import (
    build_allowed_tables,
    validate_query
)


ALLOWED_TABLES = {
    "public.customers",
    "public.orders",
    "public.products",
    "public.order_items",
    "public.monthly_revenue"
}


def test_build_allowed_tables():

    tables = [
        SchemaTable(
            schema_name="public",
            name="customers",
            kind="table"
        ),
        SchemaTable(
            schema_name="private",
            name="users",
            kind="table"
        )
    ]

    result = build_allowed_tables(tables)

    assert result == {"public.customers"}


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM customers;",
        "SELECT * FROM public.orders;",
        "SELECT * FROM monthly_revenue;",
        """
        SELECT *
        FROM customers c
        JOIN orders o ON c.id = o.customer_id;
        """,
        """
        WITH selected AS (
            SELECT * FROM customers
        )
        SELECT * FROM selected;
        """
    ]
)
def test_allowed_tables(sql):

    result = validate_query(
        sql,
        ALLOWED_TABLES
    )

    assert isinstance(result, exp.Select)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * FROM employees;",
        "SELECT * FROM private.customers;",
        "SELECT * FROM pg_catalog.pg_tables;",
        "SELECT * FROM information_schema.tables;",
        """
        SELECT *
        FROM customers
        JOIN employees ON customers.id = employees.id;
        """,
        """
        WITH selected AS (
            SELECT * FROM private.users
        )
        SELECT * FROM selected;
        """,
        """
        SELECT *
        FROM customers
        WHERE id IN (
            SELECT id FROM private.users
        );
        """
    ]
)
def test_disallowed_tables(sql):

    with pytest.raises(SQLValidationError):

        validate_query(
            sql,
            ALLOWED_TABLES
        )


def test_schema_normalization():

    result = validate_query(
        "SELECT * FROM customers;",
        ALLOWED_TABLES
    )

    normalized = result.sql(dialect="postgres")

    assert '"public"."customers"' in normalized


from backend.sql.validator import (
    validate_functions,
    enforce_row_limit
)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT COUNT(*) FROM customers;",
        "SELECT SUM(total_amount) FROM orders;",
        "SELECT AVG(unit_price) FROM products;",
        "SELECT MAX(unit_price) FROM products;",
        "SELECT MIN(unit_price) FROM products;"
    ]
)
def test_allowed_functions(sql):

    statement = validate_sql(sql)

    validate_functions(statement)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT pg_sleep(100);",
        "SELECT pg_read_file('example.txt');",
        "SELECT set_config('statement_timeout', '0', false);",
        "SELECT private.count(1);"
    ]
)
def test_disallowed_functions(sql):

    statement = validate_sql(sql)

    with pytest.raises(SQLValidationError):

        validate_functions(statement)


@pytest.mark.parametrize(
    "sql, expected_limit",
    [
        ("SELECT * FROM customers;", 500),
        ("SELECT * FROM customers LIMIT 10;", 10),
        ("SELECT * FROM customers LIMIT 500;", 500),
        ("SELECT * FROM customers LIMIT 100000;", 500),
        ("SELECT * FROM customers LIMIT 0;", 0)
    ]
)
def test_enforce_row_limit(sql, expected_limit):

    statement = validate_sql(sql)

    result = enforce_row_limit(
        statement,
        max_rows=500
    )

    limit = result.args["limit"].expression

    assert int(limit.this) == expected_limit


def test_invalid_max_rows():

    statement = validate_sql(
        "SELECT * FROM customers;"
    )

    with pytest.raises(ValueError):

        enforce_row_limit(
            statement,
            max_rows=0
        )


def test_combined_validation():

    result = validate_query(
        sql="SELECT COUNT(*) FROM customers;",
        allowed_tables=ALLOWED_TABLES,
        max_rows=100
    )

    normalized = result.sql(dialect="postgres")

    assert '"public"."customers"' in normalized

    assert "LIMIT 100" in normalized