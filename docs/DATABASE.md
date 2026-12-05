# Database design

```mermaid
erDiagram
  USERS ||--o{ BOOKINGS : makes
  SERVICES ||--o{ SLOTS : offers
  SLOTS ||--o{ BOOKINGS : reserves
  USERS {
    int id PK
    string email UK
    string full_name
    string phone
    string password_hash
    string role
    bool is_active
    timestamptz created_at
  }
  SERVICES {
    int id PK
    string name UK
    string description
    int duration_minutes
    bool is_active
  }
  SLOTS {
    int id PK
    int service_id FK
    timestamptz starts_at
    timestamptz ends_at
    bool is_active
    timestamptz created_at
  }
  BOOKINGS {
    int id PK
    int user_id FK
    int slot_id FK
    string status
    string notes
    timestamptz created_at
    timestamptz updated_at
    timestamptz cancelled_at
  }
```

All datetimes use PostgreSQL `timestamptz`; the API normalizes aware inputs and compares values in UTC. Constraints: users have unique lowercase email, role in `user|admin`, and non-null required identity/hash fields; services have unique names and duration 5-240 minutes; slots require `ends_at > starts_at` and unique `(service_id, starts_at)`; bookings require status in `confirmed|cancelled|completed`. Foreign keys prevent deleting services with slots, users with bookings, and slots with bookings.

Indexes: unique email and service name; `slots.starts_at`; unique `(slots.service_id, slots.starts_at)`; partial unique `bookings.slot_id WHERE status='confirmed'` (database double-booking guard); and `bookings(user_id, created_at)` for history. Slot overlap is checked in the service layer while holding a service-row lock. Booking uses row locks plus the partial unique index.
