"""
Celery application - the production transport for the event-driven feed
recompute.

User actions emit events (app/routers/*) -> enqueue_feed_recompute
(app/tasks.py) publishes a job to Redis -> a Celery worker runs
`recompute_feed_task` off the request path -> the materialized feed lands in
the precomputed_feeds table -> the API just reads it.

Run the pieces:
    celery -A app.celery_app.celery_app worker --loglevel=info
    celery -A app.celery_app.celery_app beat   --loglevel=info   # periodic refresh

If no Redis broker is reachable, app/tasks.py falls back to an in-process
thread worker automatically, so local dev needs no broker.
"""
from celery import Celery
from celery.schedules import crontab  # noqa: F401 (available for custom schedules)

from app.config import settings

celery_app = Celery(
    "bellaverse",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    task_default_queue="feeds",
    # Fail fast if the broker is down so the enqueue path can fall back to the
    # in-process thread worker instead of hanging on connection retries.
    broker_connection_retry_on_startup=False,
    broker_connection_max_retries=0,
    task_publish_retry=False,
    broker_transport_options={"socket_timeout": 1, "socket_connect_timeout": 1},
    result_expires=3600,
)

# Periodic maintenance (only runs if you start `celery beat`): retrain the
# ranker on accumulated interactions/feedback and refresh every doctor's feed.
celery_app.conf.beat_schedule = {
    "retrain-and-refresh-feeds": {
        "task": "feeds.retrain_and_refresh",
        "schedule": settings.PERIODIC_REFRESH_MINUTES * 60.0,
    },
}


@celery_app.task(name="feeds.recompute", bind=True, max_retries=2, default_retry_delay=5)
def recompute_feed_task(self, doctor_id: str, reason: str = ""):
    """Rebuild one doctor's feed. Thin Celery wrapper over the pure function
    in app/tasks.py so the same logic is shared with the thread fallback."""
    from app.tasks import _recompute
    try:
        _recompute(doctor_id, reason)
    except Exception as exc:  # pragma: no cover - retry transient failures
        raise self.retry(exc=exc)
    return {"doctor_id": doctor_id, "reason": reason, "status": "ready"}


@celery_app.task(name="feeds.retrain_and_refresh")
def retrain_and_refresh_task():
    """Periodic (Beat) job: retrain the ML ranker on all accumulated signal,
    then refresh every doctor's precomputed feed. This is the 'the model gets
    smarter over time' loop - real usage flows into the next ranker."""
    from app.database import session_scope
    from app.models import Doctor
    from app.seed.generate import _train_ranker
    from app.tasks import _recompute

    with session_scope() as db:
        metrics = _train_ranker(db)
        doctor_ids = [d.id for d in db.query(Doctor).all()]

    for doctor_id in doctor_ids:
        try:
            _recompute(doctor_id, reason="periodic_refresh")
        except Exception:
            pass
    return {"retrained": metrics.get("model_type"), "feeds_refreshed": len(doctor_ids)}
