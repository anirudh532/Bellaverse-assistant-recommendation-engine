"""
Area C3 / Area F: lightweight moderation scoring.

Produces a toxicity/polarization score in [0, 1] used to (a) feed the
safety_penalty term in the recommendation scoring formula and (b) flag
content for human review. Per the AI-3 spec, flagged content is NEVER
auto-removed - only down-ranked and routed to a moderation queue.

This is a fast heuristic lexicon/pattern scorer (no external API call),
appropriate for a scrappy PoC. Swap for a trained classifier later
without changing the calling contract.
"""
import re

_TOXIC_MARKERS = [
    "idiot", "stupid", "incompetent", "malpractice", "scam", "fraud",
    "quack", "sue you", "shut up", "garbage", "unethical", "disgusting",
    "kill", "hate", "dangerous doctor", "worst doctor",
]

_POLARIZING_MARKERS = [
    "always wrong", "never works", "complete waste", "everyone knows",
    "only idiots", "trash technique", "outdated garbage",
]

_ALL_CAPS_RE = re.compile(r"\b[A-Z]{4,}\b")


def score_toxicity(text: str) -> float:
    """Return a heuristic toxicity/polarization score in [0, 1]."""
    if not text:
        return 0.0
    lowered = text.lower()
    score = 0.0

    hits = sum(1 for m in _TOXIC_MARKERS if m in lowered)
    score += min(hits * 0.25, 0.75)

    polarizing_hits = sum(1 for m in _POLARIZING_MARKERS if m in lowered)
    score += min(polarizing_hits * 0.15, 0.3)

    caps_hits = len(_ALL_CAPS_RE.findall(text))
    score += min(caps_hits * 0.05, 0.15)

    exclam = text.count("!")
    score += min(exclam * 0.02, 0.1)

    return max(0.0, min(1.0, round(score, 3)))


def moderation_status_for_score(score: float) -> str:
    from app.models import ModerationStatus
    if score >= 0.4:
        return ModerationStatus.pending_review
    return ModerationStatus.clear


def score_quality(text: str) -> float:
    """Very rough content-quality heuristic (Area C2): favors substantive,
    well-formed clinical text over one-liners. Returns a score in [0, 1]."""
    if not text:
        return 0.3
    words = text.split()
    length_score = min(len(words) / 120.0, 1.0)
    has_structure = 1.0 if any(c in text for c in [".", ";", ":"]) else 0.6
    quality = 0.3 + 0.5 * length_score * has_structure
    return round(max(0.1, min(1.0, quality)), 3)
