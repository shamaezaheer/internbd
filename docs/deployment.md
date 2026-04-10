# Deployment Runbook

Refer to CLAUDE.md §8 for the full deployment architecture. This document covers operational procedures.

## Routine deploy

Automated via GitHub Actions on push to `main`. Manual trigger:
```bash
cd ~/internbd && bash infra/scripts/deploy.sh
```

## Database restore

**When:** after a failed migration, data corruption, or disaster recovery drill.

```bash
# 1. Download the backup
# From R2/B2: rclone copy r2:internbd-backups/internbd-YYYY-MM-DD.dump.age ./

# 2. Restore (decrypts, drops DB, recreates, imports)
bash infra/scripts/restore-db.sh ./internbd-YYYY-MM-DD.dump.age

# 3. Run any pending migrations
docker compose -f infra/docker-compose.prod.yml exec backend alembic upgrade head

# 4. Restart services
docker compose -f infra/docker-compose.prod.yml restart backend worker
```

**Monthly drill:** perform a full restore to a clean test environment and verify row counts.

## Secret rotation

Every 6 months, rotate:
1. `JWT_SECRET` — update `.env.prod`, redeploy backend. All existing tokens will be invalidated; users must log in again.
2. `POSTGRES_PASSWORD` — update Postgres, then `.env.prod`, then redeploy.
3. `RESEND_API_KEY` — generate new key in Resend dashboard, update `.env.prod`, redeploy.

## Rollback

```bash
# Roll back to a specific image SHA
export IMAGE_TAG=<previous-sha>
docker compose -f infra/docker-compose.prod.yml pull backend frontend worker
docker compose -f infra/docker-compose.prod.yml up -d --no-deps backend frontend worker
```

## Useful commands

```bash
# View live logs
docker compose -f infra/docker-compose.prod.yml logs -f backend

# Check resource usage
docker stats

# Connect to Postgres
docker compose -f infra/docker-compose.prod.yml exec postgres \
  psql -U internbd -d internbd

# Manual DB dump (before risky migration)
docker compose -f infra/docker-compose.prod.yml exec postgres \
  pg_dump -U internbd -Fc internbd > /tmp/pre-migration-$(date +%Y%m%d).dump
```
