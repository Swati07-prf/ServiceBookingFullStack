# Five-minute demo

1. Start `docker compose up --build`, open `http://localhost:8081`, and register a user.
2. Filter services/dates and book one of the next-seven-day demo slots.
3. Sign in as the same user in another session and attempt to take that slot; the API responds 409 and the UI refreshes availability.
4. Open **My bookings**, reschedule to another time for the same service, confirm the prior time is free, and cancel the booking. For cutoff behavior, book a slot starting within `CANCEL_CUTOFF_HOURS`; normal-user cancel is rejected with 409.
5. Sign in using the configured `ADMIN_EMAIL`/`ADMIN_PASSWORD`, generate slots for a service, view all bookings, mark one completed and cancel another. Verify that admin-only endpoints return 403 for a normal user.
6. Run backend `python -m pytest -v` and frontend `npm test`; both suites should pass.
