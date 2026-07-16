from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models import ForumPost, Comment, Doctor, ForumSummary
from app.schemas import (
    ForumPostOut, ForumPostCreate, CommentOut, CommentCreate, ForumSummaryOut,
)
from app.agents.embeddings import embed_text
from app.agents.content_understanding import classify_topics
from app.agents.moderation import score_toxicity, moderation_status_for_score
from app.dag_forum import get_or_generate_summary

router = APIRouter(prefix="/forum", tags=["Forum Assistant"])


def _post_to_out(post: ForumPost, db: Session) -> dict:
    author = db.query(Doctor).filter(Doctor.id == post.author_id).first()
    comment_count = db.query(Comment).filter(Comment.post_id == post.id).count()
    return {
        "id": post.id,
        "title": post.title,
        "body": post.body,
        "author_id": post.author_id,
        "author_name": author.name if author else "Unknown",
        "specialty_id": post.specialty_id,
        "tags": post.tags or [],
        "quality_score": post.quality_score,
        "toxicity_score": post.toxicity_score,
        "moderation_status": post.moderation_status.value if hasattr(post.moderation_status, "value") else post.moderation_status,
        "comment_count": comment_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
    }


@router.get("/posts", response_model=List[ForumPostOut])
def list_posts(specialty_id: str = None, db: Session = Depends(get_db)):
    q = db.query(ForumPost)
    if specialty_id:
        q = q.filter(ForumPost.specialty_id == specialty_id)
    posts = q.order_by(ForumPost.created_at.desc()).limit(100).all()
    return [_post_to_out(p, db) for p in posts]


@router.get("/posts/{post_id}", response_model=ForumPostOut)
def get_post(post_id: str, db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return _post_to_out(post, db)


@router.post("/posts", response_model=ForumPostOut)
def create_post(payload: ForumPostCreate, db: Session = Depends(get_db)):
    tags = payload.tags or classify_topics(payload.title + " " + payload.body)
    toxicity = score_toxicity(payload.body)
    post = ForumPost(
        title=payload.title,
        body=payload.body,
        author_id=payload.author_id,
        specialty_id=payload.specialty_id,
        tags=tags,
        toxicity_score=toxicity,
        moderation_status=moderation_status_for_score(toxicity),
        embedding=embed_text(payload.title + " " + payload.body),
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _post_to_out(post, db)


@router.get("/posts/{post_id}/comments", response_model=List[CommentOut])
def list_comments(post_id: str, db: Session = Depends(get_db)):
    comments = (
        db.query(Comment)
        .filter(Comment.post_id == post_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
    out = []
    for c in comments:
        author = db.query(Doctor).filter(Doctor.id == c.author_id).first()
        out.append({
            "id": c.id,
            "post_id": c.post_id,
            "author_id": c.author_id,
            "author_name": author.name if author else "Unknown",
            "body": c.body,
            "toxicity_score": c.toxicity_score,
            "moderation_status": c.moderation_status.value if hasattr(c.moderation_status, "value") else c.moderation_status,
            "created_at": c.created_at,
        })
    return out


@router.post("/posts/{post_id}/comments", response_model=CommentOut)
def add_comment(post_id: str, payload: CommentCreate, db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    toxicity = score_toxicity(payload.body)
    comment = Comment(
        post_id=post_id,
        author_id=payload.author_id,
        body=payload.body,
        toxicity_score=toxicity,
        moderation_status=moderation_status_for_score(toxicity),
    )
    db.add(comment)
    post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(comment)

    author = db.query(Doctor).filter(Doctor.id == comment.author_id).first()
    return {
        "id": comment.id,
        "post_id": comment.post_id,
        "author_id": comment.author_id,
        "author_name": author.name if author else "Unknown",
        "body": comment.body,
        "toxicity_score": comment.toxicity_score,
        "moderation_status": comment.moderation_status.value if hasattr(comment.moderation_status, "value") else comment.moderation_status,
        "created_at": comment.created_at,
    }


@router.get("/posts/{post_id}/summary", response_model=ForumSummaryOut)
def get_summary(post_id: str, db: Session = Depends(get_db)):
    """Forum Assistant: get-or-generate the AI summary (US-1..US-4).
    Cheap to call repeatedly - regenerates only when stale (see
    app/agents/summarizer.py::needs_refresh)."""
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    result = get_or_generate_summary(post_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
