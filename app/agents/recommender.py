"""
Recommendation Engine core logic (Area D: candidate generation, scoring,
diversity capping; Area E: explainability strings).

Pipeline:
 1. Candidate generation: pgvector cosine-similarity search across
    ForumPost + Article + ClinicalCase embeddings against the doctor's
    "behavioral profile embedding" (mean of embeddings of content they've
    positively engaged with, falling back to their declared interests).
 2. Rules scoring: app/agents/rules.py (BEL-106 formula).
 3. ML scoring: app/ml/ranker.py, blended with the rules score.
 4. Safety down-rank: moderation-flagged / toxic content is never removed,
    just penalized via safety_penalty (can still surface if everything
    else scores highly).
 5. Diversity capping: greedy re-rank + hard cap per tag so the feed isn't
    an echo chamber.
"""
from collections import defaultdict
from typing import Dict, List, Optional
from sqlalchemy.orm import Session

from app.config import settings
from app.models import (
    Doctor, ForumPost, Article, ClinicalCase, Interaction, InteractionType,
    ContentType, ModerationFlag, ModerationStatus, RecommendationLog,
)
from app.agents.embeddings import embed_text
from app.agents import rules
from app.ml import ranker as ml_ranker

_ENGAGEMENT_WEIGHTS = {
    InteractionType.view: 0.2,
    InteractionType.click: 0.4,
    InteractionType.like: 1.0,
    InteractionType.save: 1.5,
    InteractionType.comment: 1.2,
    InteractionType.share: 1.3,
}


def _doctor_profile_embedding(db: Session, doctor: Doctor) -> Optional[list]:
    """Mean embedding of content the doctor has positively engaged with;
    falls back to embedding their declared interests text."""
    positive_types = [InteractionType.like, InteractionType.save, InteractionType.comment, InteractionType.share]
    interactions = (
        db.query(Interaction)
        .filter(Interaction.doctor_id == doctor.id, Interaction.interaction_type.in_(positive_types))
        .order_by(Interaction.created_at.desc())
        .limit(50)
        .all()
    )
    if not interactions:
        if doctor.interests:
            return embed_text(", ".join(doctor.interests))
        return None

    import numpy as np
    vecs = []
    for it in interactions:
        content = _fetch_content(db, it.content_type, it.content_id)
        if content is not None and getattr(content, "embedding", None) is not None:
            vecs.append(content.embedding)
    if not vecs:
        return embed_text(", ".join(doctor.interests)) if doctor.interests else None
    return np.mean(np.array(vecs), axis=0).tolist()


def _fetch_content(db: Session, content_type: ContentType, content_id: str):
    model = {
        ContentType.forum_post: ForumPost,
        ContentType.article: Article,
        ContentType.clinical_case: ClinicalCase,
    }.get(content_type)
    if model is None:
        return None
    return db.query(model).filter(model.id == content_id).first()


def _candidate_pool(db: Session, exclude_author_id: str, limit_per_type: int = 40) -> List[Dict]:
    """Pull a bounded candidate pool across all recommendable content types.
    (For low-millions scale this would become a proper pgvector ORDER BY
    embedding <=> query_vector LIMIT k query; for the PoC's seeded volume
    we pull a bounded pool and score in Python.)"""
    candidates = []

    posts = (
        db.query(ForumPost)
        .filter(ForumPost.author_id != exclude_author_id)
        .order_by(ForumPost.created_at.desc())
        .limit(limit_per_type)
        .all()
    )
    for p in posts:
        candidates.append({
            "content_type": ContentType.forum_post,
            "id": p.id,
            "title": p.title,
            "snippet": p.body[:220],
            "tags": p.tags or [],
            "embedding": p.embedding,
            "published_at": p.created_at,
            "toxicity_score": p.toxicity_score or 0.0,
            "moderation_status": p.moderation_status,
            "author_authority": None,
        })

    articles = db.query(Article).order_by(Article.published_at.desc()).limit(limit_per_type).all()
    for a in articles:
        candidates.append({
            "content_type": ContentType.article,
            "id": a.id,
            "title": a.title,
            "snippet": a.body[:220],
            "tags": a.tags or [],
            "embedding": a.embedding,
            "published_at": a.published_at,
            "toxicity_score": 0.0,
            "moderation_status": ModerationStatus.clear,
            "author_authority": None,
        })

    cases = db.query(ClinicalCase).order_by(ClinicalCase.published_at.desc()).limit(limit_per_type).all()
    for c in cases:
        candidates.append({
            "content_type": ContentType.clinical_case,
            "id": c.id,
            "title": c.title,
            "snippet": c.description[:220],
            "tags": c.tags or [],
            "embedding": c.embedding,
            "published_at": c.published_at,
            "toxicity_score": 0.0,
            "moderation_status": ModerationStatus.clear,
            "author_authority": None,
        })

    # attach author authority for posts
    for cand in candidates:
        if cand["content_type"] == ContentType.forum_post:
            post = db.query(ForumPost).filter(ForumPost.id == cand["id"]).first()
            if post and post.author_id:
                author = db.query(Doctor).filter(Doctor.id == post.author_id).first()
                cand["author_authority"] = author.authority_score if author else 0.5

    return candidates


