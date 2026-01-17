from celery import Celery
from celery.schedules import crontab
from src.core.config import settings

celery_app = Celery(
    "worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "recalculate-daily-stats": {
            "task": "src.tasks.stats_tasks.recalculate_daily_stats",
            "schedule": crontab(hour=1, minute=0),
        },
    },
)
