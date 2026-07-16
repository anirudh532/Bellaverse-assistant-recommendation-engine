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
    POSTGRES_PORT: str = os.getenv("POSTGRES_PORT", "5432")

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


settings = Settings()
