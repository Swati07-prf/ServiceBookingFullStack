# API reference

Base path: `/api`. All payloads and responses are JSON except `DELETE /slots/{id}` (204). API docs are available from the backend at `/docs`. Paginated responses use `{ "items": [], "total": 0, "page": 1, "page_size": 20 }`. Errors use `{ "detail": "..." }`; Pydantic validation uses an array of `{type,loc,msg}` records under `detail`. Request bodies reject unknown fields.

| Method | Path | Access | Behavior |
|---|---|---|---|
| POST | `/auth/register` | Public | Create a user (201); email normalized, role forced to `user` |
| POST | `/auth/login` | Public | Return `{access_token,token_type,user}` |
| GET | `/auth/me` | Signed in | Current user profile |
| GET/POST | `/services` | Public / Admin | Active services / create service |
| GET | `/slots` | Public | Available slots; filters `service_id`, `date_from`, `date_to`, `only_available` (default true), `page`, `page_size` |
| POST | `/slots` | Admin | Create a single future slot |
| POST | `/slots/bulk` | Admin | Generate slots by service, date range and UTC daily window |
| PATCH/DELETE | `/slots/{id}` | Admin | Activate/deactivate; delete only without any booking |
| GET | `/bookings/mine` | Signed in | Own booking history, optional status and pagination |
| POST | `/bookings` | Signed in | Book `{slot_id,notes?}` (201) |
| GET | `/bookings/{id}` | Owner/Admin | Booking details; 404 hides ownership |
| PATCH | `/bookings/{id}/reschedule` | Owner/Admin | Move `{new_slot_id}` atomically; same service |
| POST | `/bookings/{id}/cancel` | Owner/Admin | Cancel; repeated cancellation returns 409 |
| GET | `/admin/bookings` | Admin | All bookings; status/date/email filters and pagination |
| POST | `/admin/bookings/{id}/complete` | Admin | Mark confirmed booking completed |
| POST | `/admin/bookings/{id}/cancel` | Admin | Cancel any booking, including within cutoff |
| GET | `/admin/stats` | Admin | Counts, today's upcoming confirmed bookings and utilisation |
| GET | `/admin/slots` | Admin | View active and inactive upcoming slots |
| GET | `/health` | Public | API health check |

Example registration: `{"email":"person@example.com","full_name":"Alex Person","phone":null,"password":"CarePlan123"}`. Example login: `{"email":"person@example.com","password":"CarePlan123"}`. Use `Authorization: Bearer <access_token>` on protected endpoints.

Common statuses: 201 created, 204 deleted, 400 malformed request where applicable, 401 missing/invalid/expired credentials, 403 role denial, 404 missing resource or non-owner booking, 409 duplicate email/slot/overlap/cutoff/state conflict, 422 invalid fields/query.
