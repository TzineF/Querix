import asyncio
import time

from backend.agent.state import AgentState

from backend.config import get_settings

from backend.schema.service import load_schema
from backend.schema.prompt import render_schema

from backend.sql.service import generate_sql

from backend.agent.prompts import correction_messages

from backend.providers.gateway import (
    build_adapter,
    complete
)

from backend.providers.types import ModelRequest

from backend.sql.parser import parse_response

from backend.sql.schemas import GenerationResult

from backend.sql.validator import (
    build_allowed_tables,
    validate_query,
    SQLValidationError
)

from backend.sql.executor import (
    execute_sql,
    SQLExecutionError
)

from backend.sql.serializer import serialize_rows

from backend.sql.schemas import ExecutionResult

from backend.sql.parser import SQLParsingError
from backend.providers.types import ProviderError

CORRECTABLE_ERRORS = {
    "42601": "SQL syntax error",
    "42703": "Undefined column",
    "42883": "Undefined function or operator",
    "42803": "Invalid grouping",
    "42702": "Ambiguous column"
}



async def generate_node(
    state: AgentState
) -> dict:

    try:

        generation = await generate_sql(
            state["question"],
            conversation_history=state.get(
                "conversation_history", ""
        )
    )

        

        if generation.sql is None:

            return {
                "generation": generation,
                "sql": None,
                "validated_sql": None,
                "execution": None,
                "error": "Unable to generate SQL",
                "error_stage": "generation",
                "retryable": False,
                "status": "failed"
            }

        return {
            "generation": generation,
            "sql": generation.sql,
            "validated_sql": None,
            "execution": None,
            "error": None,
            "error_stage": None,
            "retryable": False,
            "status": "generated"
        }

    except (ProviderError, SQLParsingError) as exc:

        return {
            "sql": None,
            "validated_sql": None,
            "execution": None,
            "error": str(exc),
            "error_stage": "generation",
            "retryable": False,
            "status": "failed"
        }


async def validate_node(
    state: AgentState
) -> dict:

    sql = state.get("sql")

    if not sql:

        return {
            "validated_sql": None,
            "error": "No SQL available for validation",
            "error_stage": "validation",
            "retryable": False,
            "status": "failed"
        }

    settings = get_settings()

    tables = await asyncio.to_thread(load_schema)

    allowed_tables = build_allowed_tables(tables)

    schema_text = render_schema(tables)

    try:

        statement = validate_query(
            sql=sql,
            allowed_tables=allowed_tables,
            max_rows=settings.sql_max_rows
        )

        validated_sql = statement.sql(
            dialect="postgres"
        )

        return {
            "allowed_tables": allowed_tables,
            "schema_text": schema_text,
            "validated_sql": validated_sql,
            "error": None,
            "error_stage": None,
            "retryable": False,
            "status": "validated"
        }

    except SQLValidationError as exc:

        return {
            "allowed_tables": allowed_tables,
            "schema_text": schema_text,
            "validated_sql": None,
            "error": str(exc),
            "error_stage": "validation",
            "retryable": False,
            "status": "failed"
        }



async def execute_node(
    state: AgentState
) -> dict:

    validated_sql = state.get("validated_sql")

    if not validated_sql or state.get("status") != "validated":

        return {
            "execution": None,
            "error": "No validated SQL available",
            "error_stage": "execution",
            "retryable": False,
            "status": "failed"
        }

    try:

        start_time = time.perf_counter()

        result = await asyncio.to_thread(
            execute_sql,
            validated_sql
        )

        execution_ms = (
            time.perf_counter() - start_time
        ) * 1000

        execution = ExecutionResult(
            sql=validated_sql,
            columns=result["columns"],
            rows=serialize_rows(result["rows"]),
            row_count=result["row_count"],
            execution_ms=round(execution_ms, 2)
        )

        updates = {
            "execution": execution,
            "error": None,
            "error_stage": None,
            "retryable": False,
            "status": "completed"
        }

        generation = state.get("generation")

        if generation is not None:

            updates["generation"] = generation.model_copy(
                update={"validated": True}
            )

        return updates

    except SQLExecutionError as exc:

        retryable = exc.sqlstate in CORRECTABLE_ERRORS

        error = CORRECTABLE_ERRORS.get(
            exc.sqlstate,
            "Database query execution failed"
        )

        return {
            "execution": None,
            "error": error,
            "error_stage": "execution",
            "retryable": retryable,
            "status": "failed"
        }

async def correct_node(
    state: AgentState
) -> dict:

    retry_count = state.get("retry_count", 0)

    max_retries = state.get("max_retries", 2)

    conversation_history=state.get("conversation_history", "")

    if (
        not state.get("retryable")
        or retry_count >= max_retries
    ):

        return {
            "validated_sql": None,
            "execution": None,
            "retryable": False,
            "status": "failed"
        }

    retry_count += 1

    try:

        messages = correction_messages(
            question=state["question"],
            schema=state["schema_text"],
            sql=state["sql"],
            error=state["error"]
        )

        adapter = build_adapter()

        request = ModelRequest(
            model=adapter.config.model,
            messages=messages,
            temperature=adapter.config.temperature
        )

        start_time = time.perf_counter()

        response = await complete(
            adapter,
            request
        )

        model_ms = (
            time.perf_counter() - start_time
        ) * 1000

        parsed = parse_response(response.text)

        generation = GenerationResult(
            question=state["question"],
            sql=parsed.sql,
            explanation=parsed.explanation,
            provider=adapter.config.kind,
            model=response.model,
            usage=response.usage,
            model_ms=round(model_ms, 2),
            validated=False
        )

        if parsed.sql is None:

            return {
                "generation": generation,
                "sql": None,
                "validated_sql": None,
                "execution": None,
                "retry_count": retry_count,
                "error": "Unable to correct SQL",
                "error_stage": "generation",
                "retryable": False,
                "status": "failed"
            }

        return {
            "generation": generation,
            "sql": parsed.sql,
            "validated_sql": None,
            "execution": None,
            "retry_count": retry_count,
            "error": None,
            "error_stage": None,
            "retryable": False,
            "status": "generated"
        }

    except (ProviderError, SQLParsingError) as exc:

        return {
            "validated_sql": None,
            "execution": None,
            "retry_count": retry_count,
            "error": str(exc),
            "error_stage": "generation",
            "retryable": False,
            "status": "failed"
        }