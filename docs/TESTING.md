# Testing

Backend tests use pytest, FastAPI TestClient/httpx and a PostgreSQL database configured by `TEST_DATABASE_URL`, separate from `DATABASE_URL`. The session fixture applies Alembic migrations and truncates tables between tests. Create the test database before running pytest. Tests cover authentication, slot validation, concurrent double booking, ownership, cutoff rules, rescheduling, administration and validation errors.

```powershell
Set-Location backend
python -m pip install -r requirements-dev.txt
$env:JWT_SECRET = "a-local-test-secret-at-least-32-characters"
$env:DATABASE_URL = "postgresql+psycopg://slotwise:password@localhost:5433/slotwise"
$env:TEST_DATABASE_URL = "postgresql+psycopg://slotwise:password@localhost:5433/slotwise_test"
python -m pytest -v
```

Frontend tests use Vitest, jsdom and React Testing Library. API calls are mocked to verify validation and user flows. Run `npm test` from `frontend`; run `npm run build` for a production bundle.
