"""
LangGraph DAG for the Recommendation Engine.

LoadProfile -> GenerateCandidatesAndScore -> DiversityRerank -> Persist

The heavy lifting (candidate generation, rules+ML scoring, diversity
capping) lives in app/agents/recommender.py so it stays unit-testable
outside of LangGraph; this DAG just sequences it and persists results,
matching the same agent-DAG pattern used by the Forum Assistant.
"""
from typing import TypedDict, List, Dict
from langgraph.graph import StateGraph, END

from app.database import session_scope
from app.models import Doctor, ContentType
from app.agents.recommender import generate_recommendations, persist_recommendation_log


class RecommendState(TypedDict, total=False):
    doctor_id: str
    top_k: int
    doctor_found: bool
    recommendations: List[Dict]
    result: List[Dict]


def load_profile(state: RecommendState) -> RecommendState:
    with session_scope() as db:
        doctor = db.query(Doctor).filter(Doctor.id == state["doctor_id"]).first()
        return {**state, "doctor_found": doctor is not None}


def generate_and_score(state: RecommendState) -> RecommendState:
    if not state.get("doctor_found"):
        return {**state, "recommendations": []}
    with session_scope() as db:
        recs = generate_recommendations(db, state["doctor_id"], top_k=state.get("top_k", 10))
        return {**state, "recommendations": recs}


def persist(state: RecommendState) -> RecommendState:
    recs = state.get("recommendations", [])
    if recs:
        with session_scope() as db:
            persist_recommendation_log(db, state["doctor_id"], recs)

    result = [
        {
            "content_type": r["content_type"].value if isinstance(r["content_type"], ContentType) else r["content_type"],
            "content_id": r["id"],
            "title": r["title"],
            "snippet": r["snippet"],
            "tags": r["tags"],
            "final_score": r["final_score"],
            "rank": r["rank"],
            "explanation": r["explanation"],
            "score_breakdown": r["features"],
        }
        for r in recs
    ]
    return {**state, "result": result}


def build_recommend_graph():
    builder = StateGraph(RecommendState)
    builder.add_node("LoadProfile", load_profile)
    builder.add_node("GenerateAndScore", generate_and_score)
    builder.add_node("Persist", persist)

    builder.set_entry_point("LoadProfile")
    builder.add_edge("LoadProfile", "GenerateAndScore")
    builder.add_edge("GenerateAndScore", "Persist")
    builder.add_edge("Persist", END)
    return builder.compile()


_graph = None


def get_recommendations(doctor_id: str, top_k: int = 10) -> List[Dict]:
    global _graph
    if _graph is None:
        _graph = build_recommend_graph()
    final_state = _graph.invoke({"doctor_id": doctor_id, "top_k": top_k})
    return final_state.get("result", [])
