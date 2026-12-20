# Architecture & Design Decisions

> Baseline consolidated from the Lab 1–9 READMEs (`web/`, `api/`, `db/`). Update this file as the team implements Stages 10–15.

## System Overview

| Layer | Directory | Current Baseline (Labs 1–9) |
|-------|-----------|-----------------------------|
| Frontend | `web/` | Next.js 16 (App Router), React 19, TypeScript (strict), Tailwind CSS, shadcn/ui, SWR; pages `/`, `/about`, `/courses`, `/courses/[id]`, `/filter`, `/login`, `/account`; `httpOnly`/`Secure`/`SameSite=Lax` session cookie, `proxy.ts`, `verifySession()` DAL |
| Backend | `api/` | FastAPI, Pydantic v2, Strawberry GraphQL (DataLoader, `userErrors`), `services.py`, Problem Details (`problem.py`), `X-SQL-Queries` (`counter.py`), JWT login (`PyJWT`) with Argon2id (`pwdlib`) |
| Database | `db/` + `api/alembic/` | PostgreSQL, SQLAlchemy 2.x, Alembic (`0001`–`0004`), `psycopg` 3; Lab 6 SQL scripts & experiments in `db/` |

### Shared Configuration

A single `.env` file lives at the repository root (`.env.example` holds the template with no secrets):
- `api/config.py` loads `../.env` relative to itself with `extra="ignore"`.
- `web/next.config.ts` reads only `API_URL`, `FRONTEND_ORIGIN`, and `NEXT_PUBLIC_*` keys from `../.env` so backend secrets never enter Next.js or the browser bundle.

## ER Diagram (Current Baseline — Lab 6–9)

```mermaid
erDiagram
    COURSES ||--o{ ENROLLMENTS : "course enrollments"
    STUDENTS ||--o{ ENROLLMENTS : "student enrollments"
    STUDENTS ||--o| USERS : "optional account"

    COURSES {
        text id PK "course slug"
        text title
        text description
        integer credits
        boolean is_elective
        integer likes
        text level
    }

    STUDENTS {
        bigint id PK
        text name
        text email UK
    }

    ENROLLMENTS {
        bigint id PK
        text course_id FK
        bigint student_id FK
        timestamptz enrolled_at
    }

    USERS {
        bigint id PK
        text email UK
        text password_hash
        text role
        bigint student_id FK
    }
```

*(Note: verify `users` columns against `api/models.py` and `api/alembic/versions/0004_create_users.py` when adding Stage 11 lesson/video/embedding tables.)*

## Frontend Baseline (Labs 1–2 & 9)

- **File-Based Routing (App Router):** `/`, `/about`, `/courses`, `/courses/[id]`, `/filter`, `/login`, `/account`
- **Server & Client Components:** Server Components by default; Client Components (`'use client'`) for `LikeButton.tsx`, `EnrollForm.tsx`, `ElectiveFilter.tsx`
- **UI & States:** shadcn/ui (`Card`, `Button`), responsive grid (`grid-cols-1 sm:grid-cols-2 lg:grid-cols-3`), `loading.tsx`, `error.tsx`, `not-found.tsx`
- **Session handling:** Server Action sign-in, `proxy.ts` optimistic cookie check, `verifySession()` in `lib/dal.ts` calling `GET /me`

## Access Matrix (Lab 9 Baseline)

From `api/try_access.py` (14 of 14 as expected). `-`: the administrator has no student profile.

| Request | Anonymous | Student | Administrator |
|---------|-----------|---------|---------------|
| `GET /courses` | 200 | 200 | 200 |
| `GET /me` | 401 | 200 | 200 |
| `GET /enrollments` | 401 | 403 | 200 |
| `POST /enrollments`, for yourself | 401 | 201 | - |
| `POST /enrollments`, for another | 401 | 403 | 201 |

### Open Spots to Close (from `scan_routes.py` and `scan_graphql.py`)