def _engagement_stats(db: Session, content_type: ContentType, content_id: str) -> float:
    rows = (
        db.query(Interaction)
        .filter(Interaction.content_type == content_type, Interaction.content_id == content_id)
        .all()
    )
    return sum(_ENGAGEMENT_WEIGHTS.get(r.interaction_type, 0.5) for r in rows)


def generate_recommendations(db: Session, doctor_id: str, top_k: int = 10) -> List[Dict]:
    doctor = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doctor:
        return []

    profile_embedding = _doctor_profile_embedding(db, doctor)
    candidates = _candidate_pool(db, exclude_author_id=doctor.id)
    if not candidates:
        return []

    engagement_raw = {}
    for cand in candidates:
        key = (cand["content_type"], cand["id"])
        engagement_raw[key] = _engagement_stats(db, cand["content_type"], cand["id"])
    max_engagement = max(engagement_raw.values()) if engagement_raw else 0.0
    max_recent_interactions = max_engagement  # reuse as a rough proxy for velocity ceiling

    scored = []
    for cand in candidates:
        key = (cand["content_type"], cand["id"])
        feats = {
            "declared_match": rules.declared_match(doctor.interests or [], cand["tags"]),
            "behavioral_relevance": rules.behavioral_relevance(profile_embedding, cand["embedding"]),
            "recency_velocity": rules.recency_velocity(
                cand["published_at"], engagement_raw[key], max_recent_interactions
            ),
            "engagement_quality": rules.engagement_quality(engagement_raw[key], max_engagement),
            "authority": rules.authority(cand["author_authority"]),
            "diversity": 1.0,  # placeholder, resolved during greedy re-rank below
            "safety_penalty": rules.safety_penalty(
                cand["toxicity_score"], cand["moderation_status"] == ModerationStatus.pending_review
            ),
        }
        rules_score = rules.combine_rules_score(feats)
        fvec = rules.feature_vector(feats)
        ml_prob = ml_ranker.predict_proba([fvec])[0]
        final_score = ml_ranker.blend(rules_score, ml_prob)

        scored.append({
            **cand,
            "features": feats,
            "rules_score": rules_score,
            "ml_score": round(ml_prob, 4),
            "final_score": final_score,
        })

    scored.sort(key=lambda c: c["final_score"], reverse=True)

    # Greedy diversity re-rank + hard cap per tag
    selected = []
    tag_counts = defaultdict(int)
    for cand in scored:
        primary_tags = cand["tags"][:2] if cand["tags"] else ["general_aesthetics"]
        if any(tag_counts[t] >= settings.DIVERSITY_CAP_PER_TAG for t in primary_tags):
            continue
        selected.append(cand)
        for t in primary_tags:
            tag_counts[t] += 1
        if len(selected) >= top_k:
            break

    # Backfill if diversity capping left us short
    if len(selected) < top_k:
        for cand in scored:
            if cand in selected:
                continue
            selected.append(cand)
            if len(selected) >= top_k:
                break

    for rank, cand in enumerate(selected, 1):
        cand["rank"] = rank
        cand["explanation"] = _explain(doctor, cand)

    return selected


def _explain(doctor: Doctor, cand: Dict) -> str:
    feats = cand["features"]
    top_factor = max(
        [k for k in feats if k != "safety_penalty"],
        key=lambda k: feats[k] * _weight_for(k),
    )
    reasons = {
        "declared_match": f"matches your declared interests ({', '.join(doctor.interests[:3]) or 'your profile'})",
        "behavioral_relevance": "similar to content you've previously engaged with",
        "recency_velocity": "trending / recently active in the community",
        "engagement_quality": "highly engaged with by other doctors",
        "authority": "from a highly-rated contributor",
        "diversity": "broadens your feed beyond your usual topics",
    }
    base = reasons.get(top_factor, "relevant to your profile")
    penalty_note = ""
    if feats["safety_penalty"] >= 0.4:
        penalty_note = " (down-ranked pending moderation review)"
    return f"Recommended because it {base}.{penalty_note}"


def _weight_for(key: str) -> float:
    return {
        "declared_match": settings.W_DECLARED_MATCH,
        "behavioral_relevance": settings.W_BEHAVIORAL_RELEVANCE,
        "recency_velocity": settings.W_RECENCY_VELOCITY,
        "engagement_quality": settings.W_ENGAGEMENT_QUALITY,
        "authority": settings.W_AUTHORITY,
        "diversity": settings.W_DIVERSITY,
    }.get(key, 0.0)


def persist_recommendation_log(db: Session, doctor_id: str, recommendations: List[Dict]):
    for cand in recommendations:
        log = RecommendationLog(
            doctor_id=doctor_id,
            content_type=cand["content_type"],
            content_id=cand["id"],
            rank=cand["rank"],
            final_score=cand["final_score"],
            rules_score=cand["rules_score"],
            ml_score=cand["ml_score"],
            score_breakdown=cand["features"],
            explanation=cand["explanation"],
        )
        db.add(log)
    db.flush()


def record_feedback_signal(db: Session, doctor_id: str, content_type: ContentType, content_id: str, positive: bool):
    """Feedback loop (Area F): also logs an implicit interaction so future
    ML training picks it up as a labeled example."""
    interaction = Interaction(
        doctor_id=doctor_id,
        content_type=content_type,
        content_id=content_id,
        interaction_type=InteractionType.like if positive else InteractionType.view,
        weight=1.5 if positive else -1.0,
    )
    db.add(interaction)
    db.flush()
