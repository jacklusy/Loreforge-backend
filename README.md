# Loreforge API

A backend API for browsing digital game items and buying them: JWT-authenticated,
paginated/searchable/sortable product listing with location filtering, product
detail, a purchase flow that generates an order/receipt, order history, and basic
profile management (view account, change password, recent activity). Built with
FastAPI, SQLAlchemy 2.0, and PostgreSQL.

## Architecture

Layered, so each concern can be read, tested, and changed independently:

```
app/api/          FastAPI routers — parse the request, call one service, return a schema
app/services/     Business logic (AuthService, ProductService, PurchaseService, ProfileService)
app/repositories/ Data access only — the only layer that talks to SQLAlchemy queries
app/models/        SQLAlchemy ORM entities (Product, User, Order, AuditLog)
app/schemas/       Pydantic request/response contracts
app/core/          Settings, DB session/engine, password hashing, JWT
app/exceptions.py  Domain exceptions, translated to HTTP responses in one place (main.py)
```

A request never skips a layer: a router never touches SQLAlchemy directly, and a
repository never contains business rules.

## Setup & run

### Option A — Docker Compose (recommended)

```bash
cp .env.example .env
# edit JWT_SECRET_KEY in .env to a real random value

docker compose up --build
```

This starts PostgreSQL, runs Alembic migrations, imports `data/items.csv`, and seeds
a demo login (`demo@tamatem.co` / `password123`) before starting the API — all in one
command, nothing else to run. The API is then at `http://localhost:8000`, interactive
docs at `http://localhost:8000/docs`.

To create a *different* user, or reset the demo one's password:

```bash
docker compose exec api python -m scripts.seed_user <email> <password>
```

### Option B — Local Python

Requires Python 3.12+ and Docker (for Postgres only).

```bash
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env         # edit JWT_SECRET_KEY

docker compose up -d db      # Postgres only, on host port 5434

alembic upgrade head
python -m scripts.import_items
python -m scripts.seed_user demo@tamatem.co password123

uvicorn app.main:app --reload
```

Run the test suite (no Docker required — it uses an in-memory SQLite DB):

```bash
pytest
```

## API reference

Full interactive documentation (request/response schemas, try-it-out) is generated
automatically at `/docs` (Swagger UI) and `/redoc`. Summary below.

Every endpoint except `/auth/login` and `/health` requires a header:
`Authorization: Bearer <token>`.

### `POST /auth/login`

Request:
```json
{ "email": "demo@tamatem.co", "password": "password123" }
```

Response `200`:
```json
{ "access_token": "eyJhbGciOi...", "token_type": "bearer" }
```

Response `401` (wrong credentials):
```json
{ "detail": "Incorrect email or password" }
```

### `GET /products`

Query params: `page` (default 1), `page_size` (default 20, max 100), `location`
(optional, `JO` or `SA`), `search` (optional, matches title or description,
case-insensitive), `sort` (optional: `default` | `price_asc` | `price_desc` |
`title_asc`; an unrecognized value falls back to `default` rather than erroring,
since it only affects presentation order).

Response `200`:
```json
{
  "items": [
    { "id": 1, "title": "Sword of Valor", "description": "A legendary sword with magical powers", "price": "150.00", "location": "JO" }
  ],
  "page": 1,
  "page_size": 20,
  "total": 100
}
```

### `GET /products/{id}`

Response `200`: a single product object (same shape as one `items` entry above).
Response `404`: `{ "detail": "Product 123 not found" }`.

### `POST /products/{id}/buy`

Buys exactly one unit of the product. Creates an order and returns receipt data.

Response `201`:
```json
{
  "id": 1,
  "product_id": 1,
  "product_title": "Sword of Valor",
  "price_paid": "150.00",
  "location": "JO",
  "created_at": "2026-01-01T12:00:00Z"
}
```

Response `404` if the product doesn't exist. Response `401` if the request has no
(or an invalid) token.

### `GET /orders/{id}`

Retrieve one of the current user's own past orders — lets the frontend reload a
receipt page after a refresh instead of only having it in memory right after a buy.

Response `200`: same shape as the buy response above.
Response `404` if the order doesn't exist, **or if it belongs to a different user**
(both cases return the same error, so this endpoint never reveals that an order id
belonging to someone else exists).

### `GET /orders`

Query params: `page` (default 1), `page_size` (default 20, max 100). Lists the
current user's own orders, newest first — same paginated envelope shape as
`GET /products`.

### `GET /me`

Response `200`: `{ "id": 1, "email": "demo@tamatem.co", "created_at": "..." }`.

### `PUT /me/password`

Request: `{ "current_password": "...", "new_password": "..." }` (min 8 chars).
Response `204` on success. Response `400` — **not 401** — if `current_password`
is wrong: this user is already authenticated, so a wrong confirmation is a
validation failure, not a dead session (see Design decisions below).

### `GET /me/activity`

