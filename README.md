# Connections

A clone of the Connections word puzzle (16 words, 4 hidden groups of 4, 4 mistakes allowed).

## Prerequisites

- Python 3.14
- [uv](https://docs.astral.sh/uv/)
- Node.js (current LTS) and [pnpm](https://pnpm.io/)
- Docker (for local PostgreSQL)

## Setup

1. Copy environment variables:

   ```sh
   cp .env.example .env
   ```

   Edit `.env` if needed. `DJANGO_SECRET_KEY` and the `POSTGRES_*` values are required.
   `DJANGO_DEBUG` and `DJANGO_SECURE_COOKIES` control local HTTP vs secure-cookie behavior.

2. Start PostgreSQL (repo root):

   ```sh
   docker compose up -d --wait
   ```

3. Install and run the backend (`backend/`):

   ```sh
   export UV_ENV_FILE=../.env
   uv sync
   uv run python manage.py migrate
   uv run python manage.py runserver
   ```

   The API health check is at `http://localhost:8000/api/health/`.

4. Install and run the frontend (`frontend/`):

   ```sh
   pnpm install
   pnpm dev
   ```

   The Vite dev server proxies `/api` to Django.

## Checks

Backend (`backend/`, with `export UV_ENV_FILE=../.env`):

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .
```

Frontend (`frontend/`):

```sh
pnpm test
pnpm lint
pnpm typecheck
pnpm build
```

## API types

After any serializer, view, or URL change (repo root):

```sh
(cd backend && uv run python manage.py spectacular --file ../openapi.yaml --validate --fail-on-warn)
(cd frontend && pnpm gen:api)
```

Commit the updated `openapi.yaml` and `frontend/src/api/schema.d.ts` with the change that produced them.

## Run with Docker Compose

With `.env` present (see setup step 1), you can run the full stack:

```sh
docker compose up --build
```

- Frontend: `http://localhost:5173` (nginx serves the built app and proxies `/api` to the backend)
- Backend: `http://localhost:8000/api/health/`
- PostgreSQL: exposed on `${POSTGRES_PORT:-5432}` for local tools

The backend container runs migrations on startup (development scaffold command, not a production server).
For local HTTP, keep `DJANGO_SECURE_COOKIES=0` (or `DJANGO_DEBUG=1` with the default secure-cookie setting).
