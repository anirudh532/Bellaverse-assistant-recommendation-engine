from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import (
    Interaction, InteractionType, ContentType, RecommendationLog,
    ModerationFlag, ModerationStatus, ForumPost, Comment,
)
from app.schemas import PostAnalyticsOut, ModerationFlagOut

router = APIRouter(prefix="/admin", tags=["Governance & Analytics"])


@router.get("/analytics/posts/{post_id}", response_model=PostAnalyticsOut)
def post_analytics(post_id: str, db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    interactions = (
        db.query(Interaction)
        .filter(Interaction.content_type == ContentType.forum_post, Interaction.content_id == post_id)
        .all()
    )
    view_count = sum(1 for i in interactions if i.interaction_type == InteractionType.view)
    like_count = sum(1 for i in interactions if i.interaction_type == InteractionType.like)
    save_count = sum(1 for i in interactions if i.interaction_type == InteractionType.save)
    comment_count = db.query(Comment).filter(Comment.post_id == post_id).count()

    rec_logs = (
        db.query(RecommendationLog)
        .filter(RecommendationLog.content_type == ContentType.forum_post, RecommendationLog.content_id == post_id)
        .all()
    )
    recommended_count = len(rec_logs)
    avg_score = round(sum(r.final_score for r in rec_logs) / recommended_count, 4) if recommended_count else 0.0

    return {
        "post_id": post_id,
        "view_count": view_count,
        "like_count": like_count,
        "save_count": save_count,
        "comment_count": comment_count,
        "recommended_count": recommended_count,
        "avg_recommendation_score": avg_score,
    }


@router.get("/moderation/queue", response_model=List[ModerationFlagOut])
def moderation_queue(db: Session = Depends(get_db)):
    flags = (
        db.query(ModerationFlag)
        .filter(ModerationFlag.status == ModerationStatus.pending_review)
        .order_by(ModerationFlag.created_at.desc())
        .all()
    )
    return flags


@router.post("/moderation/{flag_id}/resolve")
def resolve_flag(flag_id: str, db: Session = Depends(get_db)):
    flag = db.query(ModerationFlag).filter(ModerationFlag.id == flag_id).first()
    if not flag:
        raise HTTPException(status_code=404, detail="Flag not found")
    flag.status = ModerationStatus.reviewed
    db.commit()
    return {"status": "resolved"}
