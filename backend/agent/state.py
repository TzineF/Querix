from typing import TypedDict, Literal, Any

from backend.sql.schemas import GenerationResult
from backend.sql.schemas import ExecutionResult


class AgentState(TypedDict, total=False):

    question: str

    generation: GenerationResult

    sql: str | None

    validated_sql: str | None

    allowed_tables: set[str]

    schema_text: str

    execution: ExecutionResult | None

    error: str | None

    error_stage: Literal[
        "generation",
        "validation",
        "execution"
    ] | None

    retryable: bool

    retry_count: int

    max_retries: int

    status: Literal[
        "pending",
        "generated",
        "validated",
        "completed",
        "failed"
    ]

    conversation_history: str