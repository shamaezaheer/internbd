# CLAUDE.md

> Guidance for Claude Code when working on this repository.

---

## 1. Project Overview

**Project name:** InternBD (working title — change as needed)
**Purpose:** A focused internship marketplace for Bangladesh, connecting university students and recent graduates with internship opportunities at local and multinational companies operating in Bangladesh. The platform leans toward **engineering** (civil, mechanical, electrical, software, industrial) and **business** (finance, consulting, marketing, operations, supply chain) internships, while remaining open to other disciplines.

**Why this exists:**
- Bangladesh has ~150+ universities producing hundreds of thousands of graduates annually, but no high-quality, internship-specific job board. LinkedIn and BDJobs are noisy and not student-focused.
- Engineering and business students in particular struggle to find structured internship opportunities outside their immediate networks.
- Employers (construction firms, banks, telcos, FMCG, IT/ITES, NGOs) lack a single channel to reach pre-screened student talent.

**Primary users:**
1. **Students / interns** — browse, filter, apply to internships; build a lightweight profile/CV.
2. **Employers** — post internships, manage applicants, shortlist candidates.
3. **Admin** — moderate listings, verify employers, manage content.

**Non-goals (for v1):**
- Full-time job listings (defer to v2).
- Paid résumé services, courses, or training content.
- Native mobile apps (mobile-responsive web only for v1).
- Payment processing for premium employer plans (defer to v2).

---

## 2. Tech Stack

| Layer | Choice | Rationale |
|---|---|---|
| **Backend** | FastAPI (Python 3.11+) | Fast, typed, async, familiar. Good for REST + future ML features (matching, ranking). |
| **Database** | PostgreSQL 16 | Relational data (users, listings, applications) with full-text search via `tsvector`. |
| **ORM** | SQLAlchemy 2.0 (async) + Alembic migrations | Standard, mature, type-friendly. |
| **Auth** | JWT (access + refresh) via `fastapi-users` or custom; OAuth (Google) for students | Students prefer Google sign-in; employers use email/password. |
| **Frontend** | Next.js 14+ (App Router) + TypeScript | SSR/SSG for SEO (critical for organic search traffic), good DX. |
| **Styling** | Tailwind CSS + shadcn/ui | Fast iteration, consistent design system. |
| **Search** | Postgres FTS for v1; Meilisearch for v2 if scale demands | Avoid Elasticsearch complexity early. |
| **Email** | Resend or AWS SES | Transactional emails. **Do not send mail directly from the origin server** — BD residential/office IPs are typically on spam blocklists, so all outbound email goes through a transactional provider. |
| **Background jobs** | ARQ (Redis-based) or FastAPI BackgroundTasks for v1 | Email sending, scraping, scheduled cleanup. |
| **Cache / queue** | Redis | Sessions, rate limiting, job queue. |
| **Hosting (everything)** | Self-hosted on our own server (Mir Group / Ergo infrastructure) running Docker Compose | One host for backend, frontend, db, cache, worker. Zero hosting cost, full data residency in Bangladesh, no FX friction. |
| **Reverse proxy / TLS** | Nginx + Let's Encrypt (certbot) on the host | Single entry point for both `internbd.com` and `api.internbd.com`. |
| **CDN / edge** | Cloudflare (proxied, free tier) | **Critical for self-hosted setups.** Hides origin IP, absorbs DDoS, caches static assets, and shields a residential/office IP from direct exposure. Also lets us serve over HTTPS even if the origin server is on a dynamic IP. |
| **File storage** | Local disk on the host (with off-site backup) for v1; migrate to S3-compatible later if needed | Avoids cloud egress costs entirely. CV uploads are small. |
| **Monitoring** | Sentry (errors) + Uptime Kuma (uptime) + Plausible (analytics) | Privacy-respecting, low cost. |
| **CI/CD** | GitHub Actions | Lint, test, build, deploy on push to `main`. |

