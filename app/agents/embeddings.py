"""
Embedding generation for pgvector similarity (Area D).

Provider order (EMBEDDING_PROVIDER=auto, default):
  1. OpenAI embeddings API when OPENAI_API_KEY is set
  2. Local sentence-transformers model (no API key)
  3. Deterministic hash pseudo-embeddings (offline PoC fallback)
"""
import hashlib
import logging

import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)

_openai_client = None
_openai_failed = False
_local_model = None
_local_failed = False


def _get_openai_client():
    global _openai_client, _openai_failed
    if _openai_client is not None or _openai_failed:
        return _openai_client
    if not settings.OPENAI_API_KEY:
        _openai_failed = True
        return None
    try:
        from openai import OpenAI

        _openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    except Exception as exc:
        logger.warning("OpenAI client unavailable (%s)", exc)
        _openai_failed = True
        _openai_client = None
    return _openai_client


def _get_local_model():
    global _local_model, _local_failed
    if _local_model is not None or _local_failed:
        return _local_model
    try:
        from sentence_transformers import SentenceTransformer

        _local_model = SentenceTransformer(settings.EMBEDDING_MODEL)
    except Exception as exc:
        logger.warning("Local embedding model unavailable (%s)", exc)
        _local_failed = True
        _local_model = None
    return _local_model


def _normalize(vec: list) -> list:
    arr = np.asarray(vec, dtype=float)
    norm = np.linalg.norm(arr) + 1e-9
    return (arr / norm).tolist()


def _openai_embed(texts: list) -> list:
    client = _get_openai_client()
    if client is None:
        raise RuntimeError("OpenAI client not configured")
    # text-embedding-3-* supports `dimensions` so we stay on EMBEDDING_DIM (384).
    response = client.embeddings.create(
        model=settings.EMBEDDING_MODEL,
        input=texts,
        dimensions=settings.EMBEDDING_DIM,
    )
    by_index = {item.index: item.embedding for item in response.data}
    return [_normalize(by_index[i]) for i in range(len(texts))]


def _hash_embedding(text: str, dim: int = None) -> list:
    """Deterministic fallback embedding for offline / no-key PoC runs."""
    dim = dim or settings.EMBEDDING_DIM
    seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16) % (2**32)
    rng = np.random.default_rng(seed)
    vec = rng.normal(size=dim)
    vec = vec / (np.linalg.norm(vec) + 1e-9)
    return vec.tolist()


def _provider() -> str:
    """Resolved provider: openai | local | hash."""
    choice = (settings.EMBEDDING_PROVIDER or "auto").lower().strip()
    if choice == "openai":
        return "openai"
    if choice == "local":
        return "local"
    if choice == "hash":
        return "hash"
    # auto
    if settings.OPENAI_API_KEY:
        return "openai"
    return "local"


def embed_text(text: str) -> list:
    """Return a unit-normalized embedding vector for the given text."""
    text = (text or "").strip() or "empty"
    return embed_batch([text])[0]


def embed_batch(texts: list) -> list:
    # Hard safety net: no single embedding input should ever exceed this,
    # regardless of whether the caller already truncated (app/text_utils.py).
    max_chars = settings.MAX_EMBEDDING_INPUT_CHARS
    cleaned = [((t or "").strip() or "empty")[:max_chars] for t in texts]
    provider = _provider()

    if provider == "openai":
        try:
            return _openai_embed(cleaned)
        except Exception as exc:
            logger.warning("OpenAI embeddings failed (%s); falling back", exc)
            if (settings.EMBEDDING_PROVIDER or "").lower() == "openai":
                return [_hash_embedding(t) for t in cleaned]
            provider = "local"

    if provider == "local":
        model = _get_local_model()
        if model is not None:
            vecs = model.encode(cleaned, normalize_embeddings=True)
            return [v.tolist() for v in vecs]
        logger.warning("Using hash embedding fallback")

    return [_hash_embedding(t) for t in cleaned]


def cosine_similarity(a: list, b: list) -> float:
    a, b = np.array(a), np.array(b)
    denom = (np.linalg.norm(a) * np.linalg.norm(b)) + 1e-9
    return float(np.dot(a, b) / denom)
