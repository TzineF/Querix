import asyncio

from datetime import datetime, timezone

from backend.workers.celery_app import celery_app
from backend.agent.service import run_agent
from backend.api.schemas import QueryResponse


@celery_app.task(name="sqlagent.execute_query")
def execute_query_task(
    question: str,
    max_retries: int = 2
):

    result = asyncio.run(
        run_agent(
            question=question,
            max_retries=max_retries
        )
    )

    generation = result.get("generation")

    response = QueryResponse(
        question=question,
        status=result.get("status", "failed"),
        sql=result.get("sql"),
        explanation=(
            generation.explanation if generation else None
        ),
        provider=(
            generation.provider if generation else None
        ),
        model=(
            generation.model if generation else None
        ),
        retry_count=result.get("retry_count", 0),
        execution=result.get("execution"),
        error=result.get("error"),
        conversation_id=None
    )

    return response.model_dump(mode="json")


@celery_app.task(name="sqlagent.worker_health")
def worker_health():

    return {
        "status": "healthy",
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat()
    }