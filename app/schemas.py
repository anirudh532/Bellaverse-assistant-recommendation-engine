"""
Pydantic schemas for the FastAPI request/response layer.
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, ConfigDict


class SpecialtyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str = ""


class DoctorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    email: str
    practice_type: str
    registration_no: str
    years_experience: int
    specialty_id: Optional[str] = None
    interests: List[str] = []
    content_preferences: List[str] = []
    authority_score: float
    avatar_seed: str = ""


class DoctorProfileUpdate(BaseModel):
    interests: Optional[List[str]] = None
    content_preferences: Optional[List[str]] = None
    practice_type: Optional[str] = None
    specialty_id: Optional[str] = None


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    post_id: str
    author_id: str
    author_name: Optional[str] = None
    author_avatar_seed: Optional[str] = None
    parent_comment_id: Optional[str] = None
    body: str
    toxicity_score: float
    moderation_status: str
    like_count: int = 0
    liked_by_me: bool = False
    created_at: datetime


class CommentCreate(BaseModel):
    author_id: str
    body: str
    parent_comment_id: Optional[str] = None


class CommentLikeToggle(BaseModel):
    doctor_id: str


class ForumPostOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    body: str
    author_id: str
    author_name: Optional[str] = None
    specialty_id: Optional[str] = None
    tags: List[str] = []
    quality_score: float
    toxicity_score: float
    moderation_status: str
    comment_count: int = 0
    created_at: datetime
    updated_at: datetime


class ForumPostCreate(BaseModel):
    title: str
    body: str
    author_id: str
    specialty_id: Optional[str] = None
    tags: List[str] = []


class DifferingViewpoint(BaseModel):
    viewpoint: str
    supporters: int = 0


class ForumSummaryOut(BaseModel):
    post_id: str
    summary_text: str
    key_takeaways: List[str] = []
    consensus: str = ""
    differing_viewpoints: List[Dict[str, Any]] = []
    comment_count_at_generation: int
    is_llm_generated: bool
    model_used: str = ""
    generated_at: datetime
    stale: bool = False


class ArticleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    body: str
    specialty_id: Optional[str] = None
    tags: List[str] = []
    source: str = ""
    quality_score: float
    published_at: datetime


class ClinicalCaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    title: str
    description: str
    outcome_summary: str = ""
    specialty_id: Optional[str] = None
    tags: List[str] = []
    quality_score: float
    published_at: datetime


class InteractionIn(BaseModel):
    """Generic engagement-tracking payload - fired by the frontend whenever
    a doctor views a piece of recommendable content, so admin analytics and
    the ML ranker's training data reflect real usage, not just seed data."""
    doctor_id: str
    content_type: str  # "forum_post" | "article" | "clinical_case"
    content_id: str
    interaction_type: str = "view"  # "view" | "click" | "like" | "save"


class RecommendationItem(BaseModel):
    content_type: str
    content_id: str
    title: str
    snippet: str
    tags: List[str] = []
    final_score: float
    rank: int
    explanation: str
    score_breakdown: Dict[str, Any] = {}


class RecommendationFeedbackIn(BaseModel):
    doctor_id: str
    content_type: str
    content_id: str
    feedback: str  # "more_like_this" | "less_like_this"


class FeedStatusOut(BaseModel):
    status: str  # empty | pending | stale | ready
    reason: str = ""
    generated_at: Optional[datetime] = None


class PipelineOut(BaseModel):
    key: str
    title: str
    blurb: str
    code: str  # Mermaid flowchart syntax


class ModerationFlagOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    content_type: str
    content_id: str
    reason: str
    toxicity_score: float
    status: str
    created_at: datetime


class PostAnalyticsOut(BaseModel):
    post_id: str
    view_count: int
    like_count: int
    save_count: int
    comment_count: int
    recommended_count: int
    avg_recommendation_score: float


class SeedStatusOut(BaseModel):
    running: bool
    step: str
    percent: int
    detail: str = ""
    done: bool = False
    error: Optional[str] = None
