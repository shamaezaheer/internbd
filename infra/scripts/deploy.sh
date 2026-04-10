#!/usr/bin/env bash
# Routine deploy script run by GitHub Actions on the production server.
set -euo pipefail

REPO_DIR="$HOME/internbd"
COMPOSE_FILE="$REPO_DIR/infra/docker-compose.prod.yml"
ENV_FILE="$REPO_DIR/infra/.env.prod"

echo "==> Pulling latest code..."
cd "$REPO_DIR"
git fetch origin main
git reset --hard origin/main

echo "==> Pulling new Docker images..."
docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" pull backend frontend worker

echo "==> Running migrations..."
docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" \
  exec -T backend alembic upgrade head

echo "==> Restarting application containers..."
docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" \
  up -d --no-deps backend frontend worker

echo "==> Smoke test..."
sleep 5
curl -sf "https://api.internbd.com/api/v1/health" > /dev/null || \
  { echo "SMOKE TEST FAILED: health endpoint returned non-200"; exit 1; }
curl -sfI "https://internbd.com" > /dev/null || \
  { echo "SMOKE TEST FAILED: frontend returned non-200"; exit 1; }

echo "==> Deploy complete."