**Stack rationale notes:**
- We deliberately avoid Firebase/Supabase lock-in to keep data portable and costs predictable, since BD payments to USD providers are friction-heavy.
- **Single-host, self-hosted deployment is a deliberate v1 choice.** One server running everything in Docker Compose is dramatically simpler to operate than a split setup: one place to deploy, one set of logs, one TLS config, one backup story, no cross-origin complications, no monthly hosting bill, no FX exposure. We can split later if scale demands it (Next.js → edge CDN, DB → managed Postgres) — that's a v2+ problem.
- **Cloudflare in front is non-negotiable for self-hosted.** It hides the origin IP, absorbs DDoS, gives us free TLS at the edge, and lets us serve a stable HTTPS endpoint even if the origin is on a dynamic or NAT'd IP. Without it, a self-hosted setup is exposed and fragile.
- **Email goes through a transactional provider, not the origin server.** BD-based IPs are almost always on spam blocklists; running our own SMTP would mean our verification emails go straight to spam.

---

## 3. Repository Structure

```
internbd/
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── api/               # Route handlers (versioned: v1/)
│   │   │   └── v1/
│   │   │       ├── auth.py
│   │   │       ├── internships.py
│   │   │       ├── applications.py
│   │   │       ├── employers.py
│   │   │       ├── students.py
│   │   │       └── admin.py
│   │   ├── core/              # Config, security, dependencies
│   │   │   ├── config.py      # Pydantic Settings, reads .env
│   │   │   ├── security.py    # JWT, password hashing
│   │   │   └── deps.py        # Dependency injection
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic request/response schemas
│   │   ├── services/          # Business logic (keep routes thin)
│   │   ├── db/                # Session, base, init
│   │   └── main.py            # FastAPI app factory
│   ├── alembic/               # Migrations
│   ├── tests/
│   ├── pyproject.toml
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/                   # Next.js application
│   ├── app/                   # App Router
│   │   ├── (public)/          # Public pages: /, /internships, /internships/[slug]
│   │   ├── (auth)/            # Login, register, forgot-password
│   │   ├── student/           # Student dashboard
│   │   ├── employer/          # Employer dashboard
│   │   └── admin/             # Admin panel
│   ├── components/
│   │   ├── ui/                # shadcn/ui primitives
│   │   └── features/          # Feature-specific components
│   ├── lib/                   # API client, utils, types
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── infra/                      # Deployment & ops
│   ├── docker-compose.prod.yml
│   ├── docker-compose.dev.yml
│   ├── nginx/
│   │   └── nginx.conf
│   ├── scripts/
│   │   ├── deploy.sh
│   │   ├── backup-db.sh
│   │   └── restore-db.sh
│   └── README.md
│
├── docs/                       # Internal docs
│   ├── architecture.md
│   ├── data-model.md
│   ├── api-conventions.md
│   └── deployment.md
│
├── .github/
│   └── workflows/
│       ├── backend-ci.yml
│       ├── frontend-ci.yml
│       └── deploy.yml
│
├── CLAUDE.md                   # This file
├── README.md
└── .gitignore
```

---

## 4. Core Domain Model

A high-level sketch — refine in `docs/data-model.md` as the schema evolves.

**Entities:**
- `User` — base account; one of `student`, `employer`, `admin`.
- `StudentProfile` — university, major, graduation year, CV file, skills, GPA (optional), portfolio links.
- `Employer` — company name, logo, website, industry, size, verification status, contact info.
- `Internship` — title, description, requirements, location (district/division), duration, stipend (BDT range or "unpaid"), category (Engineering/Business/etc.), discipline tags, deadline, posted_by (Employer FK), status (`draft`/`published`/`closed`/`expired`).
- `Application` — student FK, internship FK, status (`submitted`/`viewed`/`shortlisted`/`rejected`/`accepted`), cover letter, applied_at.
- `SavedInternship` — student bookmarks.
- `University` — reference table seeded with major BD universities (BUET, DU, NSU, BRACU, IUT, RUET, KUET, CUET, etc.).
- `Industry` / `Discipline` — reference taxonomies.

