"""
Read access to recommendable content that isn't a forum post (articles,
clinical cases), plus a generic interaction/view-tracking endpoint.

Without this router the recommendation feed could point at articles and
clinical cases that had nowhere to actually be opened, and nothing in the
app ever wrote a real Interaction row - meaning admin analytics and the ML
ranker's training data would only ever reflect seed data, never real usage.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import Article, ClinicalCase, Interaction, ContentType, InteractionType
from app.schemas import ArticleOut, ClinicalCaseOut, InteractionIn

router = APIRouter(prefix="/content", tags=["Content"])

_ENGAGEMENT_WEIGHTS = {"view": 0.2, "click": 0.4, "like": 1.0, "save": 1.5, "comment": 1.2, "share": 1.3}


@router.get("/articles", response_model=List[ArticleOut])
def list_articles(specialty_id: str = None, db: Session = Depends(get_db)):
    q = db.query(Article)
    if specialty_id:
        q = q.filter(Article.specialty_id == specialty_id)
    return q.order_by(Article.published_at.desc()).limit(100).all()


@router.get("/articles/{article_id}", response_model=ArticleOut)
def get_article(article_id: str, db: Session = Depends(get_db)):
    article = db.query(Article).filter(Article.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@router.get("/clinical-cases", response_model=List[ClinicalCaseOut])
def list_clinical_cases(specialty_id: str = None, db: Session = Depends(get_db)):
    q = db.query(ClinicalCase)
    if specialty_id:
        q = q.filter(ClinicalCase.specialty_id == specialty_id)
    return q.order_by(ClinicalCase.published_at.desc()).limit(100).all()


@router.get("/clinical-cases/{case_id}", response_model=ClinicalCaseOut)
def get_clinical_case(case_id: str, db: Session = Depends(get_db)):
    case = db.query(ClinicalCase).filter(ClinicalCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Clinical case not found")
    return case


@router.post("/interactions")
def record_interaction(payload: InteractionIn, db: Session = Depends(get_db)):
    """Fire-and-forget engagement tracking called by the frontend on view.
    Feeds Area A (behavioral signals) - both admin analytics and the next
    ML ranker training run pick these up alongside seed-generated data."""
    try:
        content_type = ContentType(payload.content_type)
        interaction_type = InteractionType(payload.interaction_type)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid content_type or interaction_type")

    db.add(Interaction(
        doctor_id=payload.doctor_id,
        content_type=content_type,
        content_id=payload.content_id,
        interaction_type=interaction_type,
        weight=_ENGAGEMENT_WEIGHTS.get(payload.interaction_type, 1.0),
    ))
    db.commit()

    # Engagement is behavioural signal - emit an event so the feed gets
    # rebuilt in the background. Coalesced, so rapid view events collapse
    # into a single recompute.
    from app.tasks import enqueue_feed_recompute
    enqueue_feed_recompute(payload.doctor_id, reason=f"interaction:{payload.interaction_type}")

    return {"status": "ok"}
