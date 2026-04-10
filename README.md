# InternBD

Bangladesh's internship marketplace — connecting students with engineering, business, and IT internship opportunities at local and multinational companies.

## Quick start (dev)

### Prerequisites
- Python 3.11+, Node.js 20+, Docker + Docker Compose, `uv`, `pnpm`

### 1. Start Postgres + Redis
```bash
docker compose -f infra/docker-compose.dev.yml up -d
```

### 2. Backend
```bash
cd backend
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]" aiosqlite
cp .env.example .env   # fill in values
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/api/docs

### 3. Frontend
```bash
cd frontend
pnpm install
cp .env.example .env.local
pnpm dev   # http://localhost:3000
```

## Project structure

```
internbd/
├── backend/        FastAPI application
├── frontend/       Next.js 14 (App Router)
├── infra/          Docker Compose, Nginx, deploy scripts
├── docs/           Architecture, data model, API conventions
└── CLAUDE.md       Full project spec + working agreements
```

## Useful commands

```bash
# Backend
ruff check . && ruff format .
mypy app
pytest -x --cov=app

# Frontend
pnpm lint && pnpm typecheck
pnpm build

# Migrations
alembic revision --autogenerate -m "your change"
alembic upgrade head
```

## Tech stack

| Layer | Tech |
|-------|------|
| Backend | FastAPI, SQLAlchemy 2.0, Alembic, Postgres 16 |
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Auth | JWT (access + refresh), Google OAuth |
| Email | Resend API |
| Infra | Docker Compose, Nginx, Cloudflare |

See [CLAUDE.md](CLAUDE.md) for the full architecture rationale and deployment guide.
