#!/usr/bin/env bash
# Restore Postgres from an encrypted age backup.
# Usage: ./restore-db.sh /path/to/internbd-YYYY-MM-DD.dump.age
set -euo pipefail

if [ -z "${1:-}" ]; then
  echo "Usage: $0 <backup-file.age>"
  exit 1
fi

BACKUP_FILE="$1"
DECRYPTED_FILE="${BACKUP_FILE%.age}"

echo "==> Decrypting backup (requires age private key)..."
age --decrypt --output "$DECRYPTED_FILE" "$BACKUP_FILE"

echo "==> Dropping and recreating database..."
docker compose -f "$(dirname "$0")/../docker-compose.prod.yml" \
  exec -T postgres psql -U internbd -c "DROP DATABASE IF EXISTS internbd;"
docker compose -f "$(dirname "$0")/../docker-compose.prod.yml" \
  exec -T postgres psql -U internbd -c "CREATE DATABASE internbd;"

echo "==> Restoring dump..."
docker compose -f "$(dirname "$0")/../docker-compose.prod.yml" \
  exec -T postgres pg_restore \
  --username=internbd --dbname=internbd \
  --no-owner --role=internbd "$DECRYPTED_FILE"

rm -f "$DECRYPTED_FILE"

echo "==> Restore complete. Run migrations if needed: alembic upgrade head"
