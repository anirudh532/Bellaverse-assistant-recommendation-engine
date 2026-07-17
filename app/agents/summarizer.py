"""
Forum Assistant core agent (US-1..US-4 / BEL-11 / BEL-116-117).

Summarizes a forum post + all its comments: what it's about, community
consensus, and where opinions differ. Only this agent uses an LLM - the
recommendation engine (app/agents/recommender.py) is deliberately rules
+ ML based, per team decision ("LLMs are not good for recommendation
systems").

Freshness: a content hash of (post body + all comment bodies) is compared
against the cached ForumSummary.content_hash. Summaries are regenerated
only when SUMMARY_REFRESH_COMMENT_THRESHOLD or more new comments have
landed, keeping cost down instead of regenerating on every comment.
"""
import hashlib
import json
from typing import Dict, List

from app.config import settings
from app.text_utils import truncate_title, truncate_body, truncate_comment

_client = None


def _get_client():
    global _client
    if _client is not None:
        return _client
    if not settings.OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI
        _client = OpenAI(api_key=settings.OPENAI_API_KEY)
    except Exception:
        _client = None
    return _client


def compute_content_hash(post_body: str, comment_bodies: List[str]) -> str:
    joined = post_body + "||" + "||".join(comment_bodies)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def needs_refresh(existing_summary, current_comment_count: int) -> bool:
    """True if no summary exists yet, or enough new comments have arrived."""
    if existing_summary is None:
        return True
    new_comments = current_comment_count - (existing_summary.comment_count_at_generation or 0)
    return new_comments >= settings.SUMMARY_REFRESH_COMMENT_THRESHOLD


_SYSTEM_PROMPT = """You are the Bellaverse Forum Assistant, helping doctors on an \
aesthetic-medicine community forum quickly understand a discussion thread \
without reading every comment. Be clinically precise, neutral, and concise. \
Never invent facts not present in the thread. Respond with strict JSON only, \
matching this schema:
{
  "summary_text": "2-4 sentence neutral summary of what the post + discussion is about",
  "key_takeaways": ["short bullet", "short bullet", "..."],
  "consensus": "1-3 sentence description of what most commenters agree on, or empty string if no clear consensus",
  "differing_viewpoints": [{"viewpoint": "short description of an alternative/minority view", "supporters": <int estimate>}]
}"""


def _build_user_prompt(title: str, post_body: str, comments: List[Dict]) -> str:
    # Defensive re-truncation: content is already capped at write-time
    # (app/text_utils.py via the forum router / seed generator), but this
    # keeps the LLM prompt - and therefore token cost - bounded even for
    # rows written before those limits existed.
    title = truncate_title(title)
    post_body = truncate_body(post_body)

    total_comments = len(comments)
    capped_comments = comments[: settings.MAX_COMMENTS_PER_SUMMARY]

    lines = [f"POST TITLE: {title}", f"POST BODY:\n{post_body}", "", f"COMMENTS ({total_comments}):"]
    for i, c in enumerate(capped_comments, 1):
        body = truncate_comment(c.get("body", ""))
        lines.append(f"[{i}] Dr. {c.get('author_name', 'Unknown')}: {body}")
    if total_comments > len(capped_comments):
        lines.append(f"... and {total_comments - len(capped_comments)} more comments not shown (token limit).")
    lines.append(
        "\nSummarize this discussion for a busy doctor joining late. "
        "Identify the community consensus and any meaningfully differing "
        "clinical viewpoints. Output strict JSON only, no markdown fences."
    )
    return "\n".join(lines)


def _extractive_fallback(title: str, post_body: str, comments: List[Dict]) -> Dict:
    """No-LLM fallback so the pipeline runs offline / without an API key.
    Deterministic and clearly marked as non-LLM-generated."""
    takeaways = [post_body.strip().split(".")[0][:160] + "."] if post_body.strip() else []
    for c in comments[:3]:
        snippet = c.get("body", "").strip().split(".")[0][:140]
        if snippet:
            takeaways.append(snippet + ".")

    consensus = ""
    if comments:
        consensus = (
            f"{len(comments)} doctor(s) responded; a full AI-generated consensus "
            f"read requires an LLM API key. Showing extractive highlights instead."
        )

    return {
        "summary_text": (
            f"'{title}' has {len(comments)} comment(s). "
            f"{post_body.strip()[:280]}"
        ).strip(),
        "key_takeaways": takeaways[:5],
        "consensus": consensus,
        "differing_viewpoints": [],
    }


def summarize_thread(title: str, post_body: str, comments: List[Dict]) -> Dict:
    """Returns a dict matching the ForumSummary JSON fields. Set
    is_llm_generated + model_used on the caller side."""
    client = _get_client()
    if client is None:
        result = _extractive_fallback(title, post_body, comments)
        result["_is_llm_generated"] = False
        result["_model_used"] = ""
        return result

    try:
        response = client.chat.completions.create(
            model=settings.SUMMARIZATION_MODEL,
            max_tokens=1024,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": _SYSTEM_PROMPT},
                {"role": "user", "content": _build_user_prompt(title, post_body, comments)},
            ],
        )
        raw_text = (response.choices[0].message.content or "").strip()
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            raw_text = raw_text.split("\n", 1)[-1] if raw_text.lower().startswith("json") else raw_text
        parsed = json.loads(raw_text)
        parsed["_is_llm_generated"] = True
        parsed["_model_used"] = settings.SUMMARIZATION_MODEL
        return parsed
    except Exception as exc:
        result = _extractive_fallback(title, post_body, comments)
        result["_is_llm_generated"] = False
        result["_model_used"] = f"fallback ({type(exc).__name__})"
        return result
