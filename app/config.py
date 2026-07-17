"""
Central configuration for the Bellaverse AI-3 backend
(Forum Assistant + Recommendation Engine).

All values are overridable via environment variables / .env.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    # --- Database ---
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "bellaverse_ai3")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "password")
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5433")

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+psycopg2://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # --- LLM (Forum Assistant summarization) + optional OpenAI embeddings ---
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    SUMMARIZATION_MODEL: str = os.getenv("SUMMARIZATION_MODEL", "gpt-4o-mini")

    # --- Embeddings (pgvector similarity) ---
    # EMBEDDING_PROVIDER: auto | openai | local | hash
    #   auto → OpenAI when OPENAI_API_KEY is set, else local sentence-transformers, else hash
    EMBEDDING_PROVIDER: str = os.getenv("EMBEDDING_PROVIDER", "auto")
    EMBEDDING_MODEL: str = os.getenv(
        "EMBEDDING_MODEL",
        "text-embedding-3-small"
        if os.getenv("OPENAI_API_KEY")
        else "sentence-transformers/all-MiniLM-L6-v2",
    )
    EMBEDDING_DIM: int = int(os.getenv("EMBEDDING_DIM", "384"))

    # --- Content length limits (character counts) ---
    # Bounds how much text ever gets sent to the LLM or embeddings API per
    # item, regardless of how long a doctor's post/comment actually is.
    # Applied at write-time (forum router, seed generator) and again
    # defensively right before any LLM/embedding call.
    MAX_TITLE_LENGTH: int = int(os.getenv("MAX_TITLE_LENGTH", "200"))
    MAX_CONTENT_LENGTH: int = int(os.getenv("MAX_CONTENT_LENGTH", "2000"))       # post/article/case body
    MAX_COMMENT_LENGTH: int = int(os.getenv("MAX_COMMENT_LENGTH", "500"))
    MAX_COMMENTS_PER_SUMMARY: int = int(os.getenv("MAX_COMMENTS_PER_SUMMARY", "40"))
    MAX_EMBEDDING_INPUT_CHARS: int = int(os.getenv("MAX_EMBEDDING_INPUT_CHARS", "8000"))  # hard safety net

    # --- Recommendation scoring weights (w1-w7, see BEL-106 scoring formula) ---
    # score = w1*declared_match + w2*behavioral_relevance + w3*recency_velocity
    #       + w4*engagement_quality + w5*authority + w6*diversity - w7*safety_penalty
    W_DECLARED_MATCH: float = float(os.getenv("W_DECLARED_MATCH", "0.25"))
    W_BEHAVIORAL_RELEVANCE: float = float(os.getenv("W_BEHAVIORAL_RELEVANCE", "0.20"))
    W_RECENCY_VELOCITY: float = float(os.getenv("W_RECENCY_VELOCITY", "0.15"))
    W_ENGAGEMENT_QUALITY: float = float(os.getenv("W_ENGAGEMENT_QUALITY", "0.15"))
    W_AUTHORITY: float = float(os.getenv("W_AUTHORITY", "0.10"))
    W_DIVERSITY: float = float(os.getenv("W_DIVERSITY", "0.10"))
    W_SAFETY_PENALTY: float = float(os.getenv("W_SAFETY_PENALTY", "0.35"))

    # Blend between the hand-set rules formula above and the learned ML ranker.
    # 0.0 = pure rules, 1.0 = pure ML. See app/ml/ranker.py.
    ML_BLEND_ALPHA: float = float(os.getenv("ML_BLEND_ALPHA", "0.55"))

    # Diversity capping: max recommendations from the same specialty/tag per feed
    DIVERSITY_CAP_PER_TAG: int = int(os.getenv("DIVERSITY_CAP_PER_TAG", "2"))

    # Forum summary freshness: regenerate only if this many new comments (or more)
    # have landed since the last summary, OR the post is older than the TTL below.
    SUMMARY_REFRESH_COMMENT_THRESHOLD: int = int(os.getenv("SUMMARY_REFRESH_COMMENT_THRESHOLD", "3"))

    # Model artifact path for the trained ML ranker
    ML_MODEL_PATH: str = os.getenv("ML_MODEL_PATH", os.path.join(os.path.dirname(__file__), "ml", "ranker_model.joblib"))

    # --- Background tasks (Celery + Redis) ---
    # The recommendation feed is rebuilt off the request path by a background
    # worker. In production that's Celery over Redis; locally, if no broker is
    # reachable, we fall back to an in-process thread worker automatically.
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CELERY_BROKER_URL: str = os.getenv("CELERY_BROKER_URL", os.getenv("REDIS_URL", "redis://localhost:6379/0"))
    CELERY_RESULT_BACKEND: str = os.getenv("CELERY_RESULT_BACKEND", os.getenv("REDIS_URL", "redis://localhost:6379/0"))

    # How feed recompute events are dispatched:
    #   auto   -> use Celery if the broker is reachable, else in-process thread worker
    #   celery -> always Celery (error if broker down)
    #   thread -> always the in-process thread worker (no broker needed)
    #   sync   -> run inline on the request (simplest; only for debugging)
    FEED_TASK_MODE: str = os.getenv("FEED_TASK_MODE", "auto")

    # Celery Beat: periodically retrain the ranker + refresh feeds (minutes).
    PERIODIC_REFRESH_MINUTES: int = int(os.getenv("PERIODIC_REFRESH_MINUTES", "30"))


settings = Settings()
