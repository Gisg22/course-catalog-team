#!/bin/sh
set -e

echo "Applying database migrations..."
alembic upgrade head

echo "Running idempotent seed..."
python seed_db.py

echo "Starting API server..."
exec uvicorn main:app --host 0.0.0.0 --port 8000
