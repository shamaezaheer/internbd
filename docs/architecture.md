# Architecture

## Overview

InternBD is a monorepo with three primary workspaces:

| Workspace | Tech | Port |
|-----------|------|------|
| `backend/` | FastAPI + SQLAlchemy 2 + Alembic | 8000 |
| `frontend/` | Next.js 14 App Router + TypeScript | 3000 |
| `infra/` | Docker Compose + Nginx | — |

All production services run on a single self-hosted server behind Cloudflare.

## Backend layers

```
Request → Nginx → FastAPI → Route (thin) → Service → SQLAlchemy → Postgres
```

- **Routes** (`app/api/v1/`): validate input, call service, return response.
- **Services** (`app/services/`): all business logic. Testable without HTTP.
- **Models** (`app/models/`): SQLAlchemy 2 ORM models. Never exposed directly.
- **Schemas** (`app/schemas/`): Pydantic v2 for request validation and response serialization.

## Frontend data flow

- **Server Components** fetch data directly from the API at render time (no client-side loading state for initial page load).
- **Client Components** use TanStack Query for mutations (apply, update profile) and reactive UI.
- Auth tokens are stored in `localStorage` (client-side only). Server-side fetching uses tokens from cookies or headers when needed.

## Key decisions

### ADR-001: Single-host Docker Compose
**Decision:** Run all services on one machine with Docker Compose.  
**Rationale:** Zero hosting cost (owned hardware), no FX friction for BD payments, simplest operational model for a small team. See CLAUDE.md §8.1 for full rationale.

### ADR-002: Postgres FTS over Meilisearch
**Decision:** Use Postgres `tsvector` for full-text search in v1.  
**Rationale:** Avoids an additional service. Postgres FTS handles thousands of internship listings easily. Meilisearch is a v2 option if search latency becomes a user complaint.

### ADR-003: JWT with refresh tokens, not sessions
**Decision:** Stateless JWT access (60 min) + refresh token (30 days).  
**Rationale:** No session store needed. Refresh tokens allow silent renewal. If we need immediate revocation later, we can add a token blocklist in Redis.

### ADR-004: Resend for transactional email
**Decision:** All outbound email via Resend API, not SMTP from the origin.  
**Rationale:** BD residential/office IPs are blocklisted by major email providers. See CLAUDE.md §2.

### ADR-005: Cloudflare in front (non-negotiable)
**Decision:** All traffic enters via Cloudflare, origin IP never exposed.  
**Rationale:** DDoS protection, free TLS at edge, stable HTTPS even on dynamic IP. See CLAUDE.md §8.1.
