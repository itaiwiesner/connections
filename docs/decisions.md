# Decisions

## Milestone 1 scaffold

- **Health endpoint app**: added a small `backend/health/` app for `GET /api/health/` instead of placing the view in `config/`, to keep configuration and HTTP behavior separated and match the project's single-responsibility layout.
- **Health payload**: health returns `{ "status": "ok"|"error", "database": "ok"|"error" }` and uses HTTP 503 when the database probe fails, so the endpoint is machine-checkable and the OpenAPI schema is explicit.
- **Python version**: updated the scaffold to Python 3.14 per instruction (AGENTS stack line updated). The project uses `uv` with `requires-python >=3.14`.
- **Frontend test**: UI tests mock the typed API client boundary (`apiClient.GET`) to verify rendered states without relying on jsdom's fetch/Response URL handling.
- **Database safety defaults**: settings configure PostgreSQL connection timeout, health checks, and bounded statement/idle-transaction timeouts via environment variables (with local defaults) to avoid hanging requests and stuck connections. `lock_timeout` defaults to `0` (unbounded) so migrations are not unexpectedly cancelled; set `POSTGRES_LOCK_TIMEOUT_MS` for a specific `migrate` run to fail fast on lock waits.
- **Local cookie security**: cookie `Secure` flags are controlled by `DJANGO_SECURE_COOKIES` (defaulting to secure outside debug) so local HTTP Docker/dev flows work while production can remain secure by default.
- **Single skills directory**: `.agents/skills/` is the only committed copy of project skills. Tool-specific copies in other agent directories were identical duplicates that drifted if edited separately; `.gitignore` excludes tool-specific `skills/` directories and `AGENTS.md` documents the rule.

## Milestone 3 API shape

- **`GET /api/puzzles/today/` and `GET /api/puzzles/{id}/`** return the same puzzle state: `id`, `date`, `difficulty`, `cards` (`id`, `text`), and `game` (`status`, `mistakes`, `solved_groups`, `guesses`, `solution`). `solved_groups` and `solution` contain `color_level`, `title` and `card_ids`; `guesses` contain `card_ids` and `result`. `solution` is `null` while playing and contains all four groups once the game ends, so a loss reveals the remaining groups and the frontend never holds unsolved answers.
- **`POST /api/puzzles/{id}/guesses/`** takes `{"card_ids": [4 ids]}` and returns `{"result": ..., "puzzle": <same puzzle state>}`. Returning the full state lets the frontend replace its cached state from one response without duplicating state transitions.
- **Error mapping** via one DRF exception handler: `InvalidGuess` → 400, `DuplicateGuess` → 409, `GameOver` → 409, `PuzzleNotFound` → 404. The response body is `{"detail": "..."}`.
- **CSRF**: `ensure_csrf_cookie` on the GET puzzle views, `csrf_protect` on the guess POST view, because DRF does not enforce CSRF for anonymous requests.
- **Game state derivation**: `Guess` rows are the single source of truth for past guesses and solved cards; `Game` stores `mistakes`, `status` and `finished_at`. Domain functions in `game/domain.py` take plain values and return plain values, so all rules are unit-testable without a database.
- **DRF request unwrapping**: DRF passes a `Request` wrapper to views, but player identity and the cookie middleware work on the underlying `HttpRequest`. `get_current_player` unwraps `request._request` (when present) before resolving and caching the player, so the middleware sees it and sets the `player_id` cookie.

## Milestone 4 frontend

- **Dependencies**: added `@tanstack/react-query` (server data goes through TanStack Query per AGENTS) and `framer-motion` (the solved group bars animate in), and used CSS Modules for the board layout classes. No other dependencies were added.
- **Board UI state**: selection and card order are local `useReducer` state (`useGameBoard`); the server stays the only judge of game state (mistakes, solved groups, guesses). Selection is capped at `GROUP_SIZE` (4) and Submit is enabled only with exactly 4 selected.
- **Live region**: the message area is `role="status"` with `aria-live="polite"`; it shows the last guess's result (`One away` / `Incorrect`) and any submission error (for example the API's duplicate-guess detail).

## Milestone 5 stats API shape

- **`GET /api/puzzles/{id}/stats/`** returns the puzzle's aggregate over finished games only: `puzzle` (`id`, `date`, `difficulty`), `players`, `wins`, `losses`, `win_rate`, `guess_counts` (guess count -> number of finished games) and `wins_per_guess_count` (guess count -> number of wins; wins take 4 to 7 guesses).
- **`GET /api/me/stats/`** returns the current player's all-time numbers: `played`, `won`, `win_rate`, `current_streak`, `best_streak`, `wins_per_guess_count`.
- **Access rule**: the puzzle stats require the requesting player's game on that puzzle to be finished; otherwise the service raises `AccessForbidden`, mapped to 403.
- **Streaks** are computed over the sorted published puzzle dates; a date that is not a win for the player ends the current streak. When today is unplayed the dates are limited to before today, so today does not end the streak.

## Milestone 6 admin and upload

- **Admin** uses Django admin customized with a `PuzzleAdmin`: list filters for draft/upcoming/past and difficulty, read-only for today's and past puzzles (drafts and future puzzles remain editable/deletable), preview page, and a JSON upload view.
- **Upload** is parsed and validated by `game.importer` (all-or-nothing in a transaction). Each puzzle reports errors by index/field. Dated uploads are published and must pass publish-date rules (tomorrow or later, not taken); dateless uploads are saved as drafts. The `load_puzzles` management command uses the same importer.
- **Upcoming-puzzle warning** is surfaced both as a Django system check (`game.no_upcoming_puzzle`) and as a changelist banner for the next 7 days.

## UX polish and component structure

- Gameplay feedback (submit bounce, shake on wrong/one-away, solved-row reveal, smooth shuffle/layout) is client-only UI state; the server remains the only judge of guesses and game state.
- The game UI is split into small components (`GameBoard` shell + `CardGrid`, `WordCard`, `SolvedGroupRow`, `MistakesRemaining`, `StatusMessage`, `GameControls`, `ResultsPanel`) with shared constants/types to avoid duplicated magic values.
- Visual styling/animation is original (no NYT branding/assets/text copied).