| Route or field | Verdict | Planned fix |
|----------------|---------|-------------|
| `GET /` | by design: public status root | keep open |
| `GET /courses` | by design: public catalog | keep open |
| `GET /courses/{id}` | by design: public course details | keep open |
| `POST /courses/{id}/like` | open hole | require `CurrentUser` |
| `POST /students` | open hole | restrict with `AdminUser` |
| `GET /students/{id}` | open hole | require `CurrentUser` + `can_access_student` |
| `GET /students/{id}/enrollments` | open hole | require `CurrentUser` + `can_access_student` |
| `GET /stats/courses` | by design: aggregate counts, no PII | keep open |
| GraphQL `courses`, `course` | by design: public catalog | keep open |
| GraphQL `student` | open hole | `IsAuthenticated` + `can_access_student` |
| GraphQL `enrollments` | open hole | `IsAdmin` |
| GraphQL `Course.enrollments` | open hole | `IsAdmin` |
| GraphQL `Student.enrollments` | open hole | `IsSelfOrAdmin` |
| GraphQL `enroll` | open hole | require auth + `can_access_student` |
| GraphQL `likeCourse` | open hole | `IsAuthenticated` |

## Security Threat Table (Lab 9 Baseline)

| Where | What can break | How it is covered | How it was checked |
|-------|----------------|-------------------|--------------------|
| Login form | User enumeration via error messages or timing; brute-force guessing | Uniform 401 `"Incorrect email or password"` with `WWW-Authenticate: Bearer`; `DUMMY_HASH` verified when e-mail is unknown | `try_auth.py` (6/6), `try_timing.py` (`67.6 ms` vs `68.2 ms` protected vs `5.9 ms` vs `73.7 ms` unprotected) |
| Passwords and key | Plaintext password leak; weak/missing JWT key; leaked `.env` | Argon2id (`PasswordHash.recommended()`, 64 MiB, 3 passes, 4 threads); `Field(min_length=32)` with no default; `.env` in root `.gitignore` | `check_users.py` (4/4), Experiment 1 |
| Token and role | Forged tokens (`alg: none`, wrong key, edited payload, expired, missing `exp`, wrong `iss`); stale admin privileges | Strict `jwt.decode` (`algorithms=["HS256"]`, `issuer="course-catalog-api"`, `require=["exp", "sub", "iss"]`); role fetched from PostgreSQL on every request | `try_tokens.py` (9/9 vs 3/9), Experiment 4 |
| Permissions on objects | BOLA (`studentId` spoofing); forgotten endpoints; GraphQL alternate paths | `require_admin` & `can_access_student` in REST; `IsAuthenticated`, `IsAdmin`, and nullable `IsSelfOrAdmin` on `Student.email` in GraphQL; route scanners | `try_access.py` (14/14), `try_graphql_access.py` (9/9), `scan_routes.py`, `scan_graphql.py` |
| Cookie and Next.js | XSS token theft; CSRF; relying only on proxy check | `httpOnly`, `secure`, `sameSite="lax"`, `path="/"`, `maxAge=900` cookie; `proxy.ts` + `verifySession()` calling `GET /me` | DevTools (`document.cookie === ""`), Experiment 7 |
| Logout and lifetime | Stolen JWT valid until `exp` after cookie deletion | 15-minute `exp` limit; server-side cookie deletion on logout | Experiment 8 |

## Database Notes (Lab 6 Baseline)

### Constraint Violation Log

| # | What we violate | SQLSTATE | Constraint | API response |
|---|-----------------|----------|------------|--------------|
| 1 | NULL in `courses.title` | 23502 | `column "title"` (NOT NULL) | 422 Unprocessable Entity |
| 2 | `courses.credits = 0` | 23514 | `courses_credits_check` | 422 Unprocessable Entity |
| 3 | `courses.likes = -1` | 23514 | `courses_likes_check` | 500 Internal Server Error |
| 4 | One-letter student name | 23514 | `students_name_check` | 422 Unprocessable Entity |
| 5 | Duplicate student email | 23505 | `students_email_key` | 409 Conflict |
| 6 | Duplicate course id | 23505 | `courses_pkey` | 409 Conflict |
| 7 | Repeated enrollment | 23505 | `enrollments_course_id_student_id_key` | 409 Conflict |
| 8 | Nonexistent course enrollment | 23503 | `enrollments_course_id_fkey` | 404 Not Found |
| 9 | Nonexistent student enrollment | 23503 | `enrollments_student_id_fkey` | 404 Not Found (or 422) |
| 10 | Deleting course with enrollments | 23001 | `enrollments_course_id_fkey` | 409 Conflict |
| 11 | Deleting student (cascade) | — | `enrollments_student_id_fkey` (CASCADE) | 204 No Content |

