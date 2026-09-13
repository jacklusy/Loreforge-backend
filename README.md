# Tamatem Game Store API

A backend API for browsing digital game items and buying them: JWT-authenticated,
paginated product listing with location filtering, product detail, and a purchase
flow that generates an order/receipt. Built with FastAPI, SQLAlchemy 2.0, and
PostgreSQL.

## Architecture

Layered, so each concern can be read, tested, and changed independently:

```
app/api/          FastAPI routers — parse the request, call one service, return a schema
app/services/     Business logic (AuthService, ProductService, PurchaseService)
app/repositories/ Data access only — the only layer that talks to SQLAlchemy queries
app/models/        SQLAlchemy ORM entities (Product, User, Order)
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

This starts PostgreSQL, runs Alembic migrations, imports `data/items.csv`, and starts
the API — all in one command. The API is then at `http://localhost:8000`, interactive
docs at `http://localhost:8000/docs`.

To create a user to log in as:

```bash
docker compose exec api python -m scripts.seed_user demo@tamatem.co password123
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
(optional, `JO` or `SA`).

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

## Testing

```bash
pytest            # everything
pytest tests/unit         # service-layer logic, repositories mocked
pytest tests/integration  # full HTTP request/response, in-memory test DB
```

20 tests covering: login success/failure, the auth guard on protected routes,
pagination defaults and page 2, location filtering, product 404s, and the full buy
flow including that a purchase actually persists an order row.
