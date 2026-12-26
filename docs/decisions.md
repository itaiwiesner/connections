# Decisions

## Milestone 1 scaffold

- **Health endpoint app**: added a small `backend/health/` app for `GET /api/health/` instead of placing the view in `config/`, to keep configuration and HTTP behavior separated and match the project's single-responsibility layout.
- **Health payload**: health returns `{ "status": "ok"|"error", "database": "ok"|"error" }` and uses HTTP 503 when the database probe fails, so the endpoint is machine-checkable and the OpenAPI schema is explicit.
- **Python version**: updated the scaffold to Python 3.14 per instruction (AGENTS stack line updated). The project uses `uv` with `requires-python >=3.14`.
- **Frontend test**: UI tests mock the typed API client boundary (`apiClient.GET`) to verify rendered states without relying on jsdom's fetch/Response URL handling.
- **Database safety defaults**: settings configure PostgreSQL connection timeout, health checks, and bounded statement/idle-transaction timeouts via environment variables (with local defaults) to avoid hanging requests and stuck connections. `lock_timeout` defaults to `0` (unbounded) so migrations are not unexpectedly cancelled; set `POSTGRES_LOCK_TIMEOUT_MS` for a specific `migrate` run to fail fast on lock waits.
- **Local cookie security**: cookie `Secure` flags are controlled by `DJANGO_SECURE_COOKIES` (defaulting to secure outside debug) so local HTTP Docker/dev flows work while production can remain secure by default.
- **Single skills directory**: `.agents/skills/` is the only committed copy of project skills. Tool-specific copies in other agent directories were identical duplicates that drifted if edited separately; `.gitignore` excludes tool-specific `skills/` directories and `AGENTS.md` documents the rule.
