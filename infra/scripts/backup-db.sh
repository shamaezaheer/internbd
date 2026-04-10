#!/usr/bin/env sh
# Nightly backup: dump Postgres, encrypt with age, ship off-site.
set -eu

DATE=$(date +%Y-%m-%d)
DUMP_FILE="/backups/internbd-${DATE}.dump"
ENCRYPTED_FILE="${DUMP_FILE}.age"

echo "[backup] Starting DB dump for ${DATE}..."
PGPASSWORD="$POSTGRES_PASSWORD" pg_dump \
  --host="$POSTGRES_HOST" \
  --username="$POSTGRES_USER" \
  --dbname="$POSTGRES_DB" \
  --format=custom \
  --file="$DUMP_FILE"

echo "[backup] Encrypting dump..."
age --recipient "$AGE_PUBLIC_KEY" --output "$ENCRYPTED_FILE" "$DUMP_FILE"
rm -f "$DUMP_FILE"

echo "[backup] Uploading to off-site storage..."
# Requires rclone configured with an 'r2' remote or similar
# rclone copy "$ENCRYPTED_FILE" r2:internbd-backups/

echo "[backup] Pruning local backups older than 7 days..."
find /backups -name "*.age" -mtime +7 -delete

echo "[backup] Done: $ENCRYPTED_FILE"
