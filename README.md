# Course Catalog

A full-stack course catalog web application built for the *Advanced Web Technologies* course. It lets users browse and filter courses, inspect course details, sign in with JWT-backed sessions, and enroll in courses across a Next.js frontend, a FastAPI backend (REST + GraphQL), and a PostgreSQL database.

> **Current status:** Connected monorepo baseline from Labs 1–9 (not yet containerized). Docker Compose, video courses, WebSockets, AI features, and `check_all.py` will be added in upcoming stages.

## Repository Structure

```text
course-catalog-team/
├── web/                # Next.js 16 (App Router), React 19, TypeScript, Tailwind, shadcn/ui
├── api/                # FastAPI, SQLAlchemy 2.x, Alembic, Strawberry GraphQL, PyJWT, Argon2id
├── db/                 # PostgreSQL schema, seed, queries, and Lab 6 experiment scripts
├── docs/
│   ├── PROPOSAL.md     # Project proposal (stage 2)
│   ├── ARCHITECTURE.md # Diagrams, permissions, threat table, and decisions from Labs 1–9
│   ├── DEMO.md         # 7-minute defense demonstration script
│   ├── AI_USE.md       # Notes on AI assistant usage
│   └── TEAM.md         # Team roles and requirement ownership
├── .env.example        # Shared environment variable template (no secrets)
├── .gitignore          # Unified ignore rules (.env, .venv, node_modules, .next, .idea)
└── README.md
```

## Quick Start (Local Development)

### Prerequisites

- **Python 3.13+** (for `api/`)
- **Node.js 20+** and `npm` (for `web/`)
- **PostgreSQL 16+** (PostgreSQL 18 recommended)

### 1. Environment variables

Copy the template in the repository root and fill in your local values:

```bash
cp .env.example .env
# Generate a 256-bit secret key and paste it into .env as SECRET_KEY=...
python -c "import secrets; print(secrets.token_hex(32))"
```

Both `api/` and `web/` read from this single root `.env` file:
- `api/config.py` loads `../.env` with `extra="ignore"`.
- `web/next.config.ts` allowlists only `API_URL`, `FRONTEND_ORIGIN`, and `NEXT_PUBLIC_*` from `../.env` so API secrets are never loaded into Next.js.

### 2. Database setup

Once, as the `postgres` superuser, create the role and database:

```sql
CREATE ROLE catalog_app LOGIN PASSWORD 'change-me';
CREATE DATABASE course_catalog OWNER catalog_app;
```

*(For the standalone Lab 6 SQL scripts in `db/`, see `db/schema.sql`, `db/seed.sql`, and `db/queries.sql`.)*

### 3. Backend (`api/`)

```bash
cd api
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux/macOS:        source .venv/bin/activate
pip install -r requirements.txt

alembic upgrade head
psql -h localhost -U catalog_app -d course_catalog -v ON_ERROR_STOP=1 -f seed.sql
python seed_users.py
fastapi dev main.py
```

> `seed.sql` also clears `users`; after running it, always run `python seed_users.py`.

### 4. Frontend (`web/`)

In a second terminal:

```bash
cd web
npm install
npm run dev
```

## Local Addresses

| Service | URL |
|---------|-----|
| Frontend (`web`) | http://localhost:3000 |
| REST API (`api`) | http://localhost:8000 |
| OpenAPI / Swagger Docs | http://localhost:8000/docs |
| GraphiQL | http://localhost:8000/graphql |

## Demo Accounts (Local Only)

| E-mail | Role | Password |
|--------|------|----------|
| `admin@example.com` | `admin` | `admin-demo-password` |
| `aigerim@example.com` | `student` (student 1) | `aigerim-demo-pass` |
| `daniyar@example.com` | `student` (student 2) | `daniyar-demo-pass` |
| `asel@example.com` | `student` (student 3) | `asel-demo-password` |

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
