"""
Learned re-ranker for the Recommendation Engine ("add ML strategy to
improve accuracy" on top of the hand-set BEL-106 rules formula).

Rather than letting an LLM drive recommendations (explicitly rejected by
the team), we train a small supervised classifier on the SAME feature
vector used by the rules formula (app/agents/rules.py::FEATURE_NAMES),
with the label being whether a doctor positively engaged with that piece
of content (like/save/comment/"more_like_this" vs. skipped/"less_like_this").

At serving time we blend:
    final_score = (1 - ALPHA) * rules_score + ALPHA * ml_probability

so the system degrades gracefully to pure rules-based scoring (matching
the documented v1 architecture) whenever no trained model is present yet
(cold start), and gets progressively more accurate as feedback data
accumulates - which is exactly the "v2 consideration" called out in the
Technical Design doc, pulled forward here as an always-on blend.
"""
import os
import joblib
import numpy as np
from typing import List, Optional

from app.config import settings
from app.agents.rules import FEATURE_NAMES

_model = None
_model_load_attempted = False


def model_path() -> str:
    return settings.ML_MODEL_PATH


def is_trained() -> bool:
    return os.path.exists(model_path())


def _load_model():
    global _model, _model_load_attempted
    if _model is not None or _model_load_attempted:
        return _model
    _model_load_attempted = True
    if is_trained():
        try:
            _model = joblib.load(model_path())
        except Exception:
            _model = None
    return _model


def predict_proba(feature_vectors: List[List[float]]) -> List[float]:
    """Returns P(positive engagement) for each feature vector. Falls back
    to 0.5 (neutral - defers entirely to the rules score) if no model is
    trained yet."""
    model = _load_model()
    if model is None or not feature_vectors:
        return [0.5] * len(feature_vectors)
    X = np.array(feature_vectors)
    proba = model.predict_proba(X)[:, 1]
    return proba.tolist()


def train_and_save(X: List[List[float]], y: List[int]) -> dict:
    """Trains a GradientBoostingClassifier (falls back to LogisticRegression
    for very small datasets) on (feature_vector, positive_engagement) pairs
    and persists it to ML_MODEL_PATH. Returns basic training metrics."""
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import roc_auc_score, accuracy_score
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression

    X = np.array(X)
    y = np.array(y)

    if len(X) < 40 or len(set(y.tolist())) < 2:
        # Not enough signal for a boosted model yet - use a simple, stable
        # baseline rather than overfitting a handful of rows.
        model = LogisticRegression(max_iter=1000)
        model.fit(X, y)
        os.makedirs(os.path.dirname(model_path()), exist_ok=True)
        joblib.dump(model, model_path())
        return {"model_type": "LogisticRegression", "n_samples": int(len(X)), "auc": None, "accuracy": None}

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    model = GradientBoostingClassifier(random_state=42, n_estimators=150, max_depth=3, learning_rate=0.08)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]
    auc = roc_auc_score(y_test, proba) if len(set(y_test.tolist())) > 1 else None
    acc = accuracy_score(y_test, preds)

    os.makedirs(os.path.dirname(model_path()), exist_ok=True)
    joblib.dump(model, model_path())

    return {
        "model_type": "GradientBoostingClassifier",
        "n_samples": int(len(X)),
        "auc": round(float(auc), 4) if auc is not None else None,
        "accuracy": round(float(acc), 4),
        "feature_importances": dict(zip(FEATURE_NAMES, [round(float(v), 4) for v in model.feature_importances_])),
    }


def blend(rules_score: float, ml_probability: float) -> float:
    alpha = settings.ML_BLEND_ALPHA if is_trained() else 0.0
    return round((1 - alpha) * rules_score + alpha * ml_probability, 4)
