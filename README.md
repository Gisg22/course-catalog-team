# Course Catalog

A full-stack course catalog web application built for the *Advanced Web Technologies* course. It lets users browse and filter courses, inspect course details, sign in with JWT-backed sessions, and enroll in courses across a Next.js frontend, a FastAPI backend (REST + GraphQL), and a PostgreSQL database.

> **Current status:** Connected and containerized monorepo baseline from Labs 1–9 (`DEP-01`–`DEP-04`). Video courses, WebSockets, AI features, CI, and `check_all.py` will be added in upcoming stages.

## Repository Structure

```text
course-catalog-team/
├── web/                # Next.js 16 (App Router), React 19, TypeScript, Tailwind, shadcn/ui
│   ├── Dockerfile      # Multi-stage standalone build (node:22-alpine, non-root)
│   └── .dockerignore
├── api/                # FastAPI, SQLAlchemy 2.x, Alembic, Strawberry GraphQL, PyJWT, Argon2id
│   ├── Dockerfile      # Multi-stage build (python:3.13-slim, non-root, /data/videos)
│   ├── .dockerignore
│   ├── entrypoint.sh   # Runs migrations, idempotent seed, then uvicorn
│   └── seed_db.py      # Idempotent startup seeder (preserves existing data)
├── db/                 # PostgreSQL schema, seed, queries, and Lab 6 experiment scripts
├── docs/
│   ├── PROPOSAL.md     # Project proposal (stage 2)
│   ├── ARCHITECTURE.md # Diagrams, permissions, threat table, and decisions from Labs 1–9
│   ├── DEMO.md         # 7-minute defense demonstration script
│   ├── AI_USE.md       # Notes on AI assistant usage
│   └── TEAM.md         # Team roles and requirement ownership
├── docker-compose.yml  # db (PostgreSQL 18) + api + web + named volumes
├── .env.example        # Shared environment variable template (no secrets)
├── .gitattributes      # Keeps *.sh scripts on LF line endings for Linux containers
├── .gitignore          # Unified ignore rules (.env, .venv, node_modules, .next, .idea)
└── README.md
```

## Quick Start with Docker Compose (Recommended)

Requires **Docker** and **Docker Compose v2**.

```bash
git clone <REPOSITORY_URL>
cp .env.example .env
# Generate a 256-bit secret key and paste it into .env as SECRET_KEY=...
python -c "import secrets; print(secrets.token_hex(32))"
docker compose up --build
```

On first start, `api` automatically runs `alembic upgrade head` and idempotent demo seeding (`seed_db.py`), then starts `uvicorn`. Use `docker compose up --build --wait` to wait until all services report healthy.

- `docker compose down` followed by `docker compose up` **preserves** database data and the `videos` volume.
- `docker compose down -v` followed by `docker compose up` **resets** to a clean database seeded with demo data.

> Leaving `SECRET_KEY` empty in `.env` intentionally causes `api` to exit with a validation error (`SEC-10`, `DEP-04`).

## Addresses

| Service | URL |
|---------|-----|
| Frontend (`web`) | http://localhost:3000 |
| REST API (`api`) | http://localhost:8000 |
| Health check | http://localhost:8000/health |
| OpenAPI / Swagger Docs | http://localhost:8000/docs |
| GraphiQL | http://localhost:8000/graphql |

*(PostgreSQL is bound to `127.0.0.1:5432` only — not exposed externally.)*

## Demo Accounts (Local Only)

| E-mail | Role | Password |
|--------|------|----------|
| `admin@example.com` | `admin` | `admin-demo-password` |
| `aigerim@example.com` | `student` (student 1) | `aigerim-demo-pass` |
| `daniyar@example.com` | `student` (student 2) | `daniyar-demo-pass` |
| `asel@example.com` | `student` (student 3) | `asel-demo-password` |

## Local Development (Without Docker)

Requires **Python 3.13+**, **Node.js 20+**, and **PostgreSQL 16+** (18 recommended).

1. Copy `.env.example` to `.env`, set `SECRET_KEY`, and set `DATABASE_URL` to your local PostgreSQL instance (`localhost:5432`).
   - Both `api/config.py` and `web/next.config.ts` read from the single root `.env` (`web/next.config.ts` allowlists only `API_URL`, `FRONTEND_ORIGIN`, and `NEXT_PUBLIC_*`).
2. Create the database and role as `postgres`:
   ```sql
   CREATE ROLE catalog_app LOGIN PASSWORD 'change-me';
   CREATE DATABASE course_catalog OWNER catalog_app;
   ```
3. Backend (`api/`):
   ```bash
   cd api
   python -m venv .venv
   # Windows PowerShell: .\.venv\Scripts\Activate.ps1
   # Linux/macOS:        source .venv/bin/activate
   pip install -r requirements.txt
   alembic upgrade head
   python seed_db.py
   fastapi dev main.py
   ```
4. Frontend (`web/`):
   ```bash
   cd web
   npm ci
   npm run dev
   ```

## Verification Scripts (Labs 1–9)

Run the existing `try_*.py` and scanner scripts from `api/` while PostgreSQL and the API server are running:

```bash
cd api
python try_auth.py
python try_access.py
python try_graphql.py
python try_graphql_access.py
python try_errors.py
python try_n_plus_1.py
python scan_routes.py
python scan_graphql.py
```

*A unified root `check_all.py` script and GitHub Actions CI workflow (with badge) will be added in upcoming stages.*

## Documentation

- [Architecture & Lab 1–9 Notes](docs/ARCHITECTURE.md)
- [Project Proposal](docs/PROPOSAL.md)
- [Demo Script](docs/DEMO.md)
- [Team & Roles](docs/TEAM.md)
- [AI Use Log](docs/AI_USE.md)
