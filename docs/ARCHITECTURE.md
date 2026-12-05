# Architecture

SlotWise is a React SPA backed by a FastAPI JSON API and PostgreSQL. Vite proxies `/api` during local development; production nginx serves the built SPA, forwards `/api` to the backend and falls back to `index.html` for client-side routes.

The API layer uses thin routers for HTTP, authentication dependencies for identity/roles, Pydantic v2 request models for strict validation, SQLAlchemy 2 ORM models, Alembic migrations and business services that do not import FastAPI. `booking_service.py` owns transactional booking/rescheduling/cancellation rules. It locks relevant slot rows, checks overlap and uses the database's partial unique confirmed-booking index as the final race-safe guard. The schema and relationships are in [DATABASE.md](DATABASE.md); route details are in [API.md](API.md).

Local time-zone input from the single-slot form is converted to an ISO UTC instant. Bulk schedule windows are explicitly interpreted as UTC. Timestamps are persisted as `timestamptz`; the UI formats ISO instants in the browser's local zone.

Docker Compose starts PostgreSQL, the API and nginx in dependency order. The API container upgrades Alembic before starting and can seed an administrator and demo appointments.
