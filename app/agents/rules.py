"""
Rules-based scoring features for the Recommendation Engine (BEL-106).

score = w1*declared_match + w2*behavioral_relevance + w3*recency_velocity
      + w4*engagement_quality + w5*authority + w6*diversity
      - w7*safety_penalty

This module computes each raw feature in [0, 1] for a single candidate.
The same feature vector (FEATURE_NAMES order) is reused as the input to
the learned ML ranker in app/ml/ranker.py, so the "rules" and "ML" scores
are directly comparable / blendable.
"""
import math
from datetime import datetime, timezone
from typing import Dict, List

from app.config import settings
from app.agents.embeddings import cosine_similarity

FEATURE_NAMES = [
    "declared_match",
    "behavioral_relevance",
    "recency_velocity",
    "engagement_quality",
    "authority",
    "diversity",
    "safety_penalty",
]


def declared_match(doctor_interests: List[str], candidate_tags: List[str]) -> float:
    if not doctor_interests or not candidate_tags:
        return 0.0
    a, b = set(x.lower() for x in doctor_interests), set(x.lower() for x in candidate_tags)
    if not a or not b:
        return 0.0
    overlap = len(a & b)
    return round(min(overlap / max(len(b), 1), 1.0), 4)


def behavioral_relevance(doctor_profile_embedding, candidate_embedding) -> float:
    if doctor_profile_embedding is None or candidate_embedding is None:
        return 0.0
    sim = cosine_similarity(doctor_profile_embedding, candidate_embedding)
    # cosine in [-1, 1] -> [0, 1]
    return round(max(0.0, min(1.0, (sim + 1) / 2)), 4)


def _days_since(dt: datetime) -> float:
    if dt is None:
        return 999.0
    now = datetime.utcnow()
    delta = now - dt.replace(tzinfo=None) if dt.tzinfo else now - dt
    return max(delta.total_seconds() / 86400.0, 0.0)


def recency_velocity(published_at: datetime, recent_interaction_count: int, max_recent_interactions: int) -> float:
    days_old = _days_since(published_at)
    recency = math.exp(-days_old / 14.0)  # half-life-ish decay over ~2 weeks
    velocity = 0.0
    if max_recent_interactions > 0:
        velocity = min(recent_interaction_count / max_recent_interactions, 1.0)
    return round(0.6 * recency + 0.4 * velocity, 4)


def engagement_quality(total_engagement_weight: float, max_engagement_weight: float) -> float:
    if max_engagement_weight <= 0:
        return 0.0
    return round(min(total_engagement_weight / max_engagement_weight, 1.0), 4)


def authority(author_authority_score: float) -> float:
    if author_authority_score is None:
        return 0.6  # editorial/curated content default
    return round(max(0.0, min(1.0, author_authority_score)), 4)


def diversity_penalty_free_score(tag_overlap_count_in_feed_so_far: int) -> float:
    """Higher = more diverse relative to what's already been selected in
    this feed (greedy MMR-style). 0 overlap so far -> 1.0 (fully diverse)."""
    return round(1.0 / (1.0 + tag_overlap_count_in_feed_so_far), 4)


def safety_penalty(toxicity_score: float, moderation_pending: bool) -> float:
    penalty = toxicity_score or 0.0
    if moderation_pending:
        penalty = max(penalty, 0.5)
    return round(max(0.0, min(1.0, penalty)), 4)


def combine_rules_score(features: Dict[str, float]) -> float:
    s = (
        settings.W_DECLARED_MATCH * features["declared_match"]
        + settings.W_BEHAVIORAL_RELEVANCE * features["behavioral_relevance"]
        + settings.W_RECENCY_VELOCITY * features["recency_velocity"]
        + settings.W_ENGAGEMENT_QUALITY * features["engagement_quality"]
        + settings.W_AUTHORITY * features["authority"]
        + settings.W_DIVERSITY * features["diversity"]
        - settings.W_SAFETY_PENALTY * features["safety_penalty"]
    )
    return round(max(0.0, min(1.0, s)), 4)


def feature_vector(features: Dict[str, float]) -> List[float]:
    return [features[name] for name in FEATURE_NAMES]
