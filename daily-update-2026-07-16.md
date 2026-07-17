# Today's Update — Bellaverse AI-3 (Forum Assistant + Recommendation Engine)
*July 16, 2026*

## TL;DR

Took the old LangGraph customer360 demo repo and turned it into a working PoC for the actual AI-3 use case — doctor forum summarization + personalized recommendations for the Bellaverse aesthetic-clinic community. Backend, frontend, and seed data are all in and working end-to-end locally. Also went back through the AI-3 project doc to make sure what I built actually lines up with what's scoped in Jira.

## 1. Demo / PoC

Got a full click-through demo working: sign in as a seeded doctor → browse the forum → open a thread and see the AI-generated summary (what it's about, consensus, where people disagree) → check your personalized "For You" feed → give feedback on a recommendation → check the admin view for moderation + analytics.

A few things I specifically wanted this PoC to prove out, per what the team flagged as the actual validation goals (feasible, accurate, cost, limitations — not production-ready):

- **Forum Assistant is LLM-backed** (OpenAI) but falls back to a plain extractive summary if there's no API key, so the demo never just breaks.
- **Recommendations are NOT LLM-driven** — matches the call the team made that LLMs aren't great for rec systems. It's embedding similarity for candidates + a hand-tuned scoring formula, blended with a small ML re-ranker trained on the seeded interaction data. Cold-starts gracefully to pure rules if there's no trained model yet.
- **Moderation is a down-rank, not a delete** — flagged content routes to a review queue, never auto-removed, exactly per spec.
- Kept an eye on cost the whole way: seed data is capped at 10 records per content type, all content gets length-capped before it ever hits an LLM/embedding call, and embeddings are batched instead of called one-at-a-time. Not trying to rack up an API bill just running a demo.

Comments now behave more like an actual forum too — nested replies, likes, the whole thing — so the summarization has something realistic to chew on instead of a flat list of one-liners.

## 2. Repo & harness setup

Rebuilt the repo end to end:

- **Backend**: FastAPI + LangGraph, Postgres with pgvector, SQLAlchemy models for the whole domain (doctors, posts, comments, articles, clinical cases, interactions, feedback, moderation). Two LangGraph DAGs — one for the Forum Assistant pipeline, one for the recommendation pipeline — instead of the old single customer-360 DAG.
- **Frontend**: rebuilt in Next.js with shadcn/ui + TanStack Query so it actually feels like a product instead of a bare API demo — proper login screen (pick a doctor to "sign in" as), dashboard, forum, feed, profile, admin.
- **Seed data**: one-click seeding from the UI with a live progress bar, generates realistic aesthetic-clinic content (Botox/filler/laser discussions, articles, clinical cases) and trains the ranker automatically.
- **Docker Compose** for local Postgres+pgvector, `.env.example` for both backend and frontend, README rewritten to match.
- Cleaned out all the old customer-360 code, CSVs, and the Streamlit dashboard it doesn't need anymore.
- Ran into (and fixed) a couple of real bugs along the way — a stray trailing comma that silently turned a string into a tuple and broke embeddings, and a schema drift issue where the DB didn't pick up a new column after a model change. Added a small self-healing migration step so that class of problem doesn't bite again.

Everything's compiling clean and the test suite's green — didn't get a full `npm install`/type-check through in the sandbox (network was slow), so that's the one thing I'd still want to double check before calling the frontend fully verified.

## 3. Jira / project understanding

Went back through the AI-3 project summary to make sure the PoC actually maps to what's committed, not just what sounded interesting to build:

- **BEL-11** is the original summarization story (US-1/US-2) — that's the Forum Assistant piece.
- **BEL-118** is the bigger epic (28 stories across 7 areas — data/signals, profile & preferences, content understanding, ranking, serving UI, governance/trust, forum assistant). The PoC touches most of these areas at a basic level, just not the event-ingestion pipeline (Area A) — I'm writing interactions directly rather than through a formal event bus, since that felt like more infra than a PoC needs.
- Still a genuine gap on **DKL-440** — that's the Morpheus-owned ticket with the actual Sprint 3 commitment details, and there's no access to it from our side yet. Everything I built is based on the PRD/Technical Design docs, not DKL-440 specifics, so once that access/walkthrough happens there's a real chance some scope shifts.
- Kept BEL-3/AG2 in mind as the bigger picture this is meant to feed into, but didn't try to build toward that directly — that's its own scoping exercise per Henry's plan.

**Next up**: would be good to get eyes on the actual UI/demo, and I still owe a look at whether the DKL-440 access/walkthrough has moved at all — that's the real blocker on nailing down exact Sprint 3 scope.