**Key indexes:**
- Full-text search index on `Internship(title, description, discipline_tags)`.
- Composite index on `Internship(status, deadline, category)` for the main listing query.
- Index on `Application(student_id, status)` and `Application(internship_id, status)`.

---

## 5. Key Conventions

### Backend (Python / FastAPI)
- **Type everything.** All function signatures, return types, Pydantic schemas. Run `mypy --strict` in CI.
- **Routes are thin.** Endpoints validate input, call a service function, return a response. Business logic lives in `app/services/`.
- **Async by default.** Use `async def` for routes and DB calls. Use `AsyncSession` from SQLAlchemy 2.0.
- **Schemas separate from models.** Pydantic schemas in `app/schemas/`, SQLAlchemy models in `app/models/`. Never expose models directly.
- **Versioned API.** All routes under `/api/v1/`. Breaking changes go in `/api/v2/`.
- **Errors:** raise `HTTPException` with structured detail dicts: `{"code": "INTERNSHIP_NOT_FOUND", "message": "..."}`.
- **Migrations:** every schema change needs an Alembic migration. Never edit a committed migration; add a new one.
- **Tests:** pytest + httpx async client. Aim for service-layer coverage > 70% before each release.
- **Linting:** `ruff` (lint + format), `mypy --strict`.

### Frontend (Next.js / TypeScript)
- **App Router only.** No `pages/` directory.
- **Server Components by default.** Add `"use client"` only when necessary (forms, interactivity, hooks).
- **Data fetching:** server components fetch directly from the API; client components use TanStack Query for mutations and client-side fetches.
- **Forms:** `react-hook-form` + `zod` resolvers. Schema lives next to the form.
- **API client:** typed wrapper in `lib/api.ts`. Generate types from the FastAPI OpenAPI spec when feasible (`openapi-typescript`).
- **Styling:** Tailwind utilities + shadcn/ui components. No CSS-in-JS, no separate `.css` files except `globals.css`.
- **State:** prefer URL state and server state. Use Zustand only if a genuine global client state need emerges.
- **Linting:** ESLint + Prettier; `tsc --noEmit` in CI.

### General
- **Conventional commits:** `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`. Used by changelog tooling later.
- **Branch naming:** `feat/internship-search`, `fix/login-redirect`. Always PR into `main`; no direct pushes.
- **Secrets:** never commit. Use `.env.example` files; real values live in the deployment host or GitHub Actions secrets.
- **Bangladesh-specific:**
  - Currency: BDT (Tk) primary, but show "Unpaid" / "Stipend negotiable" as common options.
  - Phone: store as E.164 (`+8801XXXXXXXXX`); validate accordingly.
  - Locations: districts and divisions of Bangladesh. Seed a reference table.
  - Date/time: store as UTC, display in `Asia/Dhaka` (UTC+6).
  - Language: English for v1, but design copy and DB to allow Bangla labels in v2 (`name_en`, `name_bn`).

---

## 6. Working Agreements with Claude Code

When Claude Code is working on this repo, please follow these rules:

1. **Read before writing.** Before adding a feature or changing structure, read the relevant existing files. Don't recreate something that already exists.
2. **Stay in scope.** If asked to fix the search endpoint, don't refactor the auth system as a side quest. Surface unrelated issues as a note at the end.
3. **Migrations matter.** If a model changes, generate an Alembic migration in the same change. Don't leave the schema and model out of sync.
4. **Update types both sides.** If a backend response shape changes, update the frontend types/API client in the same PR.
5. **Tests for new logic.** Anything in `app/services/` or non-trivial frontend logic should have at least one test.
6. **Ask before destructive ops.** Never `DROP TABLE`, never delete migration files, never force-push, never `rm -rf` outside `node_modules`/`__pycache__`/`.next`.
7. **Prefer boring.** Don't introduce a new library when an existing one in the stack already solves the problem. If you do propose a new dependency, justify it briefly.
8. **No silent secrets.** If a feature needs a new env var, add it to both `.env.example` files and mention it in the PR description.
9. **Document as you go.** Non-obvious decisions go in `docs/architecture.md` or as a comment with `# NOTE:`.
10. **Mind the context.** This is a Bangladesh-facing product. Defaults (currency, phone format, date format, holidays) should reflect that.

