#!/bin/sh
set -eu
alembic upgrade head
if [ "${SEED_DEMO:-true}" = "true" ]; then
  python scripts/seed.py
fi
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}"
