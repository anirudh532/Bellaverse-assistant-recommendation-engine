#!/usr/bin/env bash
# API server
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] && { set -a; . ./.env; set +a; }

if ! python -c "import uvicorn" 2>/dev/null; then
  echo "uvicorn is not installed in this environment."
  echo "Run:  pip install -r requirements.txt"
  exit 1
fi

exec python -m uvicorn app.api:app --reload --host 0.0.0.0 --port 8000
