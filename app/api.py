from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_pgvector_extension, create_all_tables
from app.routers import forum, recommendations, doctors, admin, seed


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_pgvector_extension()
    create_all_tables()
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
app.include_router(admin.router)
app.include_router(seed.router)


@app.get("/", tags=["Health"])
def health():
    return {"status": "ok", "service": "bellaverse-ai3-backend"}
