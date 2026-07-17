from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from sqlalchemy import func

from app.database import get_db
from app.models import ForumPost, Comment, CommentLike, Doctor, ForumSummary
from app.schemas import (
    ForumPostOut, ForumPostCreate, CommentOut, CommentCreate, CommentLikeToggle, ForumSummaryOut,
)
from app.agents.embeddings import embed_text
from app.agents.content_understanding import classify_topics
from app.agents.moderation import score_toxicity, moderation_status_for_score
from app.dag_forum import get_or_generate_summary
from app.text_utils import truncate_title, truncate_body, truncate_comment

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
    title = truncate_title(payload.title)
    body = truncate_body(payload.body)
    tags = payload.tags or classify_topics(title + " " + body)
    toxicity = score_toxicity(body)
    post = ForumPost(
        title=title,
        body=body,
        author_id=payload.author_id,
        specialty_id=payload.specialty_id,
        tags=tags,
        toxicity_score=toxicity,
        moderation_status=moderation_status_for_score(toxicity),
        embedding=embed_text(title + " " + body),
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return _post_to_out(post, db)


def _comment_to_out(c: Comment, authors: dict, like_counts: dict, my_likes: set) -> dict:
    author = authors.get(c.author_id)
    return {
        "id": c.id,
        "post_id": c.post_id,
        "author_id": c.author_id,
        "author_name": author.name if author else "Unknown",
        "author_avatar_seed": author.avatar_seed if author else None,
        "parent_comment_id": c.parent_comment_id,
        "body": c.body,
        "toxicity_score": c.toxicity_score,
        "moderation_status": c.moderation_status.value if hasattr(c.moderation_status, "value") else c.moderation_status,
        "like_count": like_counts.get(c.id, 0),
        "liked_by_me": c.id in my_likes,
        "created_at": c.created_at,
    }


@router.get("/posts/{post_id}/comments", response_model=List[CommentOut])
def list_comments(post_id: str, doctor_id: str = None, db: Session = Depends(get_db)):
    """Returns a FLAT list, oldest first, each carrying parent_comment_id -
    the frontend builds the nested Reddit-style tree client-side. Pass
    ?doctor_id=... to also get liked_by_me for the current viewer."""
    comments = (
        db.query(Comment)
        .filter(Comment.post_id == post_id)
        .order_by(Comment.created_at.asc())
        .all()
    )
    if not comments:
        return []

    comment_ids = [c.id for c in comments]
    author_ids = {c.author_id for c in comments}
    authors = {d.id: d for d in db.query(Doctor).filter(Doctor.id.in_(author_ids)).all()}

    like_rows = (
        db.query(CommentLike.comment_id, func.count(CommentLike.id))
        .filter(CommentLike.comment_id.in_(comment_ids))
        .group_by(CommentLike.comment_id)
        .all()
    )
    like_counts = {comment_id: count for comment_id, count in like_rows}

    my_likes = set()
    if doctor_id:
        my_likes = {
            row[0] for row in db.query(CommentLike.comment_id)
            .filter(CommentLike.comment_id.in_(comment_ids), CommentLike.doctor_id == doctor_id)
            .all()
        }

    return [_comment_to_out(c, authors, like_counts, my_likes) for c in comments]


@router.post("/posts/{post_id}/comments", response_model=CommentOut)
def add_comment(post_id: str, payload: CommentCreate, db: Session = Depends(get_db)):
    post = db.query(ForumPost).filter(ForumPost.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    if payload.parent_comment_id:
        parent = db.query(Comment).filter(Comment.id == payload.parent_comment_id, Comment.post_id == post_id).first()
        if not parent:
            raise HTTPException(status_code=404, detail="Parent comment not found")

    body = truncate_comment(payload.body)
    toxicity = score_toxicity(body)
    comment = Comment(
        post_id=post_id,
        author_id=payload.author_id,
        parent_comment_id=payload.parent_comment_id,
        body=body,
        toxicity_score=toxicity,
        moderation_status=moderation_status_for_score(toxicity),
    )
    db.add(comment)
    post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(comment)

    author = db.query(Doctor).filter(Doctor.id == comment.author_id).first()
    return _comment_to_out(comment, {author.id: author} if author else {}, {}, set())


@router.post("/comments/{comment_id}/like", response_model=dict)
def toggle_comment_like(comment_id: str, payload: CommentLikeToggle, db: Session = Depends(get_db)):
    """Toggle a doctor's like on a comment (Reddit/Substack-style upvote)."""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    existing = (
        db.query(CommentLike)
        .filter(CommentLike.comment_id == comment_id, CommentLike.doctor_id == payload.doctor_id)
        .first()
    )
    if existing:
        db.delete(existing)
        liked = False
    else:
        db.add(CommentLike(comment_id=comment_id, doctor_id=payload.doctor_id))
        liked = True
    db.commit()

    like_count = db.query(CommentLike).filter(CommentLike.comment_id == comment_id).count()
    return {"comment_id": comment_id, "liked_by_me": liked, "like_count": like_count}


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
