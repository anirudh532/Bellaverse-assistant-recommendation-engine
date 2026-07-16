"""
Standalone CLI to (re)train the ML re-ranker from whatever Interaction /
RecommendationFeedback data currently exists in the database, without
re-running the full seed job. Useful once real usage data accumulates.

Usage:
    python -m app.ml.train
"""
from app.database import session_scope
from app.seed.generate import _train_ranker


def main():
    with session_scope() as db:
        metrics = _train_ranker(db)
    print("ML ranker training complete:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
