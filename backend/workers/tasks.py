import asyncio

from datetime import datetime, timezone

from backend.workers.celery_app import celery_app
from backend.agent.service import run_agent
from backend.api.schemas import QueryResponse
from backend.connections.service import load_target
from backend.connections.target import use_target
from backend.database.session import AsyncSessionLocal, engine


async def run_for_user(
    question: str,
    max_retries: int,
    user_id: str
):

    try:
        async with AsyncSessionLocal() as db:
            target = await load_target(db, user_id)

    finally:
        # Each task has its own event loop, and pooled asyncpg
        # connections cannot be reused across loops.
        await engine.dispose()

    with use_target(target):
        return await run_agent(
            question=question,
            max_retries=max_retries
        )


@celery_app.task(name="sqlagent.execute_query")
def execute_query_task(
    question: str,
    user_id: str,
    max_retries: int = 2
):

    result = asyncio.run(
        run_for_user(
            question=question,
            max_retries=max_retries,
            user_id=user_id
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