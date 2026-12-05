# SlotWise

SlotWise is a responsive appointment-booking app for clinics and service centers. Customers register, browse future availability, book appointments, reschedule/cancel, and view their own history. Administrators manage schedules and all bookings.

## Features
- JWT login/registration with user/admin roles and scrypt password hashes
- UTC PostgreSQL schema managed by reversible Alembic migrations
- Transactional booking/rescheduling with row locks, overlap checks and a partial unique index to prevent double booking
- Search/filter/pagination, booking cutoff rules, admin schedule generation, booking management and utilisation metrics
- React 18/Vite responsive UI, field validation, confirmation dialogs and accessible status/toast messages

## Stack and data model
FastAPI, Pydantic v2, SQLAlchemy 2, PostgreSQL 16, psycopg 3, Alembic and PyJWT; React 18, React Router, Vite, Vitest and React Testing Library. Tables are `users`, `services`, `slots` and `bookings`; see the [ER diagram and constraints](docs/DATABASE.md).

## Quick start (Docker)
1. Copy `.env.example` to `.env`. Set a random `JWT_SECRET` (32+ characters), a strong `ADMIN_PASSWORD`, and a local `POSTGRES_PASSWORD`. Use alphanumeric DB passwords or URL-encode special characters in connection strings.
2. Run `docker compose up --build` from this directory. PostgreSQL is published on host port 5433 (5432 was already occupied on the build workstation), the API on 8000 and the web app on 8081.
3. Open <http://localhost:8081>. The API health check is <http://localhost:8000/api/health>; interactive docs are <http://localhost:8000/docs>.

Seeding is on by default in Compose (`SEED_DEMO=true`): the configured admin is created and demo services/slots are added idempotently. Admin sign-in uses exactly the `ADMIN_EMAIL` and `ADMIN_PASSWORD` values in `.env`; there is no built-in production credential. Set `SEED_DEMO=false` to skip seed data.

## Local development
Start the Compose PostgreSQL service, copy `.env.example` to `.env`, install backend dependencies, migrate and seed, then run Uvicorn. In another terminal install frontend packages and start Vite.

```powershell
docker compose up -d postgres
Set-Location backend
python -m pip install -r requirements-dev.txt
alembic upgrade head
python scripts/seed.py
python -m uvicorn app.main:app --reload --port 8000

# another terminal
Set-Location frontend
npm.cmd install
npm.cmd run dev
```

Vite is served at `http://localhost:5173` and proxies `/api` to localhost:8000. Migrations can be upgraded with `alembic upgrade head` and rolled back with `alembic downgrade base`. Schema creation is migration-only; the application does not call `create_all`.

## Configuration
Copy `.env.example` to `.env` and configure values before running.

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | SQLAlchemy PostgreSQL connection string |
| `TEST_DATABASE_URL` | Separate PostgreSQL test DB connection string |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Compose database initialization |
| `JWT_SECRET`, `JWT_MINUTES` | Signing secret and token lifetime |
| `ADMIN_EMAIL`, `ADMIN_PASSWORD` | Seeded administrator login |
| `CANCEL_CUTOFF_HOURS` | User cancel/reschedule cutoff (default 2) |
| `CORS_ORIGINS` | Comma-separated allowed browser origins |
| `SEED_DEMO` | Compose seed toggle, default true |

`CANCEL_CUTOFF_HOURS` also configures the UI tooltip/disabled state. All timestamps are stored in UTC; times are displayed in browser-local time. Bulk schedule windows are interpreted as UTC.

## Tests
- Backend: create the separate test database (`slotwise_test` is initialized by a fresh Compose volume), set `JWT_SECRET`, `DATABASE_URL` and `TEST_DATABASE_URL`, then run `python -m pytest -v` from `backend`.
- Frontend: run `npm test` from `frontend`; `npm run build` creates the production assets.
- See [testing notes](docs/TESTING.md).

## API and business rules
All API routes are under `/api`; endpoint details and examples are in [docs/API.md](docs/API.md), with automatic Swagger UI at `/docs`. A slot is available only if active, future and unbooked. Users cannot double-book a slot or overlap their own confirmed bookings. Rescheduling is atomic and same-service only. User cancellations/reschedules inside the cutoff are blocked; admins can override. Cancelling an already-cancelled/completed booking returns 409. Admin deletion of a slot with any booking returns 409; deactivation retains confirmed bookings.

## Project structure
`backend/app` contains models, schemas, routers, dependencies and service logic; `backend/migrations` contains Alembic revisions; `backend/tests` contains API/service tests. `frontend/src` holds the SPA, pages, components and tests. The `docs` folder contains architecture, schema, API, security and demo notes.

## Known limitations
No password reset/email delivery or login rate limiting is included. Bulk-generated time windows use UTC. The administrator schedule page lists upcoming slots (past slots remain in history but are not shown there).
