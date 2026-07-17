# Bellaverse AI-3: Forum Assistant & Recommendation Engine

An AI-powered system for the Bellaverse aesthetic-clinic doctor community: it
summarizes forum discussions (consensus + differing viewpoints) and generates
personalized, explainable content recommendations — built with **LangGraph**,
**FastAPI**, **PostgreSQL + pgvector**, a rules/ML-blended ranking engine, and
a **Next.js** frontend.

This repo implements the AI-3 PRD/Technical Design (Forum Assistant + BEL-118
Recommendation Content Engine) as a working proof of concept: real architecture,
seeded demo data, and a UI to exercise every user story — not a production build.

---

## What it does

**Forum Assistant** (US-1 → US-4) — summarizes a post + all its comments,
extracts key takeaways, identifies community consensus, and surfaces
differing clinical viewpoints. Powered by an LLM (OpenAI), with hash-based
freshness so it only regenerates once enough new comments land, and a fully
offline extractive fallback so the app runs with zero API keys.

**Recommendation Engine** (US-5 / BEL-118) — recommends forum discussions,
articles, and clinical cases personalized to a doctor's declared interests and
behavior. Deliberately **not** LLM-driven (team decision: "LLMs are not good
for recommendation systems") — instead:

1. **Candidate generation**: pgvector cosine similarity over content embeddings
   (local `sentence-transformers` model, no API cost).
2. **Rules scoring** (BEL-106 formula):
   `score = w1*declared_match + w2*behavioral_relevance + w3*recency_velocity + w4*engagement_quality + w5*authority + w6*diversity - w7*safety_penalty`
3. **ML re-ranker**: a scikit-learn classifier trained on real interaction/feedback
   data, predicting engagement probability from the same feature vector as the
   rules formula, blended in via `ML_BLEND_ALPHA`. Degrades gracefully to pure
   rules scoring when no model has been trained yet (cold start).
4. **Diversity capping** (greedy re-rank + hard cap per tag) so feeds aren't an
   echo chamber, and **safety down-ranking** for moderation-flagged content
   (never auto-removed — routed to human review).
5. **Explainability + feedback loop**: every recommendation ships a
   human-readable "why recommended" string and a score breakdown; doctors can
   send "more/less like this" feedback that feeds back into ML training.

**Event-driven, pre-computed feeds (real recsys pattern).** Feeds are never
scored on the request path. User actions (profile edits, feedback, engagement)
emit events that enqueue a background recompute; a **Celery** worker (over
**Redis**) rebuilds the ranked feed and materializes it into the
`precomputed_feeds` table; the API just reads the stored result. A **Celery
Beat** job periodically retrains the ranker and refreshes all feeds. Locally,
if no Redis broker is running, the app transparently falls back to an
in-process thread worker — so dev needs no broker, and `docker compose up`
gives you the full Celery/Redis path.

---

## Architecture

```
web/                    Next.js 14 (App Router) frontend
  app/forum/             forum list + post detail w/ AI summary card
  app/recommendations/   personalized feed w/ explainability + feedback
  app/profile/           doctor profile & preference editor
  app/admin/             per-post analytics + moderation queue
  app/page.tsx            home + "Seed Database" control w/ live progress

app/                    FastAPI backend
  models.py              SQLAlchemy models (pgvector-backed embeddings)
  agents/
    summarizer.py         Forum Assistant (LLM summarization + fallback)
    recommender.py         candidate gen, rules scoring, diversity capping
    rules.py                BEL-106 scoring formula + feature vector
    content_understanding.py  topic tagging / clinical entity extraction
    moderation.py            toxicity/quality heuristics
    embeddings.py            local embedding generation
  ml/
    ranker.py               trains/serves the learned re-ranker
  dag_forum.py            LangGraph DAG: fetch -> freshness -> summarize -> persist
  dag_recommend.py        LangGraph DAG: profile -> candidates+score -> persist
  tasks.py                event dispatch: Celery when broker up, else thread worker
  celery_app.py           Celery app + feed recompute task + periodic Beat job
  pipelines.py            "behind the scenes" diagrams (served via /pipelines)
  routers/                 forum, recommendations, content, doctors, admin, seed, pipelines
  seed/                    demo data generator (aesthetic-clinic domain)
```

---

## Setup

### Option A — everything in Docker (Postgres + Redis + API + Celery worker + Beat)

```bash
cp .env.example .env
docker compose up --build
```

This starts `postgres`, `redis`, `api` (port 8000), a Celery `worker`, and
`beat`. Inside the compose network `FEED_TASK_MODE=celery`, so feed recomputes
flow through the real Celery/Redis path.

### Option B — infra in Docker, backend on your machine

**1. Infra (Postgres + Redis):**

```bash
cp .env.example .env
docker compose up -d postgres redis
```

**2. Backend API:**

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
uvicorn app.api:app --reload
```

**3. Celery worker (feed recomputes) — optional locally:**

```bash
celery -A app.celery_app.celery_app worker --loglevel=info --queues=feeds
# optional periodic retrain + refresh:
celery -A app.celery_app.celery_app beat --loglevel=info
```

If you skip the worker, set `FEED_TASK_MODE=auto` (the default) — with no
reachable broker the API falls back to an in-process thread worker, so feeds
still recompute. API docs: http://localhost:8000/docs

To enable real LLM summaries, set `OPENAI_API_KEY` in `.env` (otherwise the
Forum Assistant runs in extractive-fallback mode automatically).

### 3. Frontend

```bash
cd web
cp .env.example .env.local
npm install
npm run dev
```

App: http://localhost:3000

### 4. Seed demo data

Click **Seed Database** on the home page (polls live progress), or:

```bash
curl -X POST http://localhost:8000/seed/run
curl http://localhost:8000/seed/status
```

This creates specialties, ~30 doctor profiles, forum threads with realistic
agree/differ/toxic comment mixes, articles, clinical cases, synthetic
interactions/feedback, and trains the ML re-ranker on the resulting data.

---

## Tests

```bash
pytest
```

Covers the rules-scoring formula and moderation heuristics (no DB required).

---

## Key config (`.env`)

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | Forum Assistant LLM + OpenAI embeddings (optional) |
| `SUMMARIZATION_MODEL` | Chat model for summaries, e.g. `gpt-4o-mini` |
| `EMBEDDING_PROVIDER` | `auto` (default), `openai`, `local`, or `hash` |
| `EMBEDDING_MODEL` | e.g. `text-embedding-3-small` (OpenAI) or a sentence-transformers id |
| `ML_BLEND_ALPHA` | Rules vs. ML ranker blend weight (0 = pure rules) |
| `W_DECLARED_MATCH` ... `W_SAFETY_PENALTY` | BEL-106 scoring weights |
| `DIVERSITY_CAP_PER_TAG` | Max recommendations per tag in a feed |
| `SUMMARY_REFRESH_COMMENT_THRESHOLD` | New comments needed before a summary regenerates |

---

## Status vs. AI-3 doc

Implements Areas B (profile/preferences), C (topic tagging, quality/toxicity
scoring), D (candidate gen, scoring, diversity), E (feed + analytics UI), F
(moderation hook, explainability, feedback loop), and G (Forum Assistant) from
the BEL-118 epic as a single-process PoC. Not yet implemented: event-schema
ingestion pipeline (Area A uses direct interaction writes rather than a
formal event bus), and pgvectorscale/Qdrant escalation path (irrelevant at
seed-data scale).

## License
MIT
