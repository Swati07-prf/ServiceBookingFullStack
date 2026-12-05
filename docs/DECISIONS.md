# Decisions and assumptions

- The deliverable is rooted at `slotwise/` inside the provided empty workspace, matching the required tree exactly.
- Cancelling an already-cancelled booking returns 409 with a clear detail message (permitted choice in the brief).

- A pre-existing Windows PostgreSQL service occupied host port 5432, so the project container publishes PostgreSQL on host port 5433; container-to-container traffic remains on 5432.

- A pre-existing process also occupied host port 8080, so nginx publishes the frontend on port 8081 in this environment.
- Bulk schedule generation is bounded to 90 days and interprets daily time windows as UTC to prevent unbounded work and keep timestamps deterministic.
