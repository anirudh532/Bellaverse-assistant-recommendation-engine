"""
Source of truth for the "behind the scenes" pipeline diagrams.

These live in the backend (not the frontend) so the diagrams always describe
the ACTUAL running system - including the event-driven background feed
pre-computation in app/tasks.py - and any change to how the system works is
reflected everywhere the diagrams are shown. Served via GET /pipelines.

`code` is Mermaid flowchart syntax; the frontend renders it client-side.
"""

PIPELINES = {
    "dashboard": {
        "key": "dashboard",
        "title": "System architecture",
        "blurb": (
            "How it fits together: a FastAPI + LangGraph backend over "
            "Postgres/pgvector, two agent pipelines, and a background worker "
            "that pre-computes recommendation feeds offline."
        ),
        "code": """flowchart LR
  UI["Next.js UI"] -->|REST| API["FastAPI"]
  API --> FA["Forum Assistant\\n(LangGraph)"]
  API -->|read feed| PF[("Precomputed\\nfeeds")]
  API -->|emit events| Q["Background queue"]
  Q --> W["Feed worker\\n(recompute)"]
  W --> RE["Recommendation Engine\\n(rules + ML)"]
  RE --> PF
  FA --> LLM["LLM summariser"]
  RE --> VEC["pgvector"]
  RE --> ML["ML re-ranker"]
  API --> DB[("Postgres\\n+ pgvector")]""",
    },

    "forum": {
        "key": "forum",
        "title": "Forum Assistant pipeline",
        "blurb": (
            "Opening a thread runs this LangGraph pipeline, which only calls "
            "the LLM when the discussion changed enough to warrant a fresh "
            "summary."
        ),
        "code": """flowchart TD
  A["Open thread"] --> B["Fetch post + comments"]
  B --> C{"Summary stale?\\n(hash + new-comment\\nthreshold)"}
  C -->|No| D["Serve cached summary"]
  C -->|Yes| E["LLM: summarise +\\nconsensus + viewpoints"]
  E --> F["Moderation score"]
  F --> G["Persist summary"]
  G --> D""",
    },

    "recommendations": {
        "key": "recommendations",
        "title": "Recommendation Engine (event-driven)",
        "blurb": (
            "Your feed is pre-computed, not scored on the fly. Actions emit "
            "events; a background worker regenerates the feed (pgvector "
            "candidates → rules + ML blend → diversity + safety) and stores "
            "it; the page just reads the materialized result."
        ),
        "code": """flowchart TD
  subgraph Online["On your request"]
    REQ["Open For You"] --> RD["Read precomputed feed"]
    RD --> UIF["Ranked feed\\n+ 'why recommended'"]
  end
  subgraph Offline["Background worker"]
    EV["Event:\\nprofile / feedback /\\nengagement"] --> Q4["Queue\\n(coalesced)"]
    Q4 --> C["Candidate gen\\n(pgvector)"]
    C --> S["Rules score\\nw1..w7"]
    C --> M["ML re-ranker"]
    S --> BL["Blend"]
    M --> BL
    BL --> DV["Diversity cap"]
    DV --> SF["Safety down-rank"]
    SF --> ST[("Store\\nprecomputed feed")]
  end
  ST -.-> RD""",
    },

    "profile": {
        "key": "profile",
        "title": "How your preferences are used",
        "blurb": (
            "Saving preferences emits an event that queues a background feed "
            "recompute - the same way a real recsys reacts to a profile change "
            "- so your next visit to For You is already re-personalized."
        ),
        "code": """flowchart LR
  E["Save interests /\\ncontent prefs"] --> API["Profile API"]
  API --> DB[("doctors")]
  API --> EV["Emit event"]
  EV --> Q["Background queue"]
  Q --> RC["Recompute feed"]
  RC --> PF[("Precomputed feed")]
  ACT["Your views / likes"] --> INT[("interactions")]
  INT --> EV""",
    },

    "admin": {
        "key": "admin",
        "title": "Governance & analytics flow",
        "blurb": (
            "Engagement signals roll up into per-post analytics, while the "
            "content scorer routes toxic/polarising content to a review queue "
            "- down-ranked, never auto-removed."
        ),
        "code": """flowchart TD
  V["Views / likes / saves"] --> I[("interactions")]
  I --> AN["Per-post analytics"]
  CS["Content scorer\\n(toxicity)"] --> Q{"Above\\nthreshold?"}
  Q -->|Yes| MQ["Moderation queue\\n(human review)"]
  Q -->|No| OK["Cleared"]
  MQ --> DR["Down-rank in feed\\n(never removed)"]""",
    },
}


def list_pipelines():
    return list(PIPELINES.values())


def get_pipeline(key: str):
    return PIPELINES.get(key)
