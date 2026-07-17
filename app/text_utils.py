"""
Shared content-length limits.

A single very long forum post, comment, or article body could otherwise
balloon LLM/embedding API costs (and, for comments, blow out the Forum
Assistant's prompt size). Content is truncated - not rejected - at
write-time (see app/routers/forum.py and app/seed/generate.py) and again,
defensively, right before any LLM/embedding call, so the caps hold even for
rows written before these limits existed.
"""
from app.config import settings


def truncate(text: str, max_len: int) -> str:
    if not text:
        return text
    text = text.strip()
    if len(text) <= max_len:
        return text
    return text[: max(max_len - 1, 0)].rstrip() + "…"


def truncate_title(text: str) -> str:
    return truncate(text, settings.MAX_TITLE_LENGTH)


def truncate_body(text: str) -> str:
    return truncate(text, settings.MAX_CONTENT_LENGTH)


def truncate_comment(text: str) -> str:
    return truncate(text, settings.MAX_COMMENT_LENGTH)
