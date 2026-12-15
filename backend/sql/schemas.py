from pydantic import BaseModel, ConfigDict, Field

from backend.providers.types import Usage


class SQLGeneration(BaseModel):

    model_config = ConfigDict(extra="forbid")

    sql: str | None

    explanation: str = Field(min_length=1)




class GenerationResult(BaseModel):

    question: str

    sql: str | None

    explanation: str

    provider: str

    model: str

    usage: Usage

    model_ms: float

    validated: bool = False


from typing import Any


class ExecutionResult(BaseModel):

    sql: str

    columns: list[str]

    rows: list[dict[str, Any]]

    row_count: int

    execution_ms: float


class QueryResult(BaseModel):

    generation: GenerationResult

    execution: ExecutionResult | None = None