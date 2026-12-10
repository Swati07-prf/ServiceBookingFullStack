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
2. Run `docker compose up --build` from this directory. PostgreSQL is published on the host port set by `POSTGRES_HOST_PORT` (5433 by default), the API on `API_HOST_PORT` (8000 by default) and the web app on 8081. If the PostgreSQL host port is in use, choose a free port and update `DATABASE_URL` and `TEST_DATABASE_URL` in `.env` to match. If the API host port is in use, set `API_HOST_PORT` in `.env` to a free port.
3. Open <http://localhost:8081>. The API health check and interactive docs are at `http://localhost:<API_HOST_PORT>/api/health` and `http://localhost:<API_HOST_PORT>/docs`.

Seeding is on by default in Compose (`SEED_DEMO=true`): the configured admin is created and demo services/slots are added idempotently. Admin sign-in uses exactly the `ADMIN_EMAIL` and `ADMIN_PASSWORD` values in `.env`; there is no built-in production credential. Set `SEED_DEMO=false` to skip seed data.

## Local development
Start the Compose PostgreSQL service, copy `.env.example` to `.env`, install backend dependencies, migrate and seed, then run Uvicorn. In another terminal install frontend packages and start Vite. If port 8000 is already in use, run the API on port 8001 and set `API_PROXY_TARGET` for Vite as shown below.

```powershell
docker compose up -d postgres
Set-Location backend
python -m pip install -r requirements-dev.txt
alembic upgrade head
python scripts/seed.py
python -m uvicorn app.main:app --reload --port 8001

# another terminal
Set-Location frontend
npm.cmd install
$env:API_PROXY_TARGET = "http://localhost:8001"
npm.cmd run dev -- --host 0.0.0.0 --port 8081
```

Vite is served at `http://localhost:8081` and proxies `/api` to the configured API target (default `http://localhost:8000`). Migrations can be upgraded with `alembic upgrade head` and rolled back with `alembic downgrade base`. Schema creation is migration-only; the application does not call `create_all`.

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
| `VITE_API_BASE_URL` | Public API origin for the frontend; leave empty for local `/api` requests |

`CANCEL_CUTOFF_HOURS` also configures the UI tooltip/disabled state. All timestamps are stored in UTC; times are displayed in browser-local time. Bulk schedule windows are interpreted as UTC.

## Public demo deployment (Vercel + Railway)

The frontend is a Vite SPA and the API requires a persistent PostgreSQL database. Deploy the frontend to Vercel and the existing Docker backend plus PostgreSQL to Railway.

### 1. Deploy the API and database on Railway

1. Create a Railway project and add a PostgreSQL service.
2. Add a service from this GitHub repository. Set its **Root Directory** to `/backend` so Railway builds `backend/Dockerfile`, then generate a public domain for the service.
3. Configure the backend service variables:
   - `DATABASE_URL`: reference the PostgreSQL service's `DATABASE_URL` (for example `${{Postgres.DATABASE_URL}}` if the database service is named `Postgres`). Standard `postgres://` and `postgresql://` URLs are converted to the installed psycopg driver automatically.
   - `JWT_SECRET`: a unique random value of at least 32 characters.
   - `ADMIN_EMAIL` and `ADMIN_PASSWORD`: set the demo administrator credentials. Use a strong password; do not commit it.
   - `SEED_DEMO=true`
   - `CORS_ORIGINS`: set this to the Vercel production origin after deploying the frontend, for example `https://your-project.vercel.app` (no trailing slash).
4. Set the Railway service health check path to `/api/health`. On startup, the container runs migrations and seeds demo services and slots. The API listens on Railway's assigned `PORT`.

### 2. Deploy the frontend on Vercel

1. Import the same GitHub repository into Vercel and set **Root Directory** to `frontend`. Use the Vite defaults: build command `npm run build`, output directory `dist`.
2. Add the `VITE_API_BASE_URL` environment variable with the Railway API's public origin, for example `https://your-api.up.railway.app` (no trailing slash), then deploy.
3. Copy the production Vercel origin into the Railway backend's `CORS_ORIGINS` variable and redeploy the backend.
4. Check `https://your-api.up.railway.app/api/health`, then sign in at the Vercel URL with the `ADMIN_EMAIL` and `ADMIN_PASSWORD` configured in Railway.

The Vercel project uses `frontend/vercel.json` for React Router deep links. Do not upload `.env` files or put database/JWT credentials in Vercel's `VITE_*` variables; Vite variables are public in the browser bundle. For real production use, disable demo seeding, configure database backups, and add appropriate abuse protection.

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
