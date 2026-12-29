FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --python /usr/local/bin/python

COPY . .

EXPOSE 8000

# Development scaffold command: migrates, seeds original puzzles, then runs Django's dev server.
CMD ["sh", "-c", "uv run --no-sync python manage.py migrate --noinput && uv run --no-sync python manage.py seed_puzzles && uv run --no-sync python manage.py runserver 0.0.0.0:8000"]
