import sqlglot

from sqlglot import exp
from sqlglot.errors import ParseError, OptimizeError
from sqlglot.optimizer.scope import traverse_scope, Scope

from backend.schema.schemas import SchemaTable


class SQLValidationError(Exception):

    pass


BLOCKED_EXPRESSIONS = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Create,
    exp.Alter,
    exp.TruncateTable,
    exp.Merge,
    exp.Command,
    exp.Into,
    exp.Lock
)


ALLOWED_FUNCTIONS = {
    "COUNT",
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "ABS",
    "ROUND",
    "CEIL",
    "FLOOR",
    "LOWER",
    "UPPER",
    "LENGTH",
    "TRIM",
    "COALESCE",
    "NULLIF",
    "CONCAT",
    "SUBSTRING",
    "CAST",
    "EXTRACT",
    "DATE_TRUNC",
    "TIMESTAMP_TRUNC",
    "CURRENT_DATE",
    "CURRENT_TIMESTAMP",
    "CASE",
    "IF",

    # sqlglot models these operators as functions
    "AND",
    "OR",
    "EXISTS",

    # Window functions
    "ROW_NUMBER",
    "RANK",
    "DENSE_RANK",
    "NTILE",
    "LAG",
    "LEAD",
    "FIRST_VALUE",
    "LAST_VALUE",

    # sqlglot's names for STRING_AGG and TO_CHAR
    "GROUP_CONCAT",
    "TIME_TO_STR",

    "GREATEST",
    "LEAST"
}


def validate_sql(sql: str) -> exp.Expression:

    if not sql or not sql.strip():

        raise SQLValidationError(
            "SQL query cannot be empty"
        )

    try:

        statements = sqlglot.parse(
            sql,
            read="postgres"
        )

    except ParseError as exc:

        raise SQLValidationError(
            "Invalid SQL syntax"
        ) from exc

    if len(statements) != 1:

        raise SQLValidationError(
            "Only one SQL statement is allowed"
        )

    statement = statements[0]

    if statement is None:

        raise SQLValidationError(
            "No SQL statement found"
        )

    if not isinstance(statement, exp.Select):

        raise SQLValidationError(
            "Only SELECT queries are allowed"
        )

    for node in statement.walk():

        if isinstance(node, BLOCKED_EXPRESSIONS):

            raise SQLValidationError(
                f"Prohibited SQL operation: "
                f"{type(node).__name__}"
            )

    return statement


def build_allowed_tables(
    tables: list[SchemaTable]
) -> set[str]:

    return {
        table.qualified
        for table in tables
        if table.schema_name == "public"
    }


def validate_tables(
    statement: exp.Expression,
    allowed_tables: set[str]
) -> exp.Expression:

    statement = statement.copy()

    try:

        scopes = traverse_scope(statement)

        for scope in scopes:

            for _, (_, source) in scope.selected_sources.items():

                if isinstance(source, Scope):

                    continue

                if not isinstance(source, exp.Table):

                    raise SQLValidationError(
                        "Unsupported query source"
                    )

                if not isinstance(source.this, exp.Identifier):

                    raise SQLValidationError(
                        "Only named database tables are allowed"
                    )

                if source.catalog:

                    raise SQLValidationError(
                        "Catalog references are not allowed"
                    )

                schema = source.db or "public"

                table_name = source.name

                qualified_name = f"{schema}.{table_name}"

                if qualified_name not in allowed_tables:

                    raise SQLValidationError(
                        f"Table not allowed: {qualified_name}"
                    )

                source.set(
                    "db",
                    exp.to_identifier("public", quoted=True)
                )

                source.set(
                    "this",
                    exp.to_identifier(table_name, quoted=True)
                )

    except OptimizeError as exc:

        raise SQLValidationError(
            "Unable to resolve query sources"
        ) from exc

    return statement


def validate_query(
    sql: str,
    allowed_tables: set[str],
    max_rows: int = 300
) -> exp.Expression:

    statement = validate_sql(sql)

    statement = validate_tables(
        statement,
        allowed_tables
    )

    validate_functions(statement)

    statement = enforce_row_limit(
        statement,
        max_rows
    )

    return statement

def validate_functions(
    statement: exp.Expression
) -> None:

    for function in statement.find_all(exp.Func):

        if isinstance(function.parent, exp.Dot):

            raise SQLValidationError(
                "Schema-qualified functions are not allowed"
            )

        if isinstance(function, exp.Anonymous):

            function_name = function.name.upper()

        else:

            function_name = function.sql_name().upper()

        if function_name not in ALLOWED_FUNCTIONS:

            raise SQLValidationError(
                f"Function not allowed: {function_name}"
            )

def enforce_row_limit(
    statement: exp.Expression,
    max_rows: int
) -> exp.Expression:

    if max_rows < 1:

        raise ValueError(
            "Maximum rows must be positive"
        )

    statement = statement.copy()

    existing_limit = statement.args.get("limit")

    if existing_limit is None:

        return statement.limit(max_rows)

    if not isinstance(existing_limit, exp.Limit):

        raise SQLValidationError(
            "Unsupported LIMIT or FETCH clause"
        )

    limit_value = existing_limit.expression

    if not isinstance(limit_value, exp.Literal):

        raise SQLValidationError(
            "LIMIT must be an integer literal"
        )

    if not limit_value.is_int:

        raise SQLValidationError(
            "LIMIT must be an integer"
        )

    requested_rows = int(limit_value.this)

    if requested_rows < 0:

        raise SQLValidationError(
            "LIMIT cannot be negative"
        )

    effective_limit = min(
        requested_rows,
        max_rows
    )

    return statement.limit(effective_limit)