### Index Benchmark (`enrollments.student_id`, `idx_demo`: 500 courses, 20k students, 50k enrollments)

Query: `SELECT * FROM enrollments WHERE student_id = 777;`

| Metric | Before index | After index |
|--------|--------------|-------------|
| Access method | `Seq Scan` | `Bitmap Heap Scan` / `Bitmap Index Scan` |
| Cost | ~1042.00 | ~15.59 |
| Rows Removed by Filter | ~49,997 | 0 |
| Execution Time | ~3.5 ms | ~0.05 ms |

### Normalization, Locking, and Injection Notes (Lab 6 Bonus)

- **Normalization:** Splitting flat registrations into `students`, `courses`, and `enrollments` removes update, delete, and insert anomalies.
- **Lost update & row locks:** Atomic `UPDATE courses SET likes = likes + 1` avoids lost updates by using PostgreSQL row-level locks.
- **SQL injection:** Parameterized queries / ORM treat user input strictly as literal data, never SQL syntax.
- **Transactions:** Creating a student and enrollment inside one transaction rolls back cleanly on FK failure (`read committed` hides uncommitted rows).

## Decisions Recorded So Far

1. **`courses.id` as text slug vs `students.id` as `bigint`:** Human-readable natural IDs for course URLs; surrogate keys for students whose names/emails can change.
2. **`RESTRICT` on `enrollments.course_id`, `CASCADE` on `enrollments.student_id`:** Protects courses with active enrollment history while automatically cleaning up enrollments when a student is deleted.
3. **`timestamptz` and `text`:** Timezone-aware timestamps for global consistency; `text` + `CHECK` avoids arbitrary `varchar(n)` limits in PostgreSQL.
4. **Role read from DB on every request:** One primary-key `SELECT` per authenticated request enables instant privilege revocation when roles change.
5. **Nullable closed GraphQL field (`Student.email`):** Enforcing `IsSelfOrAdmin` on the field protects all query paths without nulling out the entire parent `Student` object.
6. **`verifySession()` in DAL instead of relying on `proxy.ts` alone:** `proxy.ts` only checks cookie presence; `verifySession()` validates the JWT against `GET /me`.

## Experiment Log (Lab 9)

| No. | Experiment | Observation | Cause | Fix |
|-----|------------|-------------|-------|-----|
| 1 | Missing/short key; two password hashes | `ValidationError`; two hashes differ | `min_length=32` with no default; Argon2id uses random salt | Restored 64-hex-char `SECRET_KEY` |
| 2 | Login timing with/without `DUMMY_HASH` | `67.6 ms` vs `68.2 ms` (protected) vs `5.9 ms` vs `73.7 ms` | Skipping hash verification leaks user existence | Kept `DUMMY_HASH` verification in `auth.py` |
| 3 | Forged tokens with signature check off | `9/9` normally vs `3/9` with `verify_signature: False` | Skips HMAC, `exp`, `iss`, and `require` checks | Kept strict verification in `security.py` |
| 4 | Live DB role change with same token | Immediately flips `200`/`403` | `get_optional_user` loads `User` from DB each request | Restored original roles |
| 5 | Owner check removed on `POST /enrollments` | `try_access.py` dropped to `13/14` | Trusted `studentId` from JSON body (BOLA) | Restored `can_access_student` in `main.py` |
| 6 | Field permission vs root permission; non-null | Emails leaked via alternate paths / whole object nulled | Multiple GraphQL paths; error bubbling | Field-level nullable `IsSelfOrAdmin` |
| 7 | Forged cookie; `proxy.ts`-only protection | `307 -> /login` with DAL vs `200` without | `proxy.ts` checks cookie presence only | Kept `verifySession()` in `app/account/page.tsx` |
| 8 | Copied token after logout | Returns `200` on `GET /me` until `exp` | Stateless JWT remains valid until 15-min expiry | Short 15-minute `exp` (no revocation in project scope) |

## Upcoming Decisions to Document (Stages 10–14)

- 403 vs 404 for someone else's objects
- Login rate-limit counter storage and multi-instance behavior
- WebSocket ticket auth and why JWT is excluded from URL
- WebSocket broadcast scaling (`LISTEN/NOTIFY` or Redis)
- Embeddings storage and `SEARCH_MIN_SCORE` calibration
- Video upload/delivery (Next.js body limits, HTTP Range, disk storage, multi-instance behavior)
- Known limitations from specification section 2
