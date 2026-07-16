from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Doctor, ContentType
from app.schemas import RecommendationItem, RecommendationFeedbackIn
from app.dag_recommend import get_recommendations
from app.agents.recommender import record_feedback_signal
from app.models import RecommendationFeedback, FeedbackType

router = APIRouter(prefix="/recommendations", tags=["Recommendation Engine"])


@router.get("/{doctor_id}", response_model=List[RecommendationItem])
def get_feed(doctor_id: str, top_k: int = 10, db: Session = Depends(get_db)):
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return get_recommendations(doctor_id, top_k=top_k)


@router.post("/feedback")
def submit_feedback(payload: RecommendationFeedbackIn, db: Session = Depends(get_db)):
    """Area F: explicit 'more/less like this' feedback loop. Feeds both an
    immediate content_type table row (for the analytics panel) and an
    Interaction row (so the next ML training run learns from it)."""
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
    return {"status": "ok"}
