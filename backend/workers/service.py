from uuid import uuid4

from redis import Redis
from celery.result import AsyncResult

from backend.config import get_settings

from backend.workers.celery_app import celery_app
from backend.workers.tasks import execute_query_task

from backend.workers.schemas import (
    JobRequest,
    JobResponse,
    JobStatusResponse
)


settings = get_settings()


redis_client = Redis.from_url(
    settings.redis_url,
    decode_responses=True,
    socket_timeout=5,
    socket_connect_timeout=5
)


JOB_OWNER_TTL = 172800


def submit_job(
    request: JobRequest,
    user_id: str
) -> JobResponse:

    job_id = str(uuid4())

    owner_key = f"sqlagent:job:{job_id}:owner"

    redis_client.set(
        owner_key,
        user_id,
        ex=JOB_OWNER_TTL
    )

    try:

        execute_query_task.apply_async(
            kwargs={
                "question": request.question,
                "max_retries": request.max_retries,
                # The worker loads the credentials itself, so they are
                # never written to Redis.
                "user_id": user_id
            },
            task_id=job_id,
            countdown=request.delay_seconds
        )

    except Exception:

        redis_client.delete(owner_key)

        raise

    return JobResponse(
        job_id=job_id,
        status="PENDING"
    )


def get_job_status(
    job_id: str,
    user_id: str
) -> JobStatusResponse | None:

    owner_key = f"sqlagent:job:{job_id}:owner"

    owner = redis_client.get(owner_key)

    if owner is None or owner != user_id:

        return None

    task = AsyncResult(
        job_id,
        app=celery_app
    )

    result = None
    error = None

    if task.state == "SUCCESS":

        result = task.result

    elif task.state == "FAILURE":

        error = "Background task execution failed"

    return JobStatusResponse(
        job_id=job_id,
        status=task.state,
        result=result,
        error=error
    )