Response `200`: up to the 20 most recent audit-log entries for this user —
`login_success`, `login_failed` (for someone else's failed attempt against an
email, no user to attach it to, so it won't appear here), `product_purchased`,
`password_changed` — each with `event_type`, `ip_address`, and `created_at`.

## Testing

```bash
pytest            # everything
pytest tests/unit         # service-layer logic, repositories mocked
pytest tests/integration  # full HTTP request/response, in-memory test DB
```

44 tests covering: login success/failure (and that each is recorded in the audit
log), the auth guard on protected routes, pagination defaults and page 2, location
filtering, search (title/description, case-insensitive), sorting (including an
unrecognized sort value falling back to the default), product 404s, the full buy
flow including that a purchase actually persists an order row and an audit entry,
order history returning only the caller's own orders, and profile management
(viewing account info, changing a password with the correct/wrong current
password, and the activity feed).

## Design decisions & assumptions

- **Sync SQLAlchemy, not async.** Simpler to reason about under a 3-day deadline
  without losing production quality; async is a documented future enhancement below.
- **JSON login, not OAuth2 form-based.** `POST /auth/login` takes a plain JSON body
  rather than the OAuth2 password-grant form FastAPI's tutorial defaults to — a
  simpler contract for a JSON frontend. Every other endpoint is still protected by a
  standard `Authorization: Bearer <token>` header, which Swagger's "Authorize" button
  also understands.
- **No public registration endpoint.** The assignment only requires logging in with
  existing credentials, so `scripts/seed_user.py` creates test users directly rather
  than building an unrequested sign-up flow.
- **Orders snapshot product data.** An `Order` row stores its own copy of
  `product_title`/`price_paid`/`location` instead of only a foreign key, so a receipt
  stays accurate even if the underlying product is later edited or removed.
- **CSV import and user seeding are idempotent** — safe to run more than once.
- **`bcrypt` directly, not `passlib`.** `passlib[bcrypt]==1.7.4` throws on modern
  `bcrypt` (>=4.1) because it reads an attribute (`bcrypt.__about__`) that bcrypt
  removed — a real, unresolved upstream compatibility break, not a version-pinning
  problem. Hashing directly with `bcrypt` removes the broken middle layer entirely.
- **Local dev Postgres runs on host port 5434,** not 5432, because this machine
  already had unrelated Postgres instances bound to both 5432 and 5433.
- **The Docker image pins Python 3.12-slim** even though local development used
  3.14 — 3.12 has mature, stable prebuilt wheels for every C-extension dependency
  here (`psycopg`, `pydantic-core`), which keeps the container reproducible
  regardless of the host machine's Python version.
- **SQLAlchemy pinned to 2.0.52, not 2.0.36.** 2.0.36 crashes (`TypeError` deep in
  its typing internals) on any nullable `Mapped[X | None]` column when run under
  Python 3.14 — a real upstream incompatibility, reproduced and confirmed fixed by
  the 2.0.52 upgrade before relying on it.
- **`InvalidCredentialsError` (401) and `InvalidInputError` (400) are deliberately
  separate exceptions**, not one reused for both. The frontend treats *any* 401
  from an authenticated request as "the session is dead, log out" — so a wrong
  *current password* on `PUT /me/password` (the user is already authenticated;
  they just mistyped a confirmation) must not also be a 401, or it would
  incorrectly force a logout instead of showing an inline form error.
- **A minimal audit log (`AuditLog`), not a full admin audit system.** One table —
  `event_type`, `user_id` (nullable, for failed logins against an unknown email),
  `ip_address`, a small JSON metadata blob, `created_at` — written on login
  success/failure and on purchase. Exposed back to the user themselves via
  `GET /me/activity` rather than left write-only, since a log nobody can ever
  read is decoration, not a feature. There's no admin UI to browse *other* users'
  logs — that's a real feature with real scope (auth, pagination, likely search),
  not a checkbox to tick alongside this one.
- **No `email_verified_at` or `account_status` on `User`.** Both were considered.
  Neither is implemented, because nothing in this system would ever set them:
  there's no registration flow to verify an email against, and no admin action
  that suspends an account. A column that can only ever hold its default value
  forever is worse than not having it — it signals a field added to look
  complete rather than to do anything. Real next steps if this became a real
  product, not simulated ones.
- **No separate `transactions` table.** There's no real payment gateway behind
  this purchase flow, so a "transaction" record would just be `Order` again with
  invented `payment_method`/`status` fields backed by nothing. `Order` already
  *is* the transaction record at this system's actual scope.

## Trade-offs / future enhancements

- No refresh tokens — a single short-lived access token only.
- No rate limiting on `/auth/login` (would add to slow brute-forcing in production).
- No idempotency key on the buy endpoint — a retried request currently creates a
  second order. A production payment-adjacent endpoint would add an
  `Idempotency-Key` header check.
- No caching layer (e.g. Redis) — not warranted at this traffic/data volume.
- Offset-based pagination rather than keyset/cursor pagination — simpler and
  sufficient at this data volume; would revisit at much larger scale.
