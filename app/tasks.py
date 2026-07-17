"""
Event-driven feed recompute - dispatch layer.

User actions call `enqueue_feed_recompute(doctor_id, reason)`. Depending on
FEED_TASK_MODE and broker availability, the job is dispatched to:

  * Celery over Redis  (production / docker) - real distributed task queue
  * an in-process thread worker (fallback)   - no broker needed for local dev
  * synchronously inline (debug only)

The pure recompute logic lives in `_recompute` and is shared by both the
Celery task (app/celery_app.py) and the thread fallback, so behaviour is
identical whichever transport runs it.
"""
import queue
import socket
import threading
import logging
import time
from datetime import datetime
from urllib.parse import urlparse

from app.config import settings

logger = logging.getLogger(__name__)

# Cache broker reachability so we don't TCP-probe on every single event.
_broker_probe = {"ok": False, "checked_at": 0.0}
_BROKER_PROBE_TTL = 10.0  # seconds


def _broker_reachable() -> bool:
    """Fast, cached TCP probe of the Redis broker. Avoids Celery's slow
    connection-retry loop on the hot enqueue path when no broker is running."""
    now = time.time()
    if now - _broker_probe["checked_at"] < _BROKER_PROBE_TTL:
        return _broker_probe["ok"]

    parsed = urlparse(settings.CELERY_BROKER_URL)
    host = parsed.hostname or "localhost"
    port = parsed.port or 6379
    ok = False
    try:
        with socket.create_connection((host, port), timeout=0.5):
            ok = True
    except OSError:
        ok = False

    _broker_probe.update(ok=ok, checked_at=now)
    return ok

_task_queue: "queue.Queue" = queue.Queue()
_pending_lock = threading.Lock()
_pending_doctors: set = set()
_worker_started = False
_worker_lock = threading.Lock()

FEED_TOP_K = 12


# --------------------------------------------------------------------------
# Pure recompute logic (shared by Celery task + thread fallback)
# --------------------------------------------------------------------------

def _recompute(doctor_id: str, reason: str) -> None:
    """Run the recommendation pipeline and materialize the result into the
    precomputed_feeds table."""
    from app.database import session_scope
    from app.models import PrecomputedFeed
    from app.dag_recommend import get_recommendations

    items = get_recommendations(doctor_id, top_k=FEED_TOP_K)
    with session_scope() as db:
        pf = db.get(PrecomputedFeed, doctor_id)
        if pf is None:
            pf = PrecomputedFeed(doctor_id=doctor_id)
            db.add(pf)
        pf.items = items
        pf.status = "ready"
        pf.reason = reason
        pf.generated_at = datetime.utcnow()


def _mark_stale(doctor_id: str, reason: str) -> None:
    from app.database import session_scope
    from app.models import PrecomputedFeed
    try:
        with session_scope() as db:
            pf = db.get(PrecomputedFeed, doctor_id)
            if pf is not None:
                pf.status = "stale"
                pf.reason = reason
    except Exception:
        logger.debug("could not mark feed stale for %s", doctor_id, exc_info=True)


def recompute_now(doctor_id: str, reason: str = "cold_start") -> None:
    """Synchronous compute + store. Used for cold starts (first request for a
    doctor) and during seeding, where feeds must be ready immediately."""
    _recompute(doctor_id, reason)


# --------------------------------------------------------------------------
# Dispatch
# --------------------------------------------------------------------------

def enqueue_feed_recompute(doctor_id: str, reason: str = "") -> None:
    """Event handler: mark the feed stale, then dispatch a background
    recompute via the configured transport."""
    if not doctor_id:
        return

    _mark_stale(doctor_id, reason)

    mode = (settings.FEED_TASK_MODE or "auto").lower()

    if mode == "sync":
        _recompute(doctor_id, reason)
        return

    if mode in ("auto", "celery"):
        if _dispatch_celery(doctor_id, reason):
            return
        if mode == "celery":
            # Explicitly asked for Celery but broker is down - surface via logs
            # and still fall back so the demo keeps working.
            logger.warning("Celery broker unreachable; falling back to thread worker")

    _dispatch_thread(doctor_id, reason)


def _dispatch_celery(doctor_id: str, reason: str) -> bool:
    """Try to publish to Celery/Redis. Returns True on success, False if the
    broker is unreachable (so the caller can fall back). A fast cached TCP
    probe short-circuits the slow Celery connection-retry path."""
    if not _broker_reachable():
        return False
    try:
        from app.celery_app import recompute_feed_task
        recompute_feed_task.delay(doctor_id, reason)
        return True
    except Exception as exc:
        logger.info("Celery dispatch failed (%s); using fallback", type(exc).__name__)
        _broker_probe.update(ok=False, checked_at=time.time())
        return False


# --------------------------------------------------------------------------
# In-process thread worker (fallback transport - no broker required)
# --------------------------------------------------------------------------

def _dispatch_thread(doctor_id: str, reason: str) -> None:
    start_worker()
    with _pending_lock:
        if doctor_id in _pending_doctors:
            return  # coalesce - already queued
        _pending_doctors.add(doctor_id)
    _task_queue.put((doctor_id, reason))


def _worker_loop() -> None:
    while True:
        doctor_id, reason = _task_queue.get()
        try:
            _recompute(doctor_id, reason)
        except Exception:
            logger.exception("feed recompute failed for %s", doctor_id)
        finally:
            with _pending_lock:
                _pending_doctors.discard(doctor_id)
            _task_queue.task_done()


def start_worker() -> None:
    """Idempotently start the in-process fallback worker thread."""
    global _worker_started
    if _worker_started:
        return
    with _worker_lock:
        if _worker_started:
            return
        thread = threading.Thread(target=_worker_loop, daemon=True, name="feed-precompute-worker")
        thread.start()
        _worker_started = True
        logger.info("in-process feed pre-compute worker started (fallback)")
