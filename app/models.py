"""
Domain models for the Bellaverse AI-3 Forum Assistant & Recommendation Engine.

Covers:
- Doctors (profile & preferences)              -> Area B
- Forum posts / comments / summaries            -> Area G (Forum Assistant)
- Articles / clinical cases                     -> recommendable content
- Interactions / feedback / moderation / logs   -> Area A, D, E, F
"""
import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Column, String, Text, ForeignKey, DateTime, Float, Integer,
    Enum as SAEnum, ARRAY, JSON, Boolean,
)
from sqlalchemy.orm import relationship, backref
from pgvector.sqlalchemy import Vector

from app.database import Base
from app.config import settings


def gen_uuid():
    return str(uuid.uuid4())


class ContentType(str, enum.Enum):
    forum_post = "forum_post"
    article = "article"
    clinical_case = "clinical_case"


class InteractionType(str, enum.Enum):
    view = "view"
    click = "click"
    like = "like"
    save = "save"
    comment = "comment"
    share = "share"


class FeedbackType(str, enum.Enum):
    more_like_this = "more_like_this"
    less_like_this = "less_like_this"


class ModerationStatus(str, enum.Enum):
    clear = "clear"
    pending_review = "pending_review"
    reviewed = "reviewed"


class Specialty(Base):
    __tablename__ = "specialties"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, default="")

    doctors = relationship("Doctor", back_populates="specialty")


class Doctor(Base):
    __tablename__ = "doctors"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    practice_type = Column(String, default="solo_clinic")  # solo_clinic, group_practice, hospital
    registration_no = Column(String, default="")
    years_experience = Column(Integer, default=0)
    specialty_id = Column(String, ForeignKey("specialties.id"))

    # Declared preferences (Area B)
    interests = Column(ARRAY(String), default=list)               # declared topic interests/tags
    content_preferences = Column(ARRAY(String), default=list)      # e.g. ["clinical_case", "article"]

    # Authority signal used by the scoring formula (w5)
    authority_score = Column(Float, default=0.5)

    avatar_seed = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    specialty = relationship("Specialty", back_populates="doctors")
    posts = relationship("ForumPost", back_populates="author")
    comments = relationship("Comment", back_populates="author")


