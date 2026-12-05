# Security notes

- Passwords are hashed with `hashlib.scrypt` using a fresh random salt and stored in a self-describing format; hashes are omitted from API responses. Login verifies a dummy hash for unknown users to reduce timing differences.
- JWTs are HS256 signed, short-lived, and use an environment-provided secret of at least 32 characters. Bearer credentials are required server-side; role-based UI hiding is not authorization.
- Admin routes enforce role checks. Booking reads/mutations enforce owner-or-admin checks; non-owner reads return 404.
- Booking takes a PostgreSQL row lock on the target slot and commits atomically. The partial unique index on confirmed `slot_id` is the database backstop against races. Overlap validation is checked within the same transaction.
- Pydantic request bodies forbid extra fields; email/password/phone/notes/date/time and pagination are validated. All supplied datetimes must be aware and are normalized to UTC.
- CORS origins are configurable. Production nginx proxies API requests over the private Compose network; TLS termination is expected at the deployment edge.
- Do not use the example environment values in production. Supply unique secrets via deployment environment and rotate them appropriately. Login throttling/rate limiting is not implemented.