---

## 7. Local Development

### Prerequisites
- Python 3.11+
- Node.js 20+
- Docker + Docker Compose
- `uv` (recommended) or `pip` for Python deps
- `pnpm` (recommended) or `npm` for JS deps

### First-time setup
```bash
# Clone
git clone git@github.com:<your-org>/internbd.git
cd internbd

# Start Postgres + Redis
docker compose -f infra/docker-compose.dev.yml up -d

# Backend
cd backend
uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env   # then fill in values
alembic upgrade head
python -m app.db.seed   # seed universities, districts, taxonomies
uvicorn app.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
pnpm install
cp .env.example .env.local
pnpm dev   # http://localhost:3000
```

> **Reminder for the vibe-coding flow:** always activate the Python virtualenv (`source .venv/bin/activate`) before running backend commands. If you see "command not found" or "module not found," that's almost always the cause.

### Useful commands
```bash
# Backend
alembic revision --autogenerate -m "add internship featured flag"
alembic upgrade head
ruff check . && ruff format .
mypy app
pytest -x

# Frontend
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

---

## 8. Deployment Guideline

This section is the canonical deployment reference for our **single self-hosted server** setup. Everything — backend API, frontend, Postgres, Redis, worker, Nginx — runs on one machine in our own infrastructure, orchestrated with Docker Compose. Keep this section updated as infra evolves.

### 8.1 Architecture at a glance

```
                        Internet
                           │
                           ▼
                    ┌─────────────┐
                    │ Cloudflare  │  (proxied DNS, TLS at edge,
                    │  (orange    │   DDoS protection, caching,
                    │   cloud)    │   origin IP hidden)
                    └──────┬──────┘
                           │  HTTPS (Cloudflare ↔ origin)
                           ▼
              ┌────────────────────────┐
              │   Our server (BD)      │
              │   Ubuntu 22.04/24.04   │
              │                        │
              │  ┌──────────────────┐  │
              │  │ Nginx (host)     │  │  ← TLS termination,
              │  │ :80, :443        │  │    routes by hostname:
              │  └────┬────────┬────┘  │    internbd.com → frontend
              │       │        │       │    api.internbd.com → backend
              │       ▼        ▼       │
              │  ┌────────┐ ┌────────┐ │
              │  │frontend│ │backend │ │  ← Docker containers,
              │  │ :3000  │ │ :8000  │ │    bound to 127.0.0.1 only
              │  └────────┘ └───┬────┘ │
              │                 │      │
              │  ┌────────┐ ┌───▼────┐ │
              │  │ worker │ │postgres│ │  ← Docker network only,
              │  └────┬───┘ │  :5432 │ │    no host port exposure
              │       │     └────────┘ │
              │       ▼                │
              │  ┌────────┐            │
              │  │ redis  │            │
              │  │  :6379 │            │
              │  └────────┘            │
              └────────────────────────┘
