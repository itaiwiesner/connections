# Decisions

## Milestone 1 scaffold

- **Health endpoint app**: added a small `backend/health/` app for `GET /api/health/` instead of placing the view in `config/`, to keep configuration and HTTP behavior separated and match the project's single-responsibility layout.
- **Health payload**: health returns `{ "status": "ok"|"error", "database": "ok"|"error" }` and uses HTTP 503 when the database probe fails, so the endpoint is machine-checkable and the OpenAPI schema is explicit.
- **Python version**: updated the scaffold to Python 3.14 per instruction (AGENTS stack line updated). The project uses `uv` with `requires-python >=3.14`.
- **Frontend test**: the UI test mocks the typed API client (`apiClient.GET`) to verify the page renders health data without relying on jsdom's fetch/Response URL handling. This keeps the test focused on rendered behavior.
