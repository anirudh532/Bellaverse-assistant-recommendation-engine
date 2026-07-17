#!/usr/bin/env bash
# Celery worker (feed recomputes)
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] && { set -a; . ./.env; set +a; }

# Use `python -m` so it runs against the active venv without needing the
# `celery` console script on PATH.
if ! python -c "import celery" 2>/dev/null; then
  echo "celery is not installed in this environment."
  echo "Run:  pip install -r requirements.txt"
  exit 1
fi

exec python -m celery -A app.celery_app.celery_app worker \
  --loglevel=info --queues=feeds --concurrency="${CELERY_CONCURRENCY:-2}"
