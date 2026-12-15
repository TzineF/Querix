import asyncio
import time

from backend.schema.service import load_schema
from backend.schema.prompt import render_schema

from backend.sql.prompt import generate_messages
from backend.sql.parser import parse_response
from backend.sql.schemas import GenerationResult
from backend.sql.schemas import QueryResult


from backend.config import get_settings

from backend.sql.validator import (
    build_allowed_tables,
    validate_query
)

from backend.sql.executor import execute_sql

from backend.sql.serializer import serialize_rows

from backend.sql.schemas import ExecutionResult

from backend.providers.gateway import (
    build_adapter,
    complete
)

from backend.providers.types import ModelRequest


async def generate_sql(
    question: str,
    conversation_history: str = ""
) -> GenerationResult:

    question = question.strip()

    if not question:

        raise ValueError("Question cannot be empty")

    tables = await asyncio.to_thread(load_schema)

    schema = render_schema(tables)

    messages = generate_messages(
        question=question,
        schema=schema,
        conversation_history=conversation_history
    )

    adapter = build_adapter()

    request = ModelRequest(
        model=adapter.config.model,
        temperature=adapter.config.temperature,
        messages=messages
    )

    start_time = time.perf_counter()

    response = await complete(adapter, request)

    model_ms = (
        time.perf_counter() - start_time
    ) * 1000

    parsed = parse_response(response.text)

    return GenerationResult(
        question=question,
        sql=parsed.sql,
        explanation=parsed.explanation,
        provider=adapter.config.kind,
        model=response.model,
        usage=response.usage,
        model_ms=round(model_ms, 2),
        validated=False
    )

async def run_sql(sql: str) -> ExecutionResult:

    settings = get_settings()

    tables = await asyncio.to_thread(load_schema)

    allowed_tables = build_allowed_tables(tables)

    statement = validate_query(
        sql=sql,
        allowed_tables=allowed_tables,
        max_rows=settings.sql_max_rows
    )

    final_sql = statement.sql(dialect="postgres")

    start_time = time.perf_counter()

    result = await asyncio.to_thread(
        execute_sql,
        final_sql
    )

    execution_ms = (
        time.perf_counter() - start_time
    ) * 1000

    return ExecutionResult(
        sql=final_sql,
        columns=result["columns"],
        rows=serialize_rows(result["rows"]),
        row_count=result["row_count"],
        execution_ms=round(execution_ms, 2)
    )


async def ask_database(
    question: str
) -> QueryResult:

    generation = await generate_sql(question)

    if generation.sql is None:

        return QueryResult(
            generation=generation,
            execution=None
        )

    execution = await run_sql(generation.sql)

    generation.validated = True

    return QueryResult(
        generation=generation,
        execution=execution
    )