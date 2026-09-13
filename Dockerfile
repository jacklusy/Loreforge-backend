# Pinned to 3.12-slim rather than matching the developer's local Python version:
# it has mature, stable manylinux wheels for every dependency here (notably
# psycopg[binary] and pydantic-core), which keeps the image reproducible regardless
# of the host machine's Python version. No system build tools are needed: every
# dependency, including psycopg, installs from a prebuilt wheel.

# ---- builder: install dependencies into an isolated prefix ----
FROM python:3.12-slim AS builder

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ---- runtime: slim image with only what's needed to run the app ----
FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /root/.local /root/.local
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1

COPY app app
COPY alembic alembic
COPY alembic.ini .
COPY scripts scripts
COPY data data

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
