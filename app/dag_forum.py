"""
LangGraph DAG for the Forum Assistant pipeline.

FetchThread -> CheckFreshness -> (skip | Summarize) -> ModerationScore -> Persist
"""
from typing import TypedDict, List, Dict, Optional
from datetime import datetime
from langgraph.graph import StateGraph, END

from app.database import session_scope
from app.models import ForumPost, Comment, ForumSummary, Doctor
from app.agents.summarizer import compute_content_hash, needs_refresh, summarize_thread
from app.agents.moderation import score_toxicity


class ForumState(TypedDict, total=False):
    post_id: str
    title: str
    post_body: str
    comments: List[Dict]
    existing_summary: Optional[object]
    content_hash: str
    refresh_needed: bool
    summary_payload: Dict
    result: Dict


def fetch_thread(state: ForumState) -> ForumState:
    with session_scope() as db:
        post = db.query(ForumPost).filter(ForumPost.id == state["post_id"]).first()
        if not post:
            return {**state, "result": {"error": "post_not_found"}}

        comments = (
            db.query(Comment)
            .filter(Comment.post_id == post.id)
            .order_by(Comment.created_at.asc())
            .all()
        )
        comment_dicts = []
        for c in comments:
            author = db.query(Doctor).filter(Doctor.id == c.author_id).first()
            comment_dicts.append({
                "body": c.body,
                "author_name": author.name if author else "Unknown",
            })

        existing = db.query(ForumSummary).filter(ForumSummary.post_id == post.id).first()

        return {
            **state,
            "title": post.title,
            "post_body": post.body,
            "comments": comment_dicts,
            "existing_summary": {
                "content_hash": existing.content_hash,
                "comment_count_at_generation": existing.comment_count_at_generation,
                "summary_text": existing.summary_text,
                "key_takeaways": existing.key_takeaways,
                "consensus": existing.consensus,
                "differing_viewpoints": existing.differing_viewpoints,
                "is_llm_generated": existing.is_llm_generated,
                "model_used": existing.model_used,
                "generated_at": existing.generated_at,
            } if existing else None,
        }


class _ExistingSummaryShim:
    """Minimal shim so needs_refresh() can read comment_count_at_generation
    off the plain dict we carry in LangGraph state (which isn't an ORM object)."""
    def __init__(self, comment_count_at_generation: int):
        self.comment_count_at_generation = comment_count_at_generation


def check_freshness(state: ForumState) -> ForumState:
    if state.get("result", {}).get("error"):
        return state
    comment_bodies = [c["body"] for c in state["comments"]]
    content_hash = compute_content_hash(state["post_body"], comment_bodies)
    existing = state.get("existing_summary")

    if existing is None:
        refresh = True
    elif existing.get("content_hash") != content_hash:
        # Content changed at all - only actually regenerate once enough new
        # comments have accumulated (SUMMARY_REFRESH_COMMENT_THRESHOLD).
        shim = _ExistingSummaryShim(existing.get("comment_count_at_generation", 0))
        refresh = needs_refresh(shim, len(state["comments"]))
    else:
        refresh = False

    return {**state, "content_hash": content_hash, "refresh_needed": bool(refresh)}


def summarize_node(state: ForumState) -> ForumState:
    if state.get("result", {}).get("error"):
        return state
    if not state["refresh_needed"] and state.get("existing_summary"):
        return {**state, "summary_payload": None}

    payload = summarize_thread(state["title"], state["post_body"], state["comments"])
    return {**state, "summary_payload": payload}


def moderation_node(state: ForumState) -> ForumState:
    # Score toxicity of the aggregate thread text so it can inform the
    # recommendation engine's safety_penalty for this post.
    if state.get("result", {}).get("error"):
        return state
    all_text = state["post_body"] + " " + " ".join(c["body"] for c in state["comments"])
    toxicity = score_toxicity(all_text)
    return {**state, "toxicity_score": toxicity}


def persist_node(state: ForumState) -> ForumState:
    if state.get("result", {}).get("error"):
        return state

    with session_scope() as db:
        post = db.query(ForumPost).filter(ForumPost.id == state["post_id"]).first()
        if not post:
            return {**state, "result": {"error": "post_not_found"}}

        post.toxicity_score = state.get("toxicity_score", post.toxicity_score)

        payload = state.get("summary_payload")
        if payload:
            existing = db.query(ForumSummary).filter(ForumSummary.post_id == post.id).first()
            if existing is None:
                existing = ForumSummary(post_id=post.id)
                db.add(existing)

            existing.summary_text = payload.get("summary_text", "")
            existing.key_takeaways = payload.get("key_takeaways", [])
            existing.consensus = payload.get("consensus", "")
            existing.differing_viewpoints = payload.get("differing_viewpoints", [])
            existing.content_hash = state["content_hash"]
            existing.comment_count_at_generation = len(state["comments"])
            existing.is_llm_generated = payload.get("_is_llm_generated", False)
            existing.model_used = payload.get("_model_used", "")
            existing.generated_at = datetime.utcnow()
            db.flush()

            result = {
                "post_id": post.id,
                "summary_text": existing.summary_text,
                "key_takeaways": existing.key_takeaways,
                "consensus": existing.consensus,
                "differing_viewpoints": existing.differing_viewpoints,
                "comment_count_at_generation": existing.comment_count_at_generation,
                "is_llm_generated": existing.is_llm_generated,
                "model_used": existing.model_used,
                "generated_at": existing.generated_at,
                "stale": False,
            }
        else:
            existing = state["existing_summary"]
            result = {**existing, "post_id": post.id, "stale": False}

        return {**state, "result": result}


def build_forum_graph():
    builder = StateGraph(ForumState)
    builder.add_node("FetchThread", fetch_thread)
    builder.add_node("CheckFreshness", check_freshness)
    builder.add_node("Summarize", summarize_node)
    builder.add_node("ModerationScore", moderation_node)
    builder.add_node("Persist", persist_node)

    builder.set_entry_point("FetchThread")
    builder.add_edge("FetchThread", "CheckFreshness")
    builder.add_edge("CheckFreshness", "Summarize")
    builder.add_edge("Summarize", "ModerationScore")
    builder.add_edge("ModerationScore", "Persist")
    builder.add_edge("Persist", END)
    return builder.compile()


_graph = None


def get_or_generate_summary(post_id: str) -> Dict:
    global _graph
    if _graph is None:
        _graph = build_forum_graph()
    final_state = _graph.invoke({"post_id": post_id})
    return final_state.get("result", {"error": "unknown_error"})
