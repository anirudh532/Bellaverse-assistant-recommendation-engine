from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_pgvector_extension, create_all_tables
from app.routers import forum, recommendations, doctors, admin, seed, content, pipelines


@asynccontextmanager
async def lifespan(app: FastAPI):
    from app.config import settings

    init_pgvector_extension()
    create_all_tables()
    # In production the feed is recomputed by Celery workers over Redis. When
    # not running pure-Celery (local dev / no broker), pre-start the in-process
    # fallback worker so recompute events still get processed.
    if (settings.FEED_TASK_MODE or "auto").lower() != "celery":
        from app.tasks import start_worker
        start_worker()
    yield


app = FastAPI(
    title="Bellaverse AI-3: Forum Assistant & Recommendation Engine",
    description="""
    Doctor-community forum summarization (Forum Assistant) and a
    rules + ML-blended recommendation engine for aesthetic-clinic
    doctors, built on LangGraph.

    - `/forum` - posts, comments, AI summary/consensus (US-1..US-4)
    - `/recommendations` - personalized feed, explainability, feedback loop (US-5)
    - `/doctors` - profile & preferences
    - `/content` - articles, clinical cases, interaction/view tracking
    - `/admin` - per-post analytics, moderation queue
    - `/seed` - populate the database with demo data
    """,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(forum.router)
app.include_router(recommendations.router)
app.include_router(doctors.router)
app.include_router(content.router)
app.include_router(admin.router)
app.include_router(seed.router)
app.include_router(pipelines.router)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "bellaverse-ai3-backend"}