```

**Key principles:**
- **Cloudflare is the only thing the public internet talks to.** The origin server's real IP is never advertised. Cloudflare's IP ranges are the only ones allowed through the firewall on 80/443.
- **Nginx on the host** (not in a container) handles TLS and routes traffic to the right Docker service by hostname.
- **Application containers bind to `127.0.0.1`**, never `0.0.0.0`. Postgres and Redis don't expose host ports at all — they're reachable only from other containers on the Docker network.
- **One Docker Compose file** defines the entire stack. `docker compose up -d` brings everything up; `docker compose down` takes it all down.

### 8.2 Environments

| Env | Purpose | Branch | Where |
|---|---|---|---|
| **dev** | Local laptop | any | `localhost` via `docker-compose.dev.yml` |
| **staging** | Pre-prod testing | `staging` | Same server, separate Compose project + subdomains |
| **prod** | Live | `main` | Same server, prod Compose project |

Running staging on the same box is fine for v1 — it uses a separate Docker Compose project name (`internbd-staging`), separate volumes, separate ports bound to loopback, and separate Nginx vhosts. If staging starts interfering with prod, we move it to a second machine.

### 8.3 Domains

- `internbd.com` and `www.internbd.com` → frontend
- `api.internbd.com` → backend API
- `staging.internbd.com` → staging frontend
- `api-staging.internbd.com` → staging backend

All four DNS records point to the **same server IP**, all proxied through Cloudflare (orange cloud). Nginx routes by hostname.

**Cloudflare setup:**
1. Add `internbd.com` to Cloudflare, change nameservers at the registrar.
2. Create A records for `@`, `www`, `api`, `staging`, `api-staging` → server's public IP. All proxied.
3. SSL/TLS mode: **Full (strict)**. This requires a real cert on the origin (Let's Encrypt handles that).
4. Edge Certificates: Always Use HTTPS = on, Min TLS = 1.2, HSTS = on (after verifying everything works).
5. Firewall: create an IP Access Rule allowing only Cloudflare IPs to reach the origin (see §8.5).

> **Gotcha during initial cert issuance:** Let's Encrypt's HTTP-01 challenge needs to reach the origin directly. Either temporarily switch the DNS record to "DNS only" (gray cloud) while issuing the cert, then flip back to proxied — or use the DNS-01 challenge with Cloudflare's API token (cleaner, supports wildcards). The DNS-01 path is recommended.

### 8.4 What we need to know about the server

Before the first deploy, fill these in (and update this section):

- [ ] **OS and version:** _e.g., Ubuntu 24.04 LTS_
- [ ] **CPU / RAM / disk:** _e.g., 4 vCPU / 8 GB / 100 GB SSD_
- [ ] **Public IP:** static or dynamic? If dynamic, we need a DDNS updater or Cloudflare API script.
- [ ] **Network:** is the server behind NAT? If so, port forwarding for 80/443 must be configured on the router/firewall.
- [ ] **ISP:** any blocked inbound ports? (Some BD ISPs block 80/443 on residential plans — Cloudflare Tunnel is the workaround if so.)
- [ ] **Physical access / remote console:** how do we recover if SSH breaks?
- [ ] **Backup power / UPS:** for an office server, this matters.
- [ ] **Existing services on the box:** anything else running we need to coexist with?

If the server is behind NAT or on an ISP that blocks inbound ports, **use Cloudflare Tunnel** instead of direct port forwarding. It's a small daemon (`cloudflared`) that makes an outbound connection to Cloudflare and tunnels traffic back — no inbound ports needed, no public IP needed, and the origin stays completely hidden. This is often the cleanest path for self-hosted BD setups.

### 8.5 One-time server setup

```bash
# === As root, on a fresh Ubuntu 22.04/24.04 ===

# 1. Create a deploy user
adduser deploy
usermod -aG sudo deploy
mkdir -p /home/deploy/.ssh
# Copy your public key into /home/deploy/.ssh/authorized_keys
chown -R deploy:deploy /home/deploy/.ssh
chmod 700 /home/deploy/.ssh
chmod 600 /home/deploy/.ssh/authorized_keys

# 2. Harden SSH (/etc/ssh/sshd_config)
#    PermitRootLogin no
#    PasswordAuthentication no
#    PubkeyAuthentication yes
systemctl restart ssh

