from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Doctor, ContentType, PrecomputedFeed, RecommendationFeedback, FeedbackType
from app.schemas import RecommendationItem, RecommendationFeedbackIn, FeedStatusOut
from app.agents.recommender import record_feedback_signal
from app.tasks import enqueue_feed_recompute, recompute_now

router = APIRouter(prefix="/recommendations", tags=["Recommendation Engine"])


@router.get("/{doctor_id}", response_model=List[RecommendationItem])
def get_feed(doctor_id: str, top_k: int = 10, db: Session = Depends(get_db)):
    """Serve the doctor's PRECOMPUTED feed (real recsys pattern - no scoring
    on the request path). On a cold start (no feed materialized yet) we
    compute once synchronously and store it, so first load still works."""
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    feed = db.get(PrecomputedFeed, doctor_id)
    if feed is None or not feed.items:
        # Cold start: materialize synchronously this once, then subsequent
        # updates happen in the background via emitted events.
        recompute_now(doctor_id, reason="cold_start")
        feed = db.get(PrecomputedFeed, doctor_id)

    items = (feed.items if feed else []) or []
    return items[:top_k]


@router.get("/{doctor_id}/status", response_model=FeedStatusOut)
def feed_status(doctor_id: str, db: Session = Depends(get_db)):
    """Lets the UI show when a feed is being refreshed after an action
    (profile edit, feedback, engagement) - status is 'stale'/'pending' while
    the background worker is rebuilding it, 'ready' once done."""
    feed = db.get(PrecomputedFeed, doctor_id)
    if feed is None:
        return {"status": "empty", "reason": "", "generated_at": None}
    return {"status": feed.status, "reason": feed.reason, "generated_at": feed.generated_at}


@router.post("/feedback")
def submit_feedback(payload: RecommendationFeedbackIn, db: Session = Depends(get_db)):
    """Area F: explicit 'more/less like this' feedback loop. Feeds both an
    immediate content_type table row (for the analytics panel) and an
    Interaction row (so the next ML training run learns from it), then emits
    an event to rebuild the feed in the background."""
    try:
        content_type = ContentType(payload.content_type)
        feedback_type = FeedbackType(payload.feedback)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid content_type or feedback value")

    fb = RecommendationFeedback(
        doctor_id=payload.doctor_id,
        content_type=content_type,
        content_id=payload.content_id,
        feedback=feedback_type,
    )
    db.add(fb)

    record_feedback_signal(
        db, payload.doctor_id, content_type, payload.content_id,
        positive=(feedback_type == FeedbackType.more_like_this),
    )
    db.commit()

    enqueue_feed_recompute(payload.doctor_id, reason="feedback")
    return {"status": "ok"}