class ForumPost(Base):
    __tablename__ = "forum_posts"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    author_id = Column(String, ForeignKey("doctors.id"))
    specialty_id = Column(String, ForeignKey("specialties.id"))
    tags = Column(ARRAY(String), default=list)

    embedding = Column(Vector(settings.EMBEDDING_DIM), nullable=True)

    quality_score = Column(Float, default=0.5)     # Area C: content quality scoring
    toxicity_score = Column(Float, default=0.0)     # Area C: toxicity scoring
    moderation_status = Column(SAEnum(ModerationStatus), default=ModerationStatus.clear)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    author = relationship("Doctor", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    summary = relationship("ForumSummary", back_populates="post", uselist=False, cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"

    id = Column(String, primary_key=True, default=gen_uuid)
    post_id = Column(String, ForeignKey("forum_posts.id"))
    author_id = Column(String, ForeignKey("doctors.id"))
    parent_comment_id = Column(String, ForeignKey("comments.id"), nullable=True)  # Reddit-style nested replies
    body = Column(Text, nullable=False)

    toxicity_score = Column(Float, default=0.0)
    moderation_status = Column(SAEnum(ModerationStatus), default=ModerationStatus.clear)

    created_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("ForumPost", back_populates="comments")
    author = relationship("Doctor", back_populates="comments")
    # Self-referential adjacency list for Reddit-style nested replies.
    replies = relationship("Comment", backref=backref("parent", remote_side=[id]))
    likes = relationship("CommentLike", back_populates="comment", cascade="all, delete-orphan")


class CommentLike(Base):
    """Lightweight like/upvote on a comment - doctor_id + comment_id unique
    pair enforced at the application layer (toggle endpoint), not a DB
    constraint, to keep the PoC schema simple."""
    __tablename__ = "comment_likes"

    id = Column(String, primary_key=True, default=gen_uuid)
    comment_id = Column(String, ForeignKey("comments.id"))
    doctor_id = Column(String, ForeignKey("doctors.id"))
    created_at = Column(DateTime, default=datetime.utcnow)

    comment = relationship("Comment", back_populates="likes")


class ForumSummary(Base):
    """
    Cached AI summary for a forum post (Forum Assistant, US-1..US-4).
    Regenerated only when content_hash changes materially (freshness logic
    lives in app/agents/summarizer.py) - not on every single comment.
    """
    __tablename__ = "forum_summaries"

    id = Column(String, primary_key=True, default=gen_uuid)
    post_id = Column(String, ForeignKey("forum_posts.id"), unique=True)

    summary_text = Column(Text, default="")
    key_takeaways = Column(JSON, default=list)          # list[str]
    consensus = Column(Text, default="")
    differing_viewpoints = Column(JSON, default=list)    # list[{"viewpoint": str, "supporters": int}]

    content_hash = Column(String, default="")             # hash of post+comments at generation time
    comment_count_at_generation = Column(Integer, default=0)
    model_used = Column(String, default="")
    is_llm_generated = Column(Boolean, default=False)      # False => extractive fallback (no API key)

    generated_at = Column(DateTime, default=datetime.utcnow)

    post = relationship("ForumPost", back_populates="summary")


class Article(Base):
    __tablename__ = "articles"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(String, nullable=False)
    body = Column(Text, nullable=False)
    specialty_id = Column(String, ForeignKey("specialties.id"))
    tags = Column(ARRAY(String), default=list)
    source = Column(String, default="Bellaverse Editorial")

    embedding = Column(Vector(settings.EMBEDDING_DIM), nullable=True)
    quality_score = Column(Float, default=0.7)

    published_at = Column(DateTime, default=datetime.utcnow)


class ClinicalCase(Base):
    __tablename__ = "clinical_cases"

    id = Column(String, primary_key=True, default=gen_uuid)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    specialty_id = Column(String, ForeignKey("specialties.id"))
    tags = Column(ARRAY(String), default=list)
    outcome_summary = Column(Text, default="")

    embedding = Column(Vector(settings.EMBEDDING_DIM), nullable=True)
    quality_score = Column(Float, default=0.7)

    published_at = Column(DateTime, default=datetime.utcnow)


class Interaction(Base):
    """Area A: raw behavioral event/signal used for behavioral_relevance + ML training."""
    __tablename__ = "interactions"

    id = Column(String, primary_key=True, default=gen_uuid)
    doctor_id = Column(String, ForeignKey("doctors.id"))
    content_type = Column(SAEnum(ContentType), nullable=False)
    content_id = Column(String, nullable=False)
    interaction_type = Column(SAEnum(InteractionType), nullable=False)
    weight = Column(Float, default=1.0)   # e.g. save > like > view
    created_at = Column(DateTime, default=datetime.utcnow)


class RecommendationFeedback(Base):
    """Area F: explicit feedback loop ('more/less like this')."""
    __tablename__ = "recommendation_feedback"

    id = Column(String, primary_key=True, default=gen_uuid)
    doctor_id = Column(String, ForeignKey("doctors.id"))
    content_type = Column(SAEnum(ContentType), nullable=False)
    content_id = Column(String, nullable=False)
    feedback = Column(SAEnum(FeedbackType), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class ModerationFlag(Base):
    """Area F: moderation hook - down-rank, never auto-remove; routes to human review."""
    __tablename__ = "moderation_flags"

    id = Column(String, primary_key=True, default=gen_uuid)
    content_type = Column(SAEnum(ContentType), nullable=False)
    content_id = Column(String, nullable=False)
    reason = Column(String, default="")
    toxicity_score = Column(Float, default=0.0)
    status = Column(SAEnum(ModerationStatus), default=ModerationStatus.pending_review)
    created_at = Column(DateTime, default=datetime.utcnow)


class RecommendationLog(Base):
    """Area E: per-doctor recommendation history, used for the analytics panel
    and explainability ('why recommended')."""
    __tablename__ = "recommendation_logs"

    id = Column(String, primary_key=True, default=gen_uuid)
    doctor_id = Column(String, ForeignKey("doctors.id"))
    content_type = Column(SAEnum(ContentType), nullable=False)
    content_id = Column(String, nullable=False)
    rank = Column(Integer, default=0)
    final_score = Column(Float, default=0.0)
    rules_score = Column(Float, default=0.0)
    ml_score = Column(Float, default=0.0)
    score_breakdown = Column(JSON, default=dict)   # per-factor contributions
    explanation = Column(Text, default="")          # human-readable "why recommended"
    generated_at = Column(DateTime, default=datetime.utcnow)


class PrecomputedFeed(Base):
    """Materialized per-doctor recommendation feed.

    Real recommendation systems don't score candidates on the request path -
    they precompute feeds offline (triggered by user events) and serve the
    stored result. This table is that store: a background worker (app/tasks.py)
    writes the ranked feed here whenever a doctor's profile/behaviour changes,
    and the serving endpoint just reads it back. `status` lets the UI show
    when a feed is being refreshed after an action.
    """
    __tablename__ = "precomputed_feeds"

    doctor_id = Column(String, ForeignKey("doctors.id"), primary_key=True)
    items = Column(JSON, default=list)              # list[RecommendationItem dicts]
    status = Column(String, default="ready")         # ready | stale | pending
    reason = Column(String, default="")              # what triggered the last (re)compute
    generated_at = Column(DateTime, default=datetime.utcnow)