# 3. Firewall — only allow SSH + Cloudflare on 80/443
apt update && apt install -y ufw
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
# Allow only Cloudflare IPs on 80/443
for ip in $(curl -s https://www.cloudflare.com/ips-v4); do
  ufw allow from $ip to any port 80 proto tcp
  ufw allow from $ip to any port 443 proto tcp
done
for ip in $(curl -s https://www.cloudflare.com/ips-v6); do
  ufw allow from $ip to any port 80 proto tcp
  ufw allow from $ip to any port 443 proto tcp
done
ufw enable

# 4. Install Docker + Compose plugin
curl -fsSL https://get.docker.com | sh
usermod -aG docker deploy

# 5. Install Nginx + certbot (with Cloudflare DNS plugin for DNS-01 challenge)
apt install -y nginx certbot python3-certbot-dns-cloudflare

# 6. Cloudflare API credentials for certbot
mkdir -p /root/.secrets
cat > /root/.secrets/cloudflare.ini <<EOF
dns_cloudflare_api_token = <your-cloudflare-api-token-with-Zone:DNS:Edit>
EOF
chmod 600 /root/.secrets/cloudflare.ini

# 7. Issue certs (one cert covering all our hostnames)
certbot certonly \
  --dns-cloudflare \
  --dns-cloudflare-credentials /root/.secrets/cloudflare.ini \
  -d internbd.com -d www.internbd.com \
  -d api.internbd.com \
  -d staging.internbd.com -d api-staging.internbd.com \
  --email ops@internbd.com --agree-tos --no-eff-email

# Auto-renewal is set up by the certbot package (systemd timer).

# 8. Set timezone for sane logs
timedatectl set-timezone Asia/Dhaka

# 9. Enable unattended security upgrades
apt install -y unattended-upgrades
dpkg-reconfigure -plow unattended-upgrades
```

### 8.6 Application deployment

```bash
# === As the deploy user ===
su - deploy

# 1. Clone the repo
git clone git@github.com:<your-org>/internbd.git
cd internbd

# 2. Create the prod env file (NOT committed)
cp infra/.env.prod.example infra/.env.prod
# Fill in: POSTGRES_PASSWORD, JWT_SECRET, RESEND_API_KEY,
# NEXT_PUBLIC_API_URL=https://api.internbd.com, etc.
chmod 600 infra/.env.prod

# 3. Bring up the stack
docker compose -f infra/docker-compose.prod.yml --env-file infra/.env.prod up -d

# 4. Run migrations
docker compose -f infra/docker-compose.prod.yml exec backend alembic upgrade head

# 5. Seed reference data (universities, districts, taxonomies)
docker compose -f infra/docker-compose.prod.yml exec backend python -m app.db.seed

# 6. Install the Nginx vhosts
sudo cp infra/nginx/internbd.com.conf /etc/nginx/sites-available/
sudo cp infra/nginx/api.internbd.com.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/internbd.com.conf /etc/nginx/sites-enabled/
sudo ln -s /etc/nginx/sites-available/api.internbd.com.conf /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx

# 7. Smoke test
curl -I https://internbd.com
curl https://api.internbd.com/api/v1/health
```

### 8.7 `docker-compose.prod.yml` (summary)

| Service | Image / Build | Ports | Notes |
|---|---|---|---|
| `frontend` | Built from `frontend/Dockerfile` (Next.js standalone output) | `127.0.0.1:3000:3000` | Loopback only — Nginx fronts it. |
| `backend` | Built from `backend/Dockerfile` (Gunicorn + Uvicorn workers) | `127.0.0.1:8000:8000` | Loopback only. |
| `worker` | Same image as backend, different command (`arq app.worker.WorkerSettings`) | none | Background jobs. |
| `postgres` | `postgres:16-alpine` | none (Docker network only) | Volume: `pgdata`. |
| `redis` | `redis:7-alpine` with AOF | none (Docker network only) | Volume: `redisdata`. |
| `backup` | Tiny alpine + cron | none | Nightly `pg_dump`, encrypts, ships off-site. |

**Critical:** Postgres and Redis must NOT have a `ports:` mapping. They're reachable only from sibling containers via the Docker network. The `backend` and `worker` services connect using `postgres://internbd:...@postgres:5432/internbd` and `redis://redis:6379/0`.

### 8.8 Nginx vhost sketch

```nginx
# /etc/nginx/sites-available/internbd.com.conf
server {
    listen 443 ssl http2;
    server_name internbd.com www.internbd.com;

    ssl_certificate     /etc/letsencrypt/live/internbd.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/internbd.com/privkey.pem;

    # Recover real client IP from Cloudflare
    set_real_ip_from 173.245.48.0/20;  # ... add all CF ranges, or use a managed include
    real_ip_header CF-Connecting-IP;

    client_max_body_size 10M;  # CV uploads

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto https;
    }
}

server {
    listen 80;
    server_name internbd.com www.internbd.com;
    return 301 https://$host$request_uri;
}
```

The `api.internbd.com.conf` is identical except it proxies to `127.0.0.1:8000` and has `client_max_body_size 25M;` for file uploads to the API.

### 8.9 Routine deploys

GitHub Actions on push to `main` does:

1. **Lint + typecheck + test** — backend (`ruff`, `mypy`, `pytest`) and frontend (`eslint`, `tsc --noEmit`, `vitest`).
2. **Build images** — backend and frontend, push to GHCR (`ghcr.io/<org>/internbd-backend:<sha>`, `...-frontend:<sha>`).
3. **SSH into the server** as `deploy` (key stored in GitHub Secrets), then:
   ```bash
   cd ~/internbd
   git pull
   docker compose -f infra/docker-compose.prod.yml pull backend frontend worker
   docker compose -f infra/docker-compose.prod.yml exec -T backend alembic upgrade head
   docker compose -f infra/docker-compose.prod.yml up -d --no-deps backend frontend worker
   ```
4. **Smoke test** — `curl https://api.internbd.com/api/v1/health` and `curl -I https://internbd.com` must return 200. If either fails, the workflow alerts and stops.

Migrations run **before** the new containers swap in. They must always be backwards-compatible with the previous app version (additive only — add columns, don't drop or rename in a single deploy). Two-phase changes for renames/drops.

### 8.10 Backups

The `backup` container runs nightly at 02:30 Asia/Dhaka:

1. `pg_dump --format=custom` of the prod DB → `/backups/internbd-YYYY-MM-DD.dump`.
2. Encrypt with `age` using a public key (private key stored offline, e.g., on a hardware token and a printed paper backup).
3. Ship to **two** off-site destinations:
   - **Primary:** an S3-compatible object store (Cloudflare R2, Backblaze B2, or Wasabi — all cheap, all fine). 30-day retention.
   - **Secondary:** a separate physical machine (your laptop, a NAS, another office server) via `rsync` over SSH. 7-day retention.
4. **Local retention** on the server: 7 days, then auto-deleted.

**Why two destinations:** the whole point of self-hosting is that we own the data, but it also means we own the failure modes — disk failure, fire, theft, ransomware. One off-site copy is not enough; two uncorrelated copies is the minimum for a system you actually trust.

**Restore drill:** monthly. Pull the latest backup to a clean test environment, restore it, run the test suite against it, confirm row counts match a reference. Document the runbook in `docs/deployment.md`. **A backup that has never been restored is not a backup.**

User-uploaded files (CVs, logos) live on a Docker named volume on the host. They're included in the nightly backup as a `tar.gz` alongside the DB dump.

### 8.11 Secrets management

- **Local dev:** `.env` files, gitignored.
- **GitHub Actions:** repo Secrets, with separate `staging` and `production` environments and required-reviewer protection on `production`.
- **Server:** `infra/.env.prod` owned by `deploy:deploy`, mode `600`. Never in git.
- **Cloudflare API token, age private key, SSH keys:** stored in a password manager (1Password/Bitwarden) plus an offline paper backup for the age key.
- **Rotation:** JWT signing keys and DB passwords every 6 months. Document the rotation steps in `docs/deployment.md`.

### 8.12 Observability

- **Errors:** Sentry SDK in both backend and frontend (free tier is generous).
- **Uptime:** external service pinging `https://internbd.com` and `https://api.internbd.com/api/v1/health` every minute. **Must be external** — UptimeRobot, BetterStack, or Healthchecks.io free tier. A self-hosted uptime monitor on the same server can't tell you when the server is down.
- **Analytics:** Plausible (self-hosted in the same Compose stack, or cloud) — privacy-friendly, no cookie banner needed.
- **Logs:** `docker compose logs` is fine for v1. If/when log volume justifies it, add Loki + Grafana to the Compose stack.
- **Resource monitoring:** `htop`, `docker stats`, and a simple Netdata container for v1. Set Cloudflare email alerts for traffic spikes.

### 8.13 Rollback

- **App code:** redeploy the previous image tag. `docker compose pull backend:<previous-sha> && docker compose up -d backend frontend worker`.
- **Migrations are forward-only.** If a migration is the problem, write a new corrective migration rather than reversing. This is why migrations must always be backwards-compatible with the previous app version.
- **Database:** restore from the latest nightly dump (or a manual `pg_dump` taken right before a risky migration). Document the restore command in `docs/deployment.md`.

### 8.14 Cost expectations (monthly, USD, v1 scale)

- Server: **$0** (already owned)
- Bandwidth: depends on ISP plan, but Cloudflare's free CDN caches static assets aggressively, so origin bandwidth is small
- Domain: ~$1/month amortized
- Cloudflare: $0 (free tier)
- Resend: $0 (3k emails/mo free) → $20 once we exceed it
- Sentry: $0 (free tier)
- Off-site backup storage (R2/B2/Wasabi): ~$1/month for v1 volumes
- External uptime monitor: $0 (free tier)
- **Total v1: ~$2–25/month**

Self-hosting on existing hardware turns this into a near-zero marginal cost project. The main cost is operational — someone has to care about the server — which is the trade-off you're explicitly accepting.

### 8.15 Risks of self-hosting (eyes open)

These are real and worth tracking:

1. **Power and internet outages** — affects availability directly. Mitigation: UPS, monitor uptime, have a documented plan for "the office is down for 6 hours."
2. **Hardware failure** — disks fail, RAM goes bad. Mitigation: backups (already covered), and a documented "rebuild on a new machine" runbook.
3. **The bus factor** — if only one person knows how to operate the server, the project is fragile. Mitigation: this CLAUDE.md and `docs/deployment.md` are the antidote. Anyone with SSH access should be able to do a routine deploy.
4. **Security exposure** — a self-hosted box on a residential/office network is a juicier target than a managed service. Mitigation: Cloudflare in front, firewall locked to CF IPs, key-only SSH, unattended security upgrades, fail2ban, no unnecessary services running.
5. **ISP terms of service** — some BD ISPs prohibit running servers on residential connections. Check the contract; consider a business connection or Cloudflare Tunnel as a workaround.
6. **Scaling ceiling** — one box has limits. When traffic justifies it, the migration path is: managed Postgres first (offload the riskiest stateful service), then move the frontend to an edge CDN, then the backend to a managed VM or container service. The Docker Compose setup makes each step incremental.

---

## 9. Roadmap Hints (not commitments)

- **v1 (MVP):** student & employer accounts, internship CRUD, search & filter, applications, email notifications, admin moderation.
- **v1.1:** saved searches, email alerts ("new internships matching your filters"), CV parsing.
- **v2:** matching/ranking (lightweight ML), Bangla UI, employer verification badges, analytics dashboards for employers.
- **v2.1:** university partnerships (white-label career pages), paid employer plans.
- **v3:** mobile apps if web analytics justify it.

---

## 10. Open Questions

Track these as GitHub Issues with the `decision` label:
- Should student profiles be public (SEO benefit) or only visible to employers they apply to (privacy)?
- Do we verify employers manually (slow, trustworthy) or automatically via domain/email checks (fast, weaker)?
- BDT stipend ranges: free-text or structured min/max? Structured enables better filtering but employers may resist.
- How do we handle the "internship → full-time conversion" data later?

---

_Last updated: 2026-04-10_
