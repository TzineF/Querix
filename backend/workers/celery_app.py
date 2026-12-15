from celery import Celery

from backend.config import get_settings


settings = get_settings()


celery_app = Celery(
    "sqlagent",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["backend.workers.tasks"]
)


celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    result_expires=86400,
    broker_connection_retry_on_startup=True,
    worker_prefetch_multiplier=1
)


celery_app.conf.beat_schedule = {
    "worker-health-check": {
        "task": "sqlagent.worker_health",
        "schedule": 300.0
    }
}