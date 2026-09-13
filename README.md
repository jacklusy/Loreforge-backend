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